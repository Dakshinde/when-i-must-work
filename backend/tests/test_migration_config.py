from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory


BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_alembic_uses_backend_migrations_without_static_database_url():
    config = Config(str(BACKEND_DIR / "alembic.ini"))

    assert Path(config.get_main_option("script_location")).resolve() == BACKEND_DIR / "migrations"
    assert config.get_main_option("sqlalchemy.url") is None
    assert ScriptDirectory.from_config(config).dir == str(BACKEND_DIR / "migrations")
