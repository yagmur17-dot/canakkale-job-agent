"""Alembic ortamı. Veritabanı adresi `.env` içindeki DATABASE_URL'den okunur."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context

from agent.config import get_settings
from agent.memory.db import make_engine
from agent.memory.tables import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
database_url = get_settings().database_url


def run_migrations_offline() -> None:
    """Veritabanına bağlanmadan SQL çıktısı üretir (`alembic upgrade head --sql`)."""
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Veritabanına bağlanıp migration'ları uygular."""
    engine = make_engine(database_url)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # SQLite ALTER TABLE desteği sınırlı olduğundan batch kipi kullanılır.
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
