"""SQLAlchemy 2.0 tablo tanımları.

Tablolar (jobs, scores, feedback, runs, run_sources, notifications) bir sonraki
adımda ilk Alembic migration'ı ile birlikte eklenecek.
"""

from __future__ import annotations

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Alembic'in kısıt adlarını tutarlı üretmesi için (SQLite'ta batch migration gerektirir).
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Tüm tabloların taban sınıfı."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
