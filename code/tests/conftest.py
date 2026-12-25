import psycopg
import pytest

import app as app_module
from app import app

TEST_DB_URL = "postgresql://student:student@localhost:5432/students_test"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app_module, "DATABASE_URL", TEST_DB_URL)
    with psycopg.connect(TEST_DB_URL, autocommit=True) as conn:
        conn.execute("TRUNCATE students RESTART IDENTITY")
    return app.test_client()
