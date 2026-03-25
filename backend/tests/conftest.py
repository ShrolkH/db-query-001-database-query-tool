"""Pytest configuration and fixtures."""

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_PATH"] = str(Path(tempfile.gettempdir()) / "test_app.db")

from src.main import app
from src.services.storage_service import StorageService


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Create a test client for the FastAPI app."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def storage_service(tmp_path: Path) -> StorageService:
    """Create a storage service with a temporary database."""
    db_path = tmp_path / "test.db"
    return StorageService(db_path=db_path)
