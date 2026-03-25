"""Tests for SQL parser utilities."""

import pytest

from src.utils.sql_parser import ensure_limit, validate_sql
from src.utils.exceptions import SqlValidationError


class TestValidateSql:
    """Tests for validate_sql function."""

    def test_valid_select(self) -> None:
        """Test valid SELECT statement."""
        assert validate_sql("SELECT * FROM users") is True

    def test_valid_select_with_where(self) -> None:
        """Test valid SELECT with WHERE clause."""
        assert validate_sql("SELECT id, name FROM users WHERE active = true") is True

    def test_invalid_insert(self) -> None:
        """Test that INSERT is rejected."""
        with pytest.raises(SqlValidationError):
            validate_sql("INSERT INTO users (name) VALUES ('test')")

    def test_invalid_update(self) -> None:
        """Test that UPDATE is rejected."""
        with pytest.raises(SqlValidationError):
            validate_sql("UPDATE users SET name = 'test'")

    def test_invalid_delete(self) -> None:
        """Test that DELETE is rejected."""
        with pytest.raises(SqlValidationError):
            validate_sql("DELETE FROM users")

    def test_empty_sql(self) -> None:
        """Test that empty SQL is rejected."""
        with pytest.raises(SqlValidationError):
            validate_sql("")

    def test_syntax_error(self) -> None:
        """Test that syntax errors are caught."""
        with pytest.raises(SqlValidationError):
            validate_sql("SELEC * FORM users")


class TestEnsureLimit:
    """Tests for ensure_limit function."""

    def test_adds_limit_when_missing(self) -> None:
        """Test that LIMIT is added when not present."""
        result = ensure_limit("SELECT * FROM users", default_limit=100)
        assert "LIMIT 100" in result.upper()

    def test_preserves_existing_limit(self) -> None:
        """Test that existing LIMIT is preserved."""
        result = ensure_limit("SELECT * FROM users LIMIT 50", default_limit=100)
        assert "LIMIT 50" in result.upper()

    def test_invalid_sql_raises_error(self) -> None:
        """Test that invalid SQL raises an error."""
        with pytest.raises(SqlValidationError):
            ensure_limit("SELEC * FORM users")
