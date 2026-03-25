"""MySQL database adapter."""

import re
from typing import Any

import pymysql

from src.adapters.base import DatabaseAdapter
from src.utils.exceptions import (
    DatabaseConnectionError,
    InvalidUrlError,
    MetadataExtractionError,
)


class MySQLAdapter(DatabaseAdapter):
    """MySQL database adapter using PyMySQL."""

    URL_PATTERN = re.compile(r"^mysql://")
    SYSTEM_SCHEMAS = ["information_schema", "mysql", "performance_schema", "sys"]

    @property
    def db_type(self) -> str:
        return "mysql"

    @property
    def sqlglot_dialect(self) -> str:
        return "mysql"

    @property
    def default_port(self) -> int:
        return 3306

    def validate_url(self, url: str) -> bool:
        if not url:
            raise InvalidUrlError("Database URL is required")
        if not self.URL_PATTERN.match(url):
            raise InvalidUrlError("MySQL URL must start with 'mysql://'")
        return True

    def _get_connection_params(self, url: str) -> dict[str, Any]:
        """Parse MySQL URL into connection parameters."""
        params = self._parse_url(url)
        return {
            "host": params["host"],
            "port": params["port"],
            "user": params["user"],
            "password": params["password"],
            "database": params["database"],
            "charset": "utf8mb4",
        }

    def test_connection(self, url: str, timeout: int) -> bool:
        try:
            conn_params = self._get_connection_params(url)
            conn = pymysql.connect(**conn_params, connect_timeout=timeout)
            conn.close()
            return True
        except pymysql.Error as e:
            raise DatabaseConnectionError(str(e)) from e
        except Exception as e:
            raise DatabaseConnectionError(f"Unexpected error: {str(e)}") from e

    def execute_query(
        self, url: str, sql: str, timeout: int
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        try:
            conn_params = self._get_connection_params(url)
            conn = pymysql.connect(**conn_params, connect_timeout=timeout)
            try:
                cursor = conn.cursor()
                cursor.execute(sql)
                columns = (
                    [desc[0] for desc in cursor.description]
                    if cursor.description
                    else []
                )
                rows = cursor.fetchall()
                return columns, list(rows)
            finally:
                conn.close()
        except pymysql.Error as e:
            raise DatabaseConnectionError(str(e)) from e

    def extract_metadata(self, url: str, timeout: int) -> dict[str, Any]:
        try:
            conn_params = self._get_connection_params(url)
            conn = pymysql.connect(**conn_params, connect_timeout=timeout)
            try:
                return self._get_tables_and_views(conn, conn_params["database"])
            finally:
                conn.close()
        except pymysql.Error as e:
            raise MetadataExtractionError(str(e)) from e
        except Exception as e:
            raise MetadataExtractionError(f"Unexpected error: {str(e)}") from e

    def get_system_schemas(self) -> list[str]:
        return self.SYSTEM_SCHEMAS

    def _get_tables_and_views(
        self, conn: Any, database: str | None
    ) -> dict[str, Any]:
        """Get all tables and views with their columns."""
        cursor = conn.cursor()

        query = """
            SELECT
                TABLE_SCHEMA,
                TABLE_NAME,
                TABLE_TYPE
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA NOT IN ('information_schema', 'mysql', 'performance_schema', 'sys')
        """
        params: tuple = ()

        if database:
            query += " AND TABLE_SCHEMA = %s"
            params = (database,)

        query += " ORDER BY TABLE_SCHEMA, TABLE_NAME"

        cursor.execute(query, params)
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
                COLUMN_NAME,
                DATA_TYPE,
                IS_NULLABLE,
                COLUMN_DEFAULT,
                ORDINAL_POSITION
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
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
