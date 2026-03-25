"""Dameng (达梦) database adapter."""

import re
from typing import Any

from src.adapters.base import DatabaseAdapter
from src.utils.exceptions import (
    DatabaseConnectionError,
    InvalidUrlError,
    MetadataExtractionError,
)


class DamengAdapter(DatabaseAdapter):
    """Dameng database adapter using dmPython.

    Note: dmPython driver must be installed manually from Dameng official website.
    It is not available on PyPI.
    """

    URL_PATTERN = re.compile(r"^dameng://")
    SYSTEM_SCHEMAS = ["SYS", "SYSDBA", "SYSAUDITOR", "SYSSSO", "CTISYS"]

    @property
    def db_type(self) -> str:
        return "dameng"

    @property
    def sqlglot_dialect(self) -> str:
        return "oracle"

    @property
    def default_port(self) -> int:
        return 5236

    def _get_dmPython(self) -> Any:
        """Lazy import dmPython to handle missing driver gracefully."""
        try:
            import dmPython

            return dmPython
        except ImportError:
            raise DatabaseConnectionError(
                "dmPython driver is not installed. "
                "Please download and install it from Dameng official website: "
                "https://eco.dameng.com/download/"
            )

    def validate_url(self, url: str) -> bool:
        if not url:
            raise InvalidUrlError("Database URL is required")
        if not self.URL_PATTERN.match(url):
            raise InvalidUrlError("Dameng URL must start with 'dameng://'")
        return True

    def _get_connection_params(self, url: str) -> dict[str, Any]:
        """Parse Dameng URL into connection parameters."""
        params = self._parse_url(url)
        return {
            "host": params["host"],
            "port": params["port"],
            "user": params["user"],
            "password": params["password"],
        }

    def test_connection(self, url: str, timeout: int) -> bool:
        dmPython = self._get_dmPython()
        try:
            params = self._get_connection_params(url)
            conn = dmPython.connect(
                host=params["host"],
                port=params["port"],
                user=params["user"],
                password=params["password"],
            )
            conn.close()
            return True
        except dmPython.Error as e:
            raise DatabaseConnectionError(str(e)) from e
        except Exception as e:
            raise DatabaseConnectionError(f"Unexpected error: {str(e)}") from e

    def execute_query(
        self, url: str, sql: str, timeout: int
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        dmPython = self._get_dmPython()
        try:
            params = self._get_connection_params(url)
            conn = dmPython.connect(
                host=params["host"],
                port=params["port"],
                user=params["user"],
                password=params["password"],
            )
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
        except dmPython.Error as e:
            raise DatabaseConnectionError(str(e)) from e

    def extract_metadata(self, url: str, timeout: int) -> dict[str, Any]:
        dmPython = self._get_dmPython()
        try:
            params = self._get_connection_params(url)
            conn = dmPython.connect(
                host=params["host"],
                port=params["port"],
                user=params["user"],
                password=params["password"],
            )
            try:
                user = params["user"].upper() if params["user"] else ""
                return self._get_tables_and_views(conn, user)
            finally:
                conn.close()
        except dmPython.Error as e:
            raise MetadataExtractionError(str(e)) from e
        except Exception as e:
            raise MetadataExtractionError(f"Unexpected error: {str(e)}") from e

    def get_system_schemas(self) -> list[str]:
        return self.SYSTEM_SCHEMAS

    def _get_tables_and_views(self, conn: Any, owner: str) -> dict[str, Any]:
        """Get all tables and views with their columns."""
        cursor = conn.cursor()

        system_schemas_placeholder = ",".join(
            [f"'{s}'" for s in self.SYSTEM_SCHEMAS]
        )

        cursor.execute(
            f"""
            SELECT OWNER, TABLE_NAME, 'TABLE' AS TABLE_TYPE
            FROM ALL_TABLES
            WHERE OWNER NOT IN ({system_schemas_placeholder})
            UNION ALL
            SELECT OWNER, VIEW_NAME, 'VIEW' AS TABLE_TYPE
            FROM ALL_VIEWS
            WHERE OWNER NOT IN ({system_schemas_placeholder})
            ORDER BY 1, 2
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
                "type": "table" if obj_type == "TABLE" else "view",
                "columns": columns,
            }

            if obj_type == "TABLE":
                tables.append(obj_info)
            else:
                views.append(obj_info)

        return {"tables": tables, "views": views}

    def _get_columns(
        self, cursor: Any, owner: str, table_name: str
    ) -> list[dict[str, Any]]:
        """Get column information for a table or view."""
        cursor.execute(
            """
            SELECT
                COLUMN_NAME,
                DATA_TYPE,
                NULLABLE,
                DATA_DEFAULT,
                COLUMN_ID
            FROM ALL_TAB_COLUMNS
            WHERE OWNER = ? AND TABLE_NAME = ?
            ORDER BY COLUMN_ID
            """,
            (owner, table_name),
        )

        columns = []
        for row in cursor.fetchall():
            columns.append(
                {
                    "name": row[0],
                    "dataType": row[1],
                    "isNullable": row[2] == "Y",
                    "defaultValue": row[3],
                    "position": row[4],
                }
            )

        return columns
