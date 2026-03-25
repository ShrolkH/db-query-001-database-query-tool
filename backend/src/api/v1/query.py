"""Query API endpoints."""

import io
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from src.models.query import (
    ExportFormat,
    ExportRequest,
    NaturalLanguageExecuteResponse,
    NaturalLanguageQueryRequest,
    NaturalLanguageQueryResponse,
    QueryRequest,
    QueryResponse,
    SmartQueryRequest,
    SmartQueryResponse,
)
from src.services.export_service import ExportService
from src.services.nl_service import NLService
from src.services.query_service import QueryService
from src.services.storage_service import StorageService
from src.utils.exceptions import DatabaseNotFoundError
from src.utils.validators import validate_database_name

router = APIRouter()


def get_storage_service() -> StorageService:
    """Dependency for storage service."""
    return StorageService()


def get_query_service() -> QueryService:
    """Dependency for query service."""
    return QueryService()


def get_nl_service() -> NLService:
    """Dependency for natural language service."""
    return NLService()


def get_export_service() -> ExportService:
    """Dependency for export service."""
    return ExportService()


@router.post("/dbs/{name}/query")
async def execute_query(
    name: str,
    request: QueryRequest,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    query_service: Annotated[QueryService, Depends(get_query_service)],
) -> QueryResponse:
    """Execute a SQL query on the specified database."""
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    result = query_service.execute_query(
        connection.url, request.sql, connection.db_type
    )

    storage.add_query_history(
        database_id=connection.id,
        sql=request.sql,
        row_count=result.row_count,
        success=True,
    )

    return result


@router.post("/dbs/{name}/query/natural")
async def generate_sql_from_natural_language(
    name: str,
    request: NaturalLanguageQueryRequest,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    nl_service: Annotated[NLService, Depends(get_nl_service)],
) -> NaturalLanguageQueryResponse:
    """Generate SQL from natural language using LLM."""
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    metadata = storage.get_metadata(connection.id)

    sql = nl_service.generate_sql(request.prompt, metadata)

    return NaturalLanguageQueryResponse(sql=sql, prompt=request.prompt)


@router.post("/dbs/{name}/query/export")
async def export_query(
    name: str,
    request: ExportRequest,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    query_service: Annotated[QueryService, Depends(get_query_service)],
    export_service: Annotated[ExportService, Depends(get_export_service)],
) -> StreamingResponse:
    """Execute a SQL query and export results as CSV or JSON file.

    Args:
        name: Database connection name
        request: Export request with SQL, format, and optional filename

    Returns:
        StreamingResponse with file download
    """
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    # Execute query
    result = query_service.execute_query(
        connection.url, request.sql, connection.db_type
    )

    # Record query history
    storage.add_query_history(
        database_id=connection.id,
        sql=request.sql,
        row_count=result.row_count,
        success=True,
    )

    # Export to specified format
    content = export_service.export(result, request.format)
    media_type = export_service.get_media_type(request.format)
    filename = request.filename or export_service.generate_filename(request.format)

    return StreamingResponse(
        io.BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/dbs/{name}/query/natural/execute", response_model=None)
async def execute_natural_query(
    name: str,
    request: NaturalLanguageQueryRequest,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    query_service: Annotated[QueryService, Depends(get_query_service)],
    nl_service: Annotated[NLService, Depends(get_nl_service)],
    export_service: Annotated[ExportService, Depends(get_export_service)],
) -> NaturalLanguageExecuteResponse | StreamingResponse:
    """Execute natural language query with optional export.

    Parses the natural language prompt for export intent (e.g., "查询物料并导出为CSV").
    If export is requested, returns a file download. Otherwise, returns query results.

    Args:
        name: Database connection name
        request: Natural language query request

    Returns:
        NaturalLanguageExecuteResponse with query results, or StreamingResponse for export
    """
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    metadata = storage.get_metadata(connection.id)

    # Parse intent and generate SQL
    intent = nl_service.generate_sql_with_intent(request.prompt, metadata)

    # Execute the query
    result = query_service.execute_query(
        connection.url, intent.sql, connection.db_type
    )

    # Record query history
    storage.add_query_history(
        database_id=connection.id,
        sql=intent.sql,
        row_count=result.row_count,
        success=True,
    )

    # If export is requested, return file download
    if intent.export_requested and intent.export_format:
        content = export_service.export(result, intent.export_format)
        media_type = export_service.get_media_type(intent.export_format)
        filename = export_service.generate_filename(intent.export_format)

        return StreamingResponse(
            io.BytesIO(content),
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    # Otherwise, return query results with metadata
    return NaturalLanguageExecuteResponse(
        sql=intent.sql,
        prompt=request.prompt,
        result=result,
        export_requested=intent.export_requested,
        export_format=intent.export_format,
    )


@router.post("/dbs/{name}/query/smart")
async def smart_query(
    name: str,
    request: SmartQueryRequest,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    query_service: Annotated[QueryService, Depends(get_query_service)],
    export_service: Annotated[ExportService, Depends(get_export_service)],
) -> SmartQueryResponse:
    """Execute query and return result with export suggestion.

    This endpoint always suggests export after query completion,
    providing a more interactive user experience.

    Args:
        name: Database connection name
        request: Smart query request with SQL and optional hint

    Returns:
        SmartQueryResponse with query results and export suggestion
    """
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    # Execute query
    result = query_service.execute_query(
        connection.url, request.sql, connection.db_type
    )

    # Record query history
    storage.add_query_history(
        database_id=connection.id,
        sql=request.sql,
        row_count=result.row_count,
        success=True,
    )

    # Build export suggestion
    export_reason = f"查询返回 {result.row_count} 条记录"
    if len(result.columns) > 5:
        export_reason += f"，包含 {len(result.columns)} 列"

    # Generate suggested filename
    suggested_filename = None
    if request.query_hint:
        import re
        from datetime import datetime

        safe_hint = re.sub(r"[^\w\-]", "_", request.query_hint)[:30]
        suggested_filename = f"{safe_hint}_{datetime.now():%Y%m%d_%H%M%S}"
    else:
        suggested_filename = export_service.generate_filename(ExportFormat.CSV).replace(
            ".csv", ""
        )

    return SmartQueryResponse(
        columns=result.columns,
        rows=result.rows,
        row_count=result.row_count,
        execution_time=result.execution_time,
        suggest_export=True,
        export_reason=export_reason,
        suggested_filename=suggested_filename,
    )
