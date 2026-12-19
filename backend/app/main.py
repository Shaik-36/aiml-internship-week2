"""The ticket triage API.

Run it:      uvicorn app.main:app --reload --port 8000
Then open:   http://localhost:8000

The frontend is served by this same server, so there is one port, one
origin and no CORS to configure. The React code lives in ../frontend.
"""
import os
import time
from datetime import datetime, timezone, timedelta
from statistics import median
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .db import Ticket, RequestMetric, SessionLocal, create_tables, get_session
from .schemas import NewTicket, TicketOut, TicketUpdate
from .seed_data import TRAINING
from .triage import build_triager, guess_priority

FRONTEND = Path(__file__).resolve().parents[2] / "frontend"

triager = build_triager()


def starter_tickets(per_category: int = 3) -> list[tuple[str, str, str]]:
    """A few from every category, so the demo page is not all one colour."""
    seen: dict[str, int] = {}
    chosen = []
    for title, body, category in TRAINING:
        if seen.get(category, 0) < per_category:
            seen[category] = seen.get(category, 0) + 1
            chosen.append((title, body, category))
    return chosen


def seed_if_empty(session: Session) -> int:
    """Put a handful of tickets in so the page is never empty on first run."""
    if session.scalar(select(Ticket).limit(1)):
        return 0
    rows = starter_tickets()
    for title, body, category in rows:
        session.add(Ticket(
            title=title, body=body, category=category, triaged_by="seed",
            priority=guess_priority(title, body, category),
        ))
    session.commit()
    return len(rows)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    from .db import SessionLocal
    with SessionLocal() as session:
        added = seed_if_empty(session)
    if added:
        print(f"Seeded {added} tickets. Triage mode: {triager.name}")
    yield


app = FastAPI(title="Ticket Triage Desk", lifespan=lifespan)
@app.middleware("http")
async def track_requests(request: Request, call_next):
    start_time = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    finally:
        duration_ms = (time.perf_counter() - start_time) * 1000

        if request.url.path.startswith("/api/") and request.url.path != "/api/metrics":
            refused = 400 <= status_code < 500

            if status_code >= 500:
                failure_stage = "api_request"
            elif refused:
                failure_stage = "request_validation"
            else:
                failure_stage = None

            try:
                with SessionLocal() as session:
                    metric = RequestMetric(
                        created_at=datetime.now(timezone.utc),
                        duration_ms=duration_ms,
                        status_code=status_code,
                        refused=refused,
                        failure_stage=failure_stage,
                        tokens_used=0,
                        estimated_cost_usd=0.0,
                    )
                    session.add(metric)
                    session.commit()
            except Exception as exc:
                print(f"Request metric recording failed: {exc}")

@app.exception_handler(Exception)
async def unhandled(request, exc):
    """Never show a stack trace to the browser, but do say something useful."""
    return JSONResponse(status_code=500,
                        content={"detail": f"{type(exc).__name__}: {exc}"})


@app.get("/api/health")
def health(session: Session = Depends(get_session)):
    return {
        "status": "ok",
        "tickets": session.scalar(select(func.count()).select_from(Ticket)),
        "triage_mode": triager.name,
        "database": os.environ.get("DATABASE_URL", "sqlite+pysqlite:///:memory:").split("://")[0],
    }

@app.get("/api/stats")
def get_stats(session: Session = Depends(get_session)):
    total = session.scalar(
        select(func.count()).select_from(Ticket)
    )

    status_results = session.execute(
        select(Ticket.status, func.count())
        .group_by(Ticket.status)
    ).all()

    category_results = session.execute(
        select(Ticket.category, func.count())
        .group_by(Ticket.category)
    ).all()

    by_status = {
        "open": 0,
        "pending": 0,
        "closed": 0,
    }

    for status, count in status_results:
        by_status[status] = count

    by_category = {
        category: count
        for category, count in category_results
    }

    return {
        "total": total,
        "by_status": by_status,
        "by_category": by_category,
    }
@app.get("/api/tickets", response_model=list[TicketOut])
def list_tickets(status: Optional[str] = None, category: Optional[str] = None,
                 session: Session = Depends(get_session)):
    query = select(Ticket).order_by(Ticket.id)
    if status:
        query = query.where(Ticket.status == status)
    if category:
        query = query.where(Ticket.category == category)
    return [t.as_dict() for t in session.scalars(query).all()]


@app.post("/api/tickets", response_model=TicketOut, status_code=201)
def create_ticket(payload: NewTicket, session: Session = Depends(get_session)):
    category = triager.categorise(payload.title, payload.body)
    ticket = Ticket(
        title=payload.title,
        body=payload.body,
        category=category,
        triaged_by=triager.name,
        priority=payload.priority or guess_priority(payload.title, payload.body, category),
    )
    session.add(ticket)
    session.commit()
    return ticket.as_dict()

@app.get("/api/metrics")
def get_metrics(session: Session = Depends(get_session)):
    now = datetime.now(timezone.utc)
    one_hour_ago = now - timedelta(hours=1)
    one_day_ago = now - timedelta(days=1)

    # Retrieve requests from the last 24 hours.
    records = session.scalars(
        select(RequestMetric)
        .where(RequestMetric.created_at >= one_day_ago)
        .order_by(RequestMetric.created_at)
    ).all()

    last_hour = session.scalar(
        select(func.count(RequestMetric.id)).where(
            RequestMetric.created_at >= one_hour_ago
        )
    ) or 0

    refused = [r for r in records if r.refused]

    failure_stages = {}
    for record in records:
        if record.failure_stage:
            failure_stages[record.failure_stage] = (
                failure_stages.get(record.failure_stage, 0) + 1
            )

    durations = sorted(r.duration_ms for r in records)

    def percentile(values, percentile_value):
        if not values:
            return 0
        index = int((len(values) - 1) * percentile_value)
        return round(values[index], 2)

    refusal_rate = (
        round(len(refused) / len(records) * 100, 2)
        if records else 0
    )

    return {
        "requests": {
            "last_hour": last_hour,
            "last_24_hours": len(records),
        },
        "refusals": {
            "count": len(refused),
            "percentage": refusal_rate,
            "failure_stages": failure_stages,
        },
        "response_time_ms": {
            "median": round(median(durations), 2) if durations else 0,
            "p95": percentile(durations, 0.95),
        },
        "tokens": {
            "total": sum(r.tokens_used or 0 for r in records),
        },
        "approximate_cost_usd": round(
            sum(r.estimated_cost_usd or 0 for r in records), 6
        ),
    }
@app.get("/api/tickets/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, session: Session = Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail=f"No ticket with id {ticket_id}")
    return ticket.as_dict()


@app.patch("/api/tickets/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, payload: TicketUpdate,
                  session: Session = Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail=f"No ticket with id {ticket_id}")
    changes = payload.model_dump(exclude_none=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Send at least one field to change")
    for field, value in changes.items():
        setattr(ticket, field, value)
        if field == "category":
            ticket.triaged_by = "human"
    session.commit()
    return ticket.as_dict()


@app.post("/api/tickets/{ticket_id}/retriage", response_model=TicketOut)
def retriage(ticket_id: int, session: Session = Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail=f"No ticket with id {ticket_id}")
    ticket.category = triager.categorise(ticket.title, ticket.body)
    ticket.triaged_by = triager.name
    ticket.priority = guess_priority(ticket.title, ticket.body, ticket.category)
    session.commit()
    return ticket.as_dict()


# ---------------------------------------------------------------------------
# TICKET: there is no /api/stats route yet.
#
# The dashboard at the top of the page asks for it and gets a 404, so the
# counters stay at zero. Your job this week is to add it, with help from an
# AI assistant, and then check what the assistant actually wrote.
#
# It should answer with something like:
#   {"total": 12, "by_status": {"open": 9, ...}, "by_category": {"bug": 3, ...}}
#
# Two things worth doing after the assistant hands you code:
#   1. Count the tickets yourself and see whether the numbers agree.
#   2. Ask whether it counted in Python or in the database, and why that
#      matters once there are a hundred thousand rows.
# ---------------------------------------------------------------------------


# The page itself, and the files it loads.
#
# Note that the static files are mounted at /static rather than at /. A mount
# at / matches every path, and routes are tried in the order they were added,
# so anything registered after it would never be reached. That would include
# the route you are about to write. Mounting under a prefix and giving the
# page its own exact route keeps / free for the API.

@app.get("/api/stats")
def stats(session: Session = Depends(get_session)):
    total = session.scalar(
        select(func.count()).select_from(Ticket)
    )

    status_rows = session.execute(
        select(Ticket.status, func.count(Ticket.id))
        .group_by(Ticket.status)
    ).all()

    category_rows = session.execute(
        select(Ticket.category, func.count(Ticket.id))
        .group_by(Ticket.category)
    ).all()

    return {
        "total": total,
        "by_status": {status: count for status, count in status_rows},
        "by_category": {category: count for category, count in category_rows},
    }

if FRONTEND.is_dir():
    app.mount("/static", StaticFiles(directory=str(FRONTEND)), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(FRONTEND / "index.html")
