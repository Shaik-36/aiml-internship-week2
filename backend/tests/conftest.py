"""Every test gets its own empty database.

Setting DATABASE_URL before app.db is imported is the whole trick. If you
import the app first, the engine is already pointing at whatever the
environment said at that moment, and the setting below arrives too late.
"""
import os
import tempfile

import pytest

os.environ.setdefault("TRIAGE_MODE", "rules")


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient

    handle, path = tempfile.mkstemp(suffix=".db")
    os.close(handle)
    monkeypatch.setenv("DATABASE_URL", f"sqlite+pysqlite:///{path}")

    # Rebuild the module so it picks up the url above.
    import importlib
    from app import db as db_module
    importlib.reload(db_module)
    import app.main as main_module
    importlib.reload(main_module)

    with TestClient(main_module.app) as test_client:
        yield test_client

    os.unlink(path)
