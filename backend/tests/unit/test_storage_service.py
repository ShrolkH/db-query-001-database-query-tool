"""Tests for storage service."""

from pathlib import Path

import pytest

from src.services.storage_service import StorageService


class TestStorageService:
    """Tests for StorageService."""

    def test_create_connection(self, tmp_path: Path) -> None:
        """Test creating a new database connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        connection, is_new = service.create_connection(
            name="test-db",
            url="postgresql://user:pass@localhost:5432/testdb",
        )

        assert is_new is True
        assert connection.name == "test-db"
        assert connection.url == "postgresql://user:pass@localhost:5432/testdb"

    def test_update_connection(self, tmp_path: Path) -> None:
        """Test updating an existing connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        service.create_connection(
            name="test-db",
            url="postgresql://user:pass@localhost:5432/testdb",
        )

        connection, is_new = service.create_connection(
            name="test-db",
            url="postgresql://user:newpass@localhost:5432/testdb",
        )

        assert is_new is False
        assert connection.url == "postgresql://user:newpass@localhost:5432/testdb"

    def test_list_connections(self, tmp_path: Path) -> None:
        """Test listing all connections."""
        service = StorageService(db_path=tmp_path / "test.db")

        service.create_connection("db1", "postgresql://host1/db1")
        service.create_connection("db2", "postgresql://host2/db2")

        connections = service.list_connections()

        assert len(connections) == 2
        names = [c.name for c in connections]
        assert "db1" in names
        assert "db2" in names

    def test_get_connection(self, tmp_path: Path) -> None:
        """Test getting a specific connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        service.create_connection("test-db", "postgresql://host/db")

        connection = service.get_connection("test-db")

        assert connection is not None
        assert connection.name == "test-db"

    def test_get_nonexistent_connection(self, tmp_path: Path) -> None:
        """Test getting a non-existent connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        connection = service.get_connection("nonexistent")

        assert connection is None

    def test_delete_connection(self, tmp_path: Path) -> None:
        """Test deleting a connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        service.create_connection("test-db", "postgresql://host/db")

        deleted = service.delete_connection("test-db")
        assert deleted is True

        connection = service.get_connection("test-db")
        assert connection is None

    def test_delete_nonexistent_connection(self, tmp_path: Path) -> None:
        """Test deleting a non-existent connection."""
        service = StorageService(db_path=tmp_path / "test.db")

        deleted = service.delete_connection("nonexistent")
        assert deleted is False
