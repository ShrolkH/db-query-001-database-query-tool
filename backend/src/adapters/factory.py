"""Database adapter factory."""

from src.adapters import DatabaseType
from src.adapters.base import DatabaseAdapter
from src.utils.exceptions import UnsupportedDatabaseError


class AdapterFactory:
    """Factory for creating database adapters."""

    _adapters: dict[DatabaseType, type[DatabaseAdapter]] = {}
    _initialized: bool = False

    @classmethod
    def _ensure_initialized(cls) -> None:
        """Lazy initialization of adapters to avoid circular imports."""
        if cls._initialized:
            return

        from src.adapters.postgresql_adapter import PostgreSQLAdapter
        from src.adapters.mysql_adapter import MySQLAdapter
        from src.adapters.oracle_adapter import OracleAdapter
        from src.adapters.dameng_adapter import DamengAdapter

        cls._adapters = {
            DatabaseType.POSTGRESQL: PostgreSQLAdapter,
            DatabaseType.MYSQL: MySQLAdapter,
            DatabaseType.ORACLE: OracleAdapter,
            DatabaseType.DAMENG: DamengAdapter,
        }
        cls._initialized = True

    @classmethod
    def get_adapter(cls, db_type: DatabaseType | str) -> DatabaseAdapter:
        """Get a database adapter instance.

        Args:
            db_type: Database type (string or enum)

        Returns:
            Database adapter instance

        Raises:
            UnsupportedDatabaseError: If database type is not supported
        """
        cls._ensure_initialized()

        if isinstance(db_type, str):
            try:
                db_type = DatabaseType(db_type)
            except ValueError:
                raise UnsupportedDatabaseError(db_type)

        adapter_class = cls._adapters.get(db_type)
        if not adapter_class:
            raise UnsupportedDatabaseError(db_type.value)

        return adapter_class()

    @classmethod
    def register_adapter(
        cls, db_type: DatabaseType, adapter_class: type[DatabaseAdapter]
    ) -> None:
        """Register a new adapter.

        Args:
            db_type: Database type
            adapter_class: Adapter class to register
        """
        cls._ensure_initialized()
        cls._adapters[db_type] = adapter_class

    @classmethod
    def supported_types(cls) -> list[str]:
        """Return list of supported database types."""
        return [t.value for t in DatabaseType]
