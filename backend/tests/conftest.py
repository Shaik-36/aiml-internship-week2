"""Every test gets its own empty database."""

import os
import tempfile
import importlib

import pytest


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient

    handle, path = tempfile.mkstemp(suffix=".db")
    os.close(handle)

    monkeypatch.setenv("DATABASE_URL", f"sqlite+pysqlite:///{path}")

    # Keep API tests predictable, independent of the application mode.
    monkeypatch.setenv("TRIAGE_MODE", "rules")

    # Reload database and application with the test configuration.
    from app import db as db_module
    importlib.reload(db_module)

    import app.main as main_module
    importlib.reload(main_module)

    try:
        with TestClient(main_module.app) as test_client:
            yield test_client
    finally:
        # Close SQLAlchemy connections before deleting the SQLite file.
        db_module.engine.dispose()

        if os.path.exists(path):
            os.unlink(path)
