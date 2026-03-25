"""Validation utilities."""

import re

from src.utils.exceptions import InvalidUrlError, SqlValidationError

DATABASE_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")


def validate_database_name(name: str) -> None:
    """Validate database connection name."""
    if not name or len(name) > 100:
        raise InvalidUrlError("Database name must be 1-100 characters")

    if not DATABASE_NAME_PATTERN.match(name):
        raise InvalidUrlError(
            "Database name can only contain letters, numbers, underscores, and hyphens"
        )


def validate_database_url(url: str, db_type: str = "postgresql") -> None:
    """Validate database connection URL using the appropriate adapter.

    Args:
        url: Database connection URL
        db_type: Database type (postgresql, mysql, oracle, dameng)

    Raises:
        InvalidUrlError: If URL format is invalid
    """
    from src.adapters.factory import AdapterFactory

    adapter = AdapterFactory.get_adapter(db_type)
    adapter.validate_url(url)


def validate_sql_is_select(sql: str) -> None:
    """Validate that SQL is a SELECT statement."""
    if not sql or not sql.strip():
        raise SqlValidationError("SQL query is required")

    normalized = sql.strip().upper()

    if not normalized.startswith("SELECT"):
        raise SqlValidationError("Only SELECT statements are allowed")

    forbidden_keywords = [
        "INSERT ",
        "UPDATE ",
        "DELETE ",
        "DROP ",
        "CREATE ",
        "ALTER ",
        "TRUNCATE ",
        "GRANT ",
        "REVOKE ",
    ]

    for keyword in forbidden_keywords:
        if keyword in normalized:
            raise SqlValidationError(
                f"Statements containing {keyword.strip()} are not allowed"
            )
