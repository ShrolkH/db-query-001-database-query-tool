"""SQLite storage service for database connections and metadata."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from src.config import config
from src.models.database import DatabaseConnection
from src.models.metadata import DatabaseMetadata


class StorageService:
    """Service for managing SQLite storage."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or config.DATABASE_PATH
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self) -> None:
        """Initialize database schema."""
        config.ensure_data_dir()
        conn = self._get_connection()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS database_connections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    url TEXT NOT NULL,
                    db_type TEXT NOT NULL DEFAULT 'postgresql',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS database_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    database_id INTEGER NOT NULL,
                    metadata_json TEXT NOT NULL,
                    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS query_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    database_id INTEGER NOT NULL,
                    sql_text TEXT NOT NULL,
                    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    row_count INTEGER,
                    success BOOLEAN,
                    FOREIGN KEY (database_id) REFERENCES database_connections(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_query_history_database_id ON query_history(database_id);
                CREATE INDEX IF NOT EXISTS idx_query_history_executed_at ON query_history(executed_at DESC);
                """
            )
            self._migrate_db(conn)
            conn.commit()
        finally:
            conn.close()

    def _migrate_db(self, conn: sqlite3.Connection) -> None:
        """Run database migrations for existing databases."""
        cursor = conn.execute("PRAGMA table_info(database_connections)")
        columns = [row[1] for row in cursor.fetchall()]

        if "db_type" not in columns:
            conn.execute(
                "ALTER TABLE database_connections ADD COLUMN db_type TEXT NOT NULL DEFAULT 'postgresql'"
            )

    def create_connection(
        self, name: str, url: str, db_type: str = "postgresql"
    ) -> tuple[DatabaseConnection, bool]:
        """Create or update a database connection.

        Args:
            name: Connection name
            url: Database connection URL
            db_type: Database type (postgresql, mysql, oracle, dameng)

        Returns:
            Tuple of (connection, is_new) where is_new is True if created, False if updated.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id FROM database_connections WHERE name = ?", (name,)
            )
            existing = cursor.fetchone()

            now = datetime.now().isoformat()

            if existing:
                conn.execute(
                    "UPDATE database_connections SET url = ?, db_type = ?, updated_at = ? WHERE name = ?",
                    (url, db_type, now, name),
                )
                conn.commit()
                is_new = False
            else:
                conn.execute(
                    "INSERT INTO database_connections (name, url, db_type, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (name, url, db_type, now, now),
                )
                conn.commit()
                is_new = True

            cursor = conn.execute(
                "SELECT * FROM database_connections WHERE name = ?", (name,)
            )
            row = cursor.fetchone()

            return (
                DatabaseConnection(
                    id=row["id"],
                    name=row["name"],
                    url=row["url"],
                    db_type=row["db_type"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                ),
                is_new,
            )
        finally:
            conn.close()

    def list_connections(self) -> list[DatabaseConnection]:
        """List all database connections."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM database_connections ORDER BY name"
            )
            rows = cursor.fetchall()

            return [
                DatabaseConnection(
                    id=row["id"],
                    name=row["name"],
                    url=row["url"],
                    db_type=row["db_type"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                )
                for row in rows
            ]
        finally:
            conn.close()

    def get_connection(self, name: str) -> DatabaseConnection | None:
        """Get a database connection by name."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM database_connections WHERE name = ?", (name,)
            )
            row = cursor.fetchone()

            if not row:
                return None

            return DatabaseConnection(
                id=row["id"],
                name=row["name"],
                url=row["url"],
                db_type=row["db_type"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
        finally:
            conn.close()

    def delete_connection(self, name: str) -> bool:
        """Delete a database connection by name.

        Returns:
            True if deleted, False if not found.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "DELETE FROM database_connections WHERE name = ?", (name,)
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def save_metadata(self, database_id: int, metadata: dict[str, Any]) -> None:
        """Save database metadata."""
        conn = self._get_connection()
        try:
            conn.execute(
                "DELETE FROM database_metadata WHERE database_id = ?",
                (database_id,),
            )
            conn.execute(
                "INSERT INTO database_metadata (database_id, metadata_json, extracted_at) VALUES (?, ?, ?)",
                (database_id, json.dumps(metadata), datetime.now().isoformat()),
            )
            conn.commit()
        finally:
            conn.close()

    def get_metadata(self, database_id: int) -> DatabaseMetadata | None:
        """Get database metadata by database ID."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM database_metadata WHERE database_id = ?",
                (database_id,),
            )
            row = cursor.fetchone()

            if not row:
                return None

            data = json.loads(row["metadata_json"])
            return DatabaseMetadata(
                tables=data.get("tables", []),
                views=data.get("views", []),
                extracted_at=row["extracted_at"],
            )
        finally:
            conn.close()

    def add_query_history(
        self, database_id: int, sql: str, row_count: int, success: bool
    ) -> None:
        """Add a query to history."""
        conn = self._get_connection()
        try:
            conn.execute(
                "INSERT INTO query_history (database_id, sql_text, row_count, success) VALUES (?, ?, ?, ?)",
                (database_id, sql, row_count, success),
            )
            conn.commit()
        finally:
            conn.close()
