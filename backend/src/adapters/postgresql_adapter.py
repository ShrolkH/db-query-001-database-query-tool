"""PostgreSQL database adapter."""

import re
from typing import Any

import psycopg2

from src.adapters.base import DatabaseAdapter
from src.utils.exceptions import (
    DatabaseConnectionError,
    InvalidUrlError,
    MetadataExtractionError,
)


class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL database adapter using psycopg2."""

    URL_PATTERN = re.compile(r"^postgresql://")
    SYSTEM_SCHEMAS = ["pg_catalog", "information_schema"]

    @property
    def db_type(self) -> str:
        return "postgresql"

    @property
    def sqlglot_dialect(self) -> str:
        return "postgres"

    @property
    def default_port(self) -> int:
        return 5432

    def validate_url(self, url: str) -> bool:
        if not url:
            raise InvalidUrlError("Database URL is required")
        if not self.URL_PATTERN.match(url):
            raise InvalidUrlError(
                "PostgreSQL URL must start with 'postgresql://'"
            )
        return True

    def test_connection(self, url: str, timeout: int) -> bool:
        try:
            conn = psycopg2.connect(url, connect_timeout=timeout)
            conn.close()
            return True
        except psycopg2.Error as e:
            raise DatabaseConnectionError(str(e)) from e
        except Exception as e:
            raise DatabaseConnectionError(f"Unexpected error: {str(e)}") from e

    def execute_query(
        self, url: str, sql: str, timeout: int
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        try:
            conn = psycopg2.connect(url, connect_timeout=timeout)
            try:
                cursor = conn.cursor()
                cursor.execute(sql)
                columns = (
                    [desc[0] for desc in cursor.description]
                    if cursor.description
                    else []
                )
                rows = cursor.fetchall()
                return columns, rows
            finally:
                conn.close()
        except psycopg2.Error as e:
            raise DatabaseConnectionError(str(e)) from e

    def extract_metadata(self, url: str, timeout: int) -> dict[str, Any]:
        try:
            conn = psycopg2.connect(url, connect_timeout=timeout)
            try:
                return self._get_tables_and_views(conn)
            finally:
                conn.close()
        except psycopg2.Error as e:
            raise MetadataExtractionError(str(e)) from e
        except Exception as e:
            raise MetadataExtractionError(f"Unexpected error: {str(e)}") from e

    def get_system_schemas(self) -> list[str]:
        return self.SYSTEM_SCHEMAS

    def _get_tables_and_views(self, conn: Any) -> dict[str, Any]:
        """Get all tables and views with their columns."""
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                table_schema,
                table_name,
                table_type
            FROM information_schema.tables
            WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
            ORDER BY table_schema, table_name
            """
        )

        objects = cursor.fetchall()

        tables: list[dict[str, Any]] = []
        views: list[dict[str, Any]] = []

        for schema, name, obj_type in objects:
            columns = self._get_columns(cursor, schema, name)

            obj_info = {
                "schema": schema,
                "name": name,
                "type": "table" if obj_type == "BASE TABLE" else "view",
                "columns": columns,
            }

            if obj_type == "BASE TABLE":
                tables.append(obj_info)
            else:
                views.append(obj_info)

        return {"tables": tables, "views": views}

    def _get_columns(
        self, cursor: Any, schema: str, table: str
    ) -> list[dict[str, Any]]:
        """Get column information for a table or view."""
        cursor.execute(
            """
            SELECT
                column_name,
                data_type,
                is_nullable,
                column_default,
                ordinal_position
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name = %s
            ORDER BY ordinal_position
            """,
            (schema, table),
        )

        columns = []
        for row in cursor.fetchall():
            columns.append(
                {
                    "name": row[0],
                    "dataType": row[1],
                    "isNullable": row[2] == "YES",
                    "defaultValue": row[3],
                    "position": row[4],
                }
            )

        return columns
