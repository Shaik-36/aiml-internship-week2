# Ticket Triage Desk

A small support desk. Tickets come in, the backend sorts each one into a
category before saving it, and a React page shows them.

It is deliberately ordinary. The interesting part is not the product, it is
that the same code runs four different ways depending on two environment
variables, and that one route is missing on purpose.

```
frontend/      React, loaded straight into the browser. No build step.
backend/app/   FastAPI, SQLAlchemy, and three ways of sorting a ticket
backend/tests/ 22 tests that pass before you touch anything
backend/eval/  measuring whether the sorting is any good
docs/          how to run it, and what to do when it will not
notebook/      the whole thing inside a Colab notebook
```

## The one that applies to you

| | where the tickets live | how they get sorted | you need |
|---|---|---|---|
| **A** | the notebook's memory | a trained classifier | a browser |
| **B** | a SQLite file | keyword rules | Python |
| **C** | Postgres in Docker | a classifier, or a hosted model | Python, Docker |
| **D** | Postgres in Docker | whichever you chose, measured | Python, Docker |

Your assignment sheet says which one is yours. Start there, not here.

## Running it

Option A: open `notebook/Week2_OptionA_React_FastAPI.ipynb` in Google Colab
and run the cells.

Everything else: [docs/running-locally.md](docs/running-locally.md).

The short version, once Python 3.11 or newer is in place:

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --reload --port 8000
```

Then open http://localhost:8000

## The two variables that change everything

```
DATABASE_URL   sqlite+pysqlite:///:memory:                                in memory
               sqlite+pysqlite:///./tickets.db                            a file
               postgresql+psycopg://triage:triage@localhost:5433/triage   Postgres

TRIAGE_MODE    rules    keyword matching, nothing to install
               model    a scikit-learn classifier trained at startup
               llm      a hosted model, needs GROQ_API_KEY
```

No code changes between those. That is the point of them being variables.
`GET /api/health` tells you which ones are actually live, which is worth
checking before believing anything else.

## The routes

| | |
|---|---|
| `GET /api/health` | is it alive, which database, which triage mode |
| `GET /api/tickets` | all tickets, `?status=` and `?category=` to filter |
| `POST /api/tickets` | raise one. The backend sorts it before saving |
| `GET /api/tickets/{id}` | one ticket |
| `PATCH /api/tickets/{id}` | change status, priority or category |
| `POST /api/tickets/{id}/retriage` | sort it again with the current mode |
| `GET /api/stats` | **does not exist yet. That is your job.** |

Interactive documentation, generated from the code, is at
http://localhost:8000/docs once the server is running.

## Your task

The dashboard at the top of the page asks for `/api/stats`, gets a 404, and
shows a yellow warning instead of counters. Add that route with help from an
AI assistant, then check what the assistant actually gave you.

There is a comment marked `# TICKET:` in `backend/app/main.py` with the
detail. [docs/working-with-ai.md](docs/working-with-ai.md) covers how to ask,
and more importantly how to check the answer.

## Keys

There is only one, it is optional, and it is free: a Groq key, needed only
for `TRIAGE_MODE=llm`. Without it the app says so and uses the rules instead,
so nothing breaks.

It goes in `.env`, which is in `.gitignore`. Never in code, never in a
screenshot, never in the group chat, not even while asking for help. If one
does reach a commit, it is public from that second: make a new key and delete
the old one.
