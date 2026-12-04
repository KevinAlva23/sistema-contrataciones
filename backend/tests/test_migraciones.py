"""Si cambias un modelo sin crear su migración, esta prueba falla."""

from pathlib import Path

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine
from sqlmodel import SQLModel

RAIZ = Path(__file__).resolve().parents[1]


def test_las_migraciones_coinciden_con_los_modelos(tmp_path: Path) -> None:
    url = f"sqlite:///{tmp_path / 'migracion.db'}"
    cfg = Config(str(RAIZ / "alembic.ini"))
    cfg.set_main_option("script_location", str(RAIZ / "alembic"))
    cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(cfg, "head")
    with create_engine(url).connect() as conexion:
        diferencias = compare_metadata(MigrationContext.configure(conexion), SQLModel.metadata)
    assert not diferencias, diferencias
