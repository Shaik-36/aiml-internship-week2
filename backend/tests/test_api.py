def test_health_reports_a_working_database(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["tickets"] > 0
    assert body["triage_mode"] in ("rules", "model", "llm")


def test_seed_tickets_are_listed(client):
    tickets = client.get("/api/tickets").json()
    assert len(tickets) == 15
    assert all(t["triaged_by"] == "seed" for t in tickets)


def test_stats_returns_expected_count(client):
    response = client.get("/api/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total"] == 15
    assert stats["by_status"] == {
        "open": 15,
        "pending": 0,
        "closed": 0
    }
    assert stats["by_category"] == {
        "feature": 3,
        "howto": 3,
        "billing": 3,
        "access": 3,
        "bug": 3
    }

def test_metrics_works_with_sqlite_timezone_timestamps(client):
    from datetime import datetime, timezone
    from app.db import RequestMetric, SessionLocal

    session = SessionLocal()
    try:
        session.add(RequestMetric(
            created_at=datetime.now(timezone.utc),
            duration_ms=125.5,
            status_code=200,
            refused=False,
            failure_stage=None,
            tokens_used=0,
            estimated_cost_usd=0.0,
        ))
        session.commit()
    finally:
        session.close()

    response = client.get("/api/metrics")

    assert response.status_code == 200

    metrics = response.json()
    assert metrics["requests"]["last_hour"] == 1
    assert metrics["requests"]["last_24_hours"] == 1
    assert metrics["response_time_ms"]["median"] == 125.5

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
    created = client.post(
        "/api/tickets",
        json={"title": "Something to close"}
    ).json()

    client.patch(
        f"/api/tickets/{created['id']}",
        json={"status": "closed"}
    )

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
    assert client.patch(
        "/api/tickets/1",
        json={"status": "banana"}
    ).status_code == 422


def test_retriage_puts_the_machine_back_in_charge(client):
    client.patch("/api/tickets/1", json={"category": "feature"})
    assert client.get("/api/tickets/1").json()["triaged_by"] == "human"

    again = client.post("/api/tickets/1/retriage").json()
    assert again["triaged_by"] == "rules"


def test_the_frontend_is_served_from_the_same_server(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "Ticket Triage Desk" in page.text

def test_search_tickets_finds_matching_title_or_body(client):
    response = client.get("/api/tickets/search?q=invoice")

    assert response.status_code == 200

    tickets = response.json()

    assert len(tickets) == 1
    assert tickets[0]["title"] == "Invoice total looks wrong"