"""SQL parsing and validation using sqlglot."""

import sqlglot
from sqlglot import exp

from src.config import config
from src.utils.exceptions import SqlValidationError


def _get_dialect(db_type: str) -> str:
    """Get sqlglot dialect for database type."""
    from src.adapters.factory import AdapterFactory

    adapter = AdapterFactory.get_adapter(db_type)
    return adapter.sqlglot_dialect


def validate_sql(sql: str, db_type: str = "postgresql") -> bool:
    """Validate SQL syntax and ensure it's a SELECT statement.

    Args:
        sql: SQL query string
        db_type: Database type (postgresql, mysql, oracle, dameng)

    Returns:
        True if valid SELECT statement

    Raises:
        SqlValidationError: If SQL is invalid or not a SELECT
    """
    if not sql or not sql.strip():
        raise SqlValidationError("SQL query is required")

    dialect = _get_dialect(db_type)

    try:
        parsed = sqlglot.parse_one(sql, dialect=dialect)

        if not isinstance(parsed, exp.Select):
            raise SqlValidationError("Only SELECT statements are allowed")

        return True
    except sqlglot.errors.ParseError as e:
        raise SqlValidationError(f"SQL syntax error: {str(e)}") from e


def ensure_limit(
    sql: str, db_type: str = "postgresql", default_limit: int | None = None
) -> str:
    """Ensure SQL has a LIMIT clause, adding one if not present.

    Args:
        sql: SQL query string
        db_type: Database type (postgresql, mysql, oracle, dameng)
        default_limit: Default limit to add if not present

    Returns:
        SQL with LIMIT clause

    Raises:
        SqlValidationError: If SQL cannot be parsed
    """
    if default_limit is None:
        default_limit = config.DEFAULT_QUERY_LIMIT

    dialect = _get_dialect(db_type)

    try:
        parsed = sqlglot.parse_one(sql, dialect=dialect)

        if not isinstance(parsed, exp.Select):
            raise SqlValidationError("Only SELECT statements are allowed")

        if not parsed.args.get("limit"):
            parsed = parsed.limit(default_limit)

        return parsed.sql(dialect=dialect)
    except sqlglot.errors.ParseError as e:
        raise SqlValidationError(f"SQL syntax error: {str(e)}") from e


def normalize_sql(sql: str, db_type: str = "postgresql") -> str:
    """Normalize SQL for consistent formatting.

    Args:
        sql: SQL query string
        db_type: Database type (postgresql, mysql, oracle, dameng)

    Returns:
        Normalized SQL string

    Raises:
        SqlValidationError: If SQL cannot be parsed
    """
    dialect = _get_dialect(db_type)

    try:
        parsed = sqlglot.parse_one(sql, dialect=dialect)
        return parsed.sql(dialect=dialect, pretty=True)
    except sqlglot.errors.ParseError as e:
        raise SqlValidationError(f"SQL syntax error: {str(e)}") from e
