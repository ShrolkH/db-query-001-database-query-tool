"""Custom exceptions for the database query tool."""

from typing import Any


class AppException(Exception):
    """Base application exception."""

    def __init__(
        self,
        message: str,
        detail: str | None = None,
        code: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail
        self.code = code

    def to_dict(self) -> dict[str, Any]:
        """Convert exception to dictionary for JSON response."""
        result: dict[str, Any] = {"message": self.message}
        if self.detail:
            result["detail"] = self.detail
        if self.code:
            result["code"] = self.code
        return result


class DatabaseNotFoundError(AppException):
    """Raised when a database connection is not found."""

    def __init__(self, name: str) -> None:
        super().__init__(
            message="Database not found",
            detail=f"No database connection with name '{name}' exists",
            code="DATABASE_NOT_FOUND",
        )


class DatabaseConnectionError(AppException):
    """Raised when database connection fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="Database connection failed",
            detail=detail,
            code="CONNECTION_FAILED",
        )


class InvalidUrlError(AppException):
    """Raised when database URL is invalid."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="Invalid database URL",
            detail=detail,
            code="INVALID_URL",
        )


class SqlValidationError(AppException):
    """Raised when SQL validation fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="SQL validation failed",
            detail=detail,
            code="INVALID_SQL",
        )


class SqlExecutionError(AppException):
    """Raised when SQL execution fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="SQL execution failed",
            detail=detail,
            code="EXECUTION_FAILED",
        )


class LlmError(AppException):
    """Raised when LLM API call fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="LLM service error",
            detail=detail,
            code="LLM_ERROR",
        )


class MetadataExtractionError(AppException):
    """Raised when metadata extraction fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message="Metadata extraction failed",
            detail=detail,
            code="METADATA_EXTRACTION_FAILED",
        )


class UnsupportedDatabaseError(AppException):
    """Raised when database type is not supported."""

    def __init__(self, db_type: str) -> None:
        from src.adapters.factory import AdapterFactory

        supported = AdapterFactory.supported_types()
        super().__init__(
            message="Unsupported database type",
            detail=f"Database type '{db_type}' is not supported. Supported types: {', '.join(supported)}",
            code="UNSUPPORTED_DATABASE",
        )
