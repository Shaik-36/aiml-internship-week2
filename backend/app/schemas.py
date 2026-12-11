"""What the API accepts and promises to return.

Pydantic checks every incoming body against these before your code runs,
which is why the handlers below never have to ask "is this a string?".
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field

Status = Literal["open", "pending", "closed"]
Priority = Literal["low", "medium", "high"]


class NewTicket(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    body: str = Field(default="", max_length=5000)
    priority: Optional[Priority] = None


class TicketUpdate(BaseModel):
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    category: Optional[str] = None


class TicketOut(BaseModel):
    id: int
    title: str
    body: str
    status: str
    priority: str
    category: str
    triaged_by: str
