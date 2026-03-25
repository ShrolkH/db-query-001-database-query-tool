"""Query execution service."""

import time
from typing import Any

from src.models.query import QueryResponse
from src.services.database_service import DatabaseService
from src.utils.exceptions import SqlExecutionError
from src.utils.sql_parser import ensure_limit, validate_sql


def to_camel_case(snake_str: str) -> str:
    """Convert snake_case to camelCase."""
    parts = snake_str.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])


class QueryService:
    """Service for executing SQL queries."""

    def __init__(self) -> None:
        self.db_service = DatabaseService()

    def execute_query(
        self, url: str, sql: str, db_type: str = "postgresql"
    ) -> QueryResponse:
        """Execute a SQL query and return results.

        Args:
            url: Database connection URL
            sql: SQL query to execute
            db_type: Database type (postgresql, mysql, oracle, dameng)

        Returns:
            QueryResponse with results

        Raises:
            SqlValidationError: If SQL is invalid
            SqlExecutionError: If execution fails
        """
        validate_sql(sql, db_type)

        safe_sql = ensure_limit(sql, db_type)

        start_time = time.time()

        try:
            columns, raw_rows = self.db_service.execute_raw_query(
                url, safe_sql, db_type
            )
        except Exception as e:
            raise SqlExecutionError(str(e)) from e

        execution_time = (time.time() - start_time) * 1000

        rows = self._format_rows(columns, raw_rows)

        return QueryResponse(
            columns=[to_camel_case(col) for col in columns],
            rows=rows,
            row_count=len(rows),
            execution_time=round(execution_time, 2),
        )

    def _format_rows(
        self, columns: list[str], raw_rows: list[tuple[object, ...]]
    ) -> list[dict[str, Any]]:
        """Format rows as list of dictionaries with camelCase keys."""
        camel_columns = [to_camel_case(col) for col in columns]

        rows: list[dict[str, Any]] = []
        for row in raw_rows:
            row_dict: dict[str, Any] = {}
            for i, value in enumerate(row):
                row_dict[camel_columns[i]] = self._serialize_value(value)
            rows.append(row_dict)

        return rows

    def _serialize_value(self, value: object) -> Any:
        """Serialize a value for JSON response."""
        if value is None:
            return None

        if hasattr(value, "isoformat"):
            return value.isoformat()

        if isinstance(value, (bytes, bytearray)):
            return value.decode("utf-8", errors="replace")

        return value
