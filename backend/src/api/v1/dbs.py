"""Database management API endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from src.models.database import DatabaseConnection, DatabaseConnectionRequest
from src.models.metadata import DatabaseMetadata
from src.services.database_service import DatabaseService
from src.services.metadata_service import MetadataService
from src.services.storage_service import StorageService
from src.utils.exceptions import DatabaseNotFoundError
from src.utils.validators import validate_database_name, validate_database_url

router = APIRouter()


def get_storage_service() -> StorageService:
    """Dependency for storage service."""
    return StorageService()


def get_database_service() -> DatabaseService:
    """Dependency for database service."""
    return DatabaseService()


def get_metadata_service() -> MetadataService:
    """Dependency for metadata service."""
    return MetadataService()


class DatabaseDetail(DatabaseConnection):
    """Database detail with metadata."""

    db_type: str
    metadata: DatabaseMetadata | None = None


@router.get("")
async def list_databases(
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> list[DatabaseConnection]:
    """List all database connections."""
    return storage.list_connections()


@router.get("/{name}")
async def get_database(
    name: str,
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> DatabaseDetail:
    """Get database details with metadata."""
    validate_database_name(name)

    connection = storage.get_connection(name)
    if not connection:
        raise DatabaseNotFoundError(name)

    metadata = storage.get_metadata(connection.id)

    return DatabaseDetail(
        id=connection.id,
        name=connection.name,
        url=connection.url,
        db_type=connection.db_type,
        created_at=connection.created_at,
        updated_at=connection.updated_at,
        metadata=metadata,
    )


@router.put("/{name}")
async def upsert_database(
    name: str,
    request: DatabaseConnectionRequest,
    response: Response,
    storage: Annotated[StorageService, Depends(get_storage_service)],
    db_service: Annotated[DatabaseService, Depends(get_database_service)],
    metadata_service: Annotated[MetadataService, Depends(get_metadata_service)],
) -> DatabaseConnection:
    """Create or update a database connection."""
    db_type = request.db_type.value

    validate_database_name(name)
    validate_database_url(request.url, db_type)

    db_service.test_connection(request.url, db_type)

    connection, is_new = storage.create_connection(name, request.url, db_type)

    metadata = metadata_service.extract_metadata(request.url, db_type)
    storage.save_metadata(connection.id, metadata)

    response.status_code = status.HTTP_201_CREATED if is_new else status.HTTP_200_OK

    return connection


@router.delete("/{name}")
async def delete_database(
    name: str,
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> Response:
    """Delete a database connection."""
    validate_database_name(name)

    deleted = storage.delete_connection(name)
    if not deleted:
        raise DatabaseNotFoundError(name)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
