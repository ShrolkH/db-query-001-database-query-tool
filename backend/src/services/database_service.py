"""Database connection service."""

from typing import Any

from src.adapters.factory import AdapterFactory
from src.config import config


class DatabaseService:
    """Service for database connection operations."""

    def test_connection(self, url: str, db_type: str = "postgresql") -> bool:
        """Test if a database connection URL is valid.

        Args:
            url: Database connection URL
            db_type: Database type (postgresql, mysql, oracle, dameng)

        Returns:
            True if connection is successful

        Raises:
            DatabaseConnectionError: If connection fails
        """
        adapter = AdapterFactory.get_adapter(db_type)
        return adapter.test_connection(url, config.CONNECTION_TIMEOUT)

    def execute_raw_query(
        self, url: str, sql: str, db_type: str = "postgresql"
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        """Execute a raw SQL query and return results.

        Args:
            url: Database connection URL
            sql: SQL query to execute
            db_type: Database type (postgresql, mysql, oracle, dameng)

        Returns:
            Tuple of (column_names, rows)

        Raises:
            DatabaseConnectionError: If execution fails
        """
        adapter = AdapterFactory.get_adapter(db_type)
        return adapter.execute_query(url, sql, config.CONNECTION_TIMEOUT)
