"""One database setup for every option.

The only thing that changes between Option A, B, C and D is DATABASE_URL:

    Option A (Colab)   sqlite+pysqlite:///:memory:
    Option B (local)   sqlite+pysqlite:///./tickets.db
    Option C and D     postgresql+psycopg://triage:triage@localhost:5432/triage

That is the whole point of putting the connection string in the environment.
The code below never needs to know which one it got.
"""
import os

from sqlalchemy import create_engine, Integer, String, Text, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool

DEFAULT_URL = "sqlite+pysqlite:///:memory:"
DATABASE_URL = os.environ.get("DATABASE_URL", DEFAULT_URL)


def _engine_kwargs(url: str) -> dict:
    """SQLite needs help that Postgres does not.

    An in-memory SQLite database normally belongs to the connection that made
    it, and every connection gets a fresh empty one. The API runs request
    handlers on a pool of threads, so without StaticPool each request would see
    a different, empty database. StaticPool keeps one connection for everybody,
    and check_same_thread lets the other threads use it.
    """
    if url.startswith("sqlite"):
        kwargs = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url:
            kwargs["poolclass"] = StaticPool
        return kwargs
    return {}


engine = create_engine(DATABASE_URL, **_engine_kwargs(DATABASE_URL))
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass

class RequestMetric(Base):
    __tablename__ = "request_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    duration_ms: Mapped[float] = mapped_column(nullable=False)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False)
    refused: Mapped[bool] = mapped_column(default=False, nullable=False)
    failure_stage: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    estimated_cost_usd: Mapped[float] = mapped_column(default=0.0)

    
class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    category: Mapped[str] = mapped_column(String(40), default="unsorted", nullable=False)
    triaged_by: Mapped[str] = mapped_column(String(20), default="nobody", nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "status": self.status,
            "priority": self.priority,
            "category": self.category,
            "triaged_by": self.triaged_by,
        }


def create_tables() -> None:
    Base.metadata.create_all(engine)


def get_session():
    """FastAPI dependency. One session per request, always closed."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
