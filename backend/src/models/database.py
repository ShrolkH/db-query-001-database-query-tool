"""Database connection models."""

from datetime import datetime

from src.adapters import DatabaseType
from src.models.common import CamelModel


class DatabaseConnectionRequest(CamelModel):
    """Request model for creating/updating a database connection."""

    url: str
    db_type: DatabaseType = DatabaseType.POSTGRESQL


class DatabaseConnection(CamelModel):
    """Database connection model."""

    id: int
    name: str
    url: str
    db_type: str
    created_at: datetime
    updated_at: datetime
