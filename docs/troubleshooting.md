# When it does not work

| What you see | What it usually is | What to do |
|---|---|---|
| `error: externally-managed-environment` | Recent Ubuntu and macOS refuse to let pip touch the system Python | Make a virtual environment. See [running locally](running-locally.md) step 2. |
| `python3: command not found` | Windows usually calls it `python` | Use `python`. If neither works, install from python.org and tick "Add to PATH". |
| `ModuleNotFoundError: No module named 'app'` | You are in the wrong folder | `cd backend` first. The server is started from there. |
| `ModuleNotFoundError: No module named 'fastapi'` | The virtual environment is not active in this terminal | Your prompt should start with `(.venv)`. Activate it again; each new terminal needs it. |
| `Address already in use` on 8000 | Something else has the port | Stop that thing. Do not move the server to another port: the page and the server have to agree on one address. |
| Page loads but stays on "Loading" | React and Babel come from a CDN and did not arrive | Open the browser console. A blocked CDN or a strict ad blocker is the usual cause. |
| Page is blank, console says something about JSX | A syntax error in `frontend/app.jsx` | Babel reports the line. Unlike Python, nothing restarts, so just reload the page after fixing. |
| Edited Python, nothing changed | The reload failed | Look at the uvicorn terminal. A syntax error stops the restart and the old code keeps running. |
| `/api/health` says sqlite, you wanted Postgres | The variable was set in a different terminal, or after the server started | Set it in the same terminal, then start uvicorn. |
| `connection refused` to Postgres | The container is up but not healthy yet | `docker compose ps` and wait for `healthy`. |
| `Cannot connect to the Docker daemon` | Docker Desktop is not running | Start it and wait for it to settle. |
| Tickets vanish when you restart | `DATABASE_URL` is `:memory:` | That is what in memory means. Point it at a file or at Postgres. |
| Tests pass alone, fail together | Shared state between tests | Each test here gets its own temporary database. If you added one, make sure it does too. |
| `TRIAGE_MODE=llm` but nothing changes | No key, so it quietly fell back to rules | The startup line says which mode is live. `/api/health` says too. |
| First `pip install` takes ages | scikit-learn is large | Normal. About 70 MB, once. |

## Getting unstuck properly

Before asking, get these three things. With them, almost anyone can help you
in a minute; without them, nobody can.

1. **The exact error.** All of it, as text, not a photo of a screen.
2. **What you ran**, and from which folder.
3. **What you expected instead.**

Then say what you already tried. If a key is visible anywhere in what you are
about to paste, remove it first.

## Asking an assistant for help

Paste the whole traceback, not the last line. The last line says what broke;
the lines above say where. An assistant given only the last line will guess
at the where, and it will guess plausibly and often wrongly.
