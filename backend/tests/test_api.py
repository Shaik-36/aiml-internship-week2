def test_health_reports_a_working_database(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["tickets"] > 0
    assert body["triage_mode"] in ("rules", "model", "llm")


def test_seed_tickets_are_listed(client):
    tickets = client.get("/api/tickets").json()
    assert len(tickets) == 15
    assert all(t["triaged_by"] == "seed" for t in tickets)


def test_creating_a_ticket_sorts_it(client):
    response = client.post("/api/tickets", json={
        "title": "Refund has not arrived yet",
        "body": "The refund was approved last week and no money has come back.",
    })
    assert response.status_code == 201
    ticket = response.json()
    assert ticket["category"] == "billing"
    assert ticket["triaged_by"] == "rules"
    assert ticket["status"] == "open"


def test_a_title_that_is_too_short_is_refused(client):
    response = client.post("/api/tickets", json={"title": "hi"})
    assert response.status_code == 422


def test_filtering_by_status(client):
    created = client.post("/api/tickets", json={"title": "Something to close"}).json()
    client.patch(f"/api/tickets/{created['id']}", json={"status": "closed"})
    closed = client.get("/api/tickets?status=closed").json()
    assert [t["id"] for t in closed] == [created["id"]]


def test_filtering_by_category(client):
    bugs = client.get("/api/tickets?category=bug").json()
    assert bugs
    assert all(t["category"] == "bug" for t in bugs)


def test_missing_ticket_gives_404_with_a_readable_message(client):
    response = client.get("/api/tickets/9999")
    assert response.status_code == 404
    assert "9999" in response.json()["detail"]


def test_patching_a_category_marks_it_as_human(client):
    response = client.patch("/api/tickets/1", json={"category": "feature"})
    assert response.status_code == 200
    assert response.json()["triaged_by"] == "human"


def test_patching_nothing_is_an_error(client):
    assert client.patch("/api/tickets/1", json={}).status_code == 400


def test_an_invalid_status_is_refused(client):
    assert client.patch("/api/tickets/1", json={"status": "banana"}).status_code == 422


def test_retriage_puts_the_machine_back_in_charge(client):
    client.patch("/api/tickets/1", json={"category": "feature"})
    assert client.get("/api/tickets/1").json()["triaged_by"] == "human"
    again = client.post("/api/tickets/1/retriage").json()
    assert again["triaged_by"] == "rules"


def test_the_frontend_is_served_from_the_same_server(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "Ticket Triage Desk" in page.text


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
