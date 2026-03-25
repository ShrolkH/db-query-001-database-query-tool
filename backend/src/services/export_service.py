"""Export service for query results."""

import csv
import io
import json
from datetime import datetime
from decimal import Decimal
from typing import Any

from src.models.query import ExportFormat, QueryResponse


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that handles Decimal types."""

    def default(self, o: object) -> Any:
        if isinstance(o, Decimal):
            return float(o)
        return super().default(o)


class ExportService:
    """Service for exporting query results to various formats."""

    def to_csv(self, response: QueryResponse) -> bytes:
        """Convert query response to CSV format.

        Args:
            response: Query response with columns and rows

        Returns:
            CSV content as bytes (UTF-8 with BOM for Excel compatibility)
        """
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=response.columns)
        writer.writeheader()
        writer.writerows(response.rows)
        return output.getvalue().encode("utf-8-sig")

    def to_json(self, response: QueryResponse) -> bytes:
        """Convert query response to JSON format.

        Args:
            response: Query response with columns and rows

        Returns:
            JSON content as bytes (UTF-8)
        """
        data: dict[str, Any] = {
            "columns": response.columns,
            "rows": response.rows,
            "rowCount": response.row_count,
            "exportedAt": datetime.now().isoformat(),
        }
        return json.dumps(
            data, ensure_ascii=False, indent=2, cls=DecimalEncoder
        ).encode("utf-8")

    def generate_filename(self, format: ExportFormat) -> str:
        """Generate a filename with timestamp.

        Args:
            format: Export format (csv or json)

        Returns:
            Generated filename with timestamp
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"query_result_{timestamp}.{format.value}"

    def export(self, response: QueryResponse, format: ExportFormat) -> bytes:
        """Export query response to specified format.

        Args:
            response: Query response with columns and rows
            format: Export format (csv or json)

        Returns:
            Exported content as bytes
        """
        if format == ExportFormat.CSV:
            return self.to_csv(response)
        return self.to_json(response)

    def get_media_type(self, format: ExportFormat) -> str:
        """Get the media type for the export format.

        Args:
            format: Export format (csv or json)

        Returns:
            Media type string
        """
        if format == ExportFormat.CSV:
            return "text/csv; charset=utf-8"
        return "application/json; charset=utf-8"
