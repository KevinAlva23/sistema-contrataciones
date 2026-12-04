"""Entorno de Alembic: usa los modelos de la app y la misma URL de base de datos."""

from alembic import context
from sqlalchemy import create_engine
from sqlmodel import SQLModel

from app import models  # noqa: F401  (registra las tablas)
from app.config import DATABASE_URL

url = context.config.get_main_option("sqlalchemy.url") or DATABASE_URL
engine = create_engine(url)

with engine.connect() as conexion:
    context.configure(connection=conexion, target_metadata=SQLModel.metadata)
    with context.begin_transaction():
        context.run_migrations()
