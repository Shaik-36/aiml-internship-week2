# Running it on your own machine

You need Python 3.11 or newer. Nothing else. There is no Node, no npm and no
build step, because the React code is turned into plain JavaScript in the
browser rather than ahead of time.

Check your Python first:

```
python3 --version
```

If that says 3.10 or lower, or `python3` is not found, see
[troubleshooting](troubleshooting.md) before going further.

## 1. Get the code

```
git clone https://github.com/Shaik-36/aiml-internship-week2
cd aiml-internship-week2
```

## 2. Make a virtual environment

This is not optional on most machines. Recent Ubuntu and recent macOS refuse
to let pip install into the system Python at all, with a message about an
`externally-managed-environment`. A virtual environment is a private copy of
Python for this project, and it is what the error is asking for.

On macOS or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, in PowerShell:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Your prompt should now start with `(.venv)`. If PowerShell refuses with
something about execution policies, run
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first, which
applies to that one window only.

## 3. Install the dependencies

```
pip install -r backend/requirements.txt
```

About 70 MB, mostly scikit-learn. It takes a minute or two the first time.

## 4. Tell it where the tickets live

```
cp .env.example .env
```

The default in that file is a SQLite file called `tickets.db`, which is all
Option B needs. Options C and D point it at Postgres instead, which
[docker-and-postgres](docker-and-postgres.md) covers.

Nothing reads `.env` automatically. Either set the variables in your shell:

```
export DATABASE_URL="sqlite+pysqlite:///./tickets.db"
export TRIAGE_MODE=rules
```

or on Windows PowerShell:

```
$env:DATABASE_URL="sqlite+pysqlite:///./tickets.db"
$env:TRIAGE_MODE="rules"
```

## 5. Start it

```
cd backend
uvicorn app.main:app --reload --port 8000
```

Then open **http://localhost:8000** in a browser.

Use `localhost`, not `127.0.0.1`. They are usually the same machine, but
browsers treat them as different origins, and mixing them is a reliable way
to spend an hour on a problem that is not real.

You should see fifteen tickets and a yellow warning saying the dashboard is
not working. The warning is meant to be there. It is the task.

`--reload` means the server restarts whenever you save a Python file. Watch
the terminal when you edit something: if your change has a syntax error, the
restart fails and the message appears there, not in the browser.

## 6. Run the tests

In another terminal, with the virtual environment activated:

```
cd backend
python -m pytest
```

Twenty two tests. They all pass before you change anything. If they do not,
something is wrong with the setup rather than with your work, so fix that
first.

## Stopping

`Ctrl+C` in the terminal running uvicorn. If port 8000 is already taken when
you start, something else is using it. Stop that thing rather than moving to
another port: the page and the server have to agree on one address, and
changing the port in one place only breaks them apart.
