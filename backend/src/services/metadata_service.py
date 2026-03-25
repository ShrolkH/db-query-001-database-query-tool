"""Metadata extraction service."""

from typing import Any

from src.adapters.factory import AdapterFactory
from src.config import config


class MetadataService:
    """Service for extracting database metadata."""

    def extract_metadata(self, url: str, db_type: str = "postgresql") -> dict[str, Any]:
        """Extract metadata from a database.

        Args:
            url: Database connection URL
            db_type: Database type (postgresql, mysql, oracle, dameng)

        Returns:
            Dictionary containing tables and views with their column information

        Raises:
            MetadataExtractionError: If extraction fails
        """
        adapter = AdapterFactory.get_adapter(db_type)
        return adapter.extract_metadata(url, config.CONNECTION_TIMEOUT)
