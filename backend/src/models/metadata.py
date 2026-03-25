"""Database metadata models."""

from datetime import datetime
from typing import Literal

from src.models.common import CamelModel


class ColumnInfo(CamelModel):
    """Column information model."""

    name: str
    data_type: str
    is_nullable: bool
    default_value: str | None = None
    position: int


class TableInfo(CamelModel):
    """Table or view information model."""

    schema: str
    name: str
    type: Literal["table", "view"]
    columns: list[ColumnInfo]


class DatabaseMetadata(CamelModel):
    """Database metadata model."""

    tables: list[TableInfo]
    views: list[TableInfo]
    extracted_at: datetime
