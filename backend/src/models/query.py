"""Query models."""

from enum import Enum
from typing import Any

from src.models.common import CamelModel


class ExportFormat(str, Enum):
    """Export format options."""

    CSV = "csv"
    JSON = "json"


class QueryRequest(CamelModel):
    """SQL query request model."""

    sql: str


class QueryResponse(CamelModel):
    """SQL query response model."""

    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    execution_time: float


class NaturalLanguageQueryRequest(CamelModel):
    """Natural language query request model."""

    prompt: str


class NaturalLanguageQueryResponse(CamelModel):
    """Natural language query response model."""

    sql: str
    prompt: str


class ExportRequest(CamelModel):
    """Export query request model."""

    sql: str
    format: ExportFormat = ExportFormat.CSV
    filename: str | None = None


class NaturalLanguageExecuteResponse(CamelModel):
    """Natural language query execution response model."""

    sql: str
    prompt: str
    result: QueryResponse | None = None
    export_requested: bool = False
    export_format: ExportFormat | None = None


class SmartQueryRequest(CamelModel):
    """Smart query request with optional hint for filename generation."""

    sql: str
    query_hint: str | None = None  # 用于生成文件名的提示


class SmartQueryResponse(CamelModel):
    """Query response with export suggestion."""

    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    execution_time: float
    # 导出建议
    suggest_export: bool = True
    export_reason: str | None = None
    suggested_filename: str | None = None
