"""Oracle database adapter."""

import re
from typing import Any

import oracledb

from src.adapters.base import DatabaseAdapter
from src.utils.exceptions import (
    DatabaseConnectionError,
    InvalidUrlError,
    MetadataExtractionError,
)


class OracleAdapter(DatabaseAdapter):
    """Oracle database adapter using python-oracledb (thin mode)."""

    URL_PATTERN = re.compile(r"^oracle://")
    SYSTEM_SCHEMAS = [
        "SYS",
        "SYSTEM",
        "OUTLN",
        "XDB",
        "WMSYS",
        "CTXSYS",
        "MDSYS",
        "ORDDATA",
        "ORDSYS",
        "DBSNMP",
        "APEX_PUBLIC_USER",
        "APPQOSSYS",
        "ANONYMOUS",
        "AUDSYS",
        "DVSYS",
        "FLOWS_FILES",
        "GSMADMIN_INTERNAL",
        "LBACSYS",
        "OJVMSYS",
        "OLAPSYS",
        "ORDPLUGINS",
        "SI_INFORMTN_SCHEMA",
        "SPATIAL_CSW_ADMIN_USR",
        "SPATIAL_WFS_ADMIN_USR",
        "XS$NULL",
    ]

    @property
    def db_type(self) -> str:
        return "oracle"

    @property
    def sqlglot_dialect(self) -> str:
        return "oracle"

    @property
    def default_port(self) -> int:
        return 1521

    def validate_url(self, url: str) -> bool:
        if not url:
            raise InvalidUrlError("Database URL is required")
        if not self.URL_PATTERN.match(url):
            raise InvalidUrlError("Oracle URL must start with 'oracle://'")
        return True

    def _get_dsn(self, url: str) -> tuple[str, str, str]:
        """Parse Oracle URL into DSN and credentials."""
        params = self._parse_url(url)
        service_name = params["database"] or "ORCL"
        dsn = f"{params['host']}:{params['port']}/{service_name}"
        return dsn, params["user"] or "", params["password"] or ""

    def test_connection(self, url: str, timeout: int) -> bool:
        try:
            dsn, user, password = self._get_dsn(url)
            conn = oracledb.connect(user=user, password=password, dsn=dsn)
            conn.close()
            return True
        except oracledb.Error as e:
            raise DatabaseConnectionError(str(e)) from e
        except Exception as e:
            raise DatabaseConnectionError(f"Unexpected error: {str(e)}") from e

    def execute_query(
        self, url: str, sql: str, timeout: int
    ) -> tuple[list[str], list[tuple[Any, ...]]]:
        try:
            dsn, user, password = self._get_dsn(url)
            conn = oracledb.connect(user=user, password=password, dsn=dsn)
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
        except oracledb.Error as e:
            raise DatabaseConnectionError(str(e)) from e

    def extract_metadata(self, url: str, timeout: int) -> dict[str, Any]:
        try:
            dsn, user, password = self._get_dsn(url)
            conn = oracledb.connect(user=user, password=password, dsn=dsn)
            try:
                return self._get_tables_and_views(conn, user.upper())
            finally:
                conn.close()
        except oracledb.Error as e:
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
            WHERE OWNER = :owner AND TABLE_NAME = :table_name
            ORDER BY COLUMN_ID
            """,
            {"owner": owner, "table_name": table_name},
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
