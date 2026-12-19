import os

# Always use the isolated test database during pytest.
os.environ["DB_NAME"] = "when_i_must_work_test"

import pytest
from sqlalchemy.orm import Session

from app.db.database import engine


@pytest.fixture
def db_session():
    with engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            session.close()
            transaction.rollback()