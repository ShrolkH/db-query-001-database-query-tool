"""Abstract base class for database adapters."""

from abc import ABC, abstractmethod
from typing import Any


class DatabaseAdapter(ABC):
    """Abstract base class for database adapters.

    All database adapters must implement this interface to provide
    consistent functionality across different database types.
    """

    @property
    @abstractmethod
    def db_type(self) -> str:
        """Return the database type identifier."""
        pass

    @property
    @abstractmethod
    def sqlglot_dialect(self) -> str:
        """Return the sqlglot dialect name for SQL parsing."""
        pass

    @property
    @abstractmethod
    def default_port(self) -> int:
        """Return the default port for this database type."""
        pass

    @abstractmethod
    def validate_url(self, url: str) -> bool:
        """Validate the database connection URL format.

        Args:
            url: Database connection URL

        Returns:
            True if URL format is valid

        Raises:
            InvalidUrlError: If URL format is invalid
        """
        pass

    @abstractmethod
    def test_connection(self, url: str, timeout: int) -> bool:
        """Test if a database connection can be established.

        Args:
            url: Database connection URL
            timeout: Connection timeout in seconds

        Returns:
            True if connection is successful

        Raises:
            DatabaseConnectionError: If connection fails
        """
        pass

    @abstractmethod
    def execute_query(
        self, url: str, sql: str, timeout: int
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        """Execute a SQL query and return results.

        Args:
            url: Database connection URL
            sql: SQL query to execute
            timeout: Connection timeout in seconds

        Returns:
            Tuple of (column_names, rows)

        Raises:
            DatabaseConnectionError: If execution fails
        """
        pass

    @abstractmethod
    def extract_metadata(self, url: str, timeout: int) -> dict[str, Any]:
        """Extract database metadata (tables, views, columns).

        Args:
            url: Database connection URL
            timeout: Connection timeout in seconds

        Returns:
            Dictionary containing 'tables' and 'views' lists

        Raises:
            MetadataExtractionError: If extraction fails
        """
        pass

    @abstractmethod
    def get_system_schemas(self) -> list[str]:
        """Return list of system schemas to exclude from metadata."""
        pass

    def _parse_url(self, url: str) -> dict[str, Any]:
        """Parse database URL into connection parameters.

        Args:
            url: Database connection URL

        Returns:
            Dictionary of connection parameters
        """
        from urllib.parse import urlparse, parse_qs, unquote

        parsed = urlparse(url)
        return {
            "host": parsed.hostname,
            "port": parsed.port or self.default_port,
            "user": unquote(parsed.username) if parsed.username else None,
            "password": unquote(parsed.password) if parsed.password else None,
            "database": parsed.path.lstrip("/") if parsed.path else None,
            "query_params": parse_qs(parsed.query),
        }
