"""Run the API from inside a notebook.

Normally you start the server from a terminal with `uvicorn app.main:app`.
A notebook has no terminal, so the server has to run in a background thread
of the notebook's own process instead.

Two things make that work:

  * uvicorn normally installs handlers for Ctrl+C and friends. Only the main
    thread is allowed to do that, so it has to be told not to.
  * the thread is a daemon, so it dies with the notebook instead of keeping
    the kernel alive forever.
"""
import threading
import time
import urllib.request

import uvicorn


def start(port: int = 8000, wait: float = 4.0):
    """Start the API in the background and return once it answers."""
    from .main import app

    config = uvicorn.Config(app, host="0.0.0.0", port=port, log_level="warning")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None  # not the main thread

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    deadline = time.time() + wait
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1) as r:
                if r.status == 200:
                    print(f"API is up on port {port}. {r.read().decode()}")
                    return server, thread
        except Exception:
            time.sleep(0.3)

    print(f"The server did not answer within {wait} seconds. "
          f"Thread alive: {thread.is_alive()}. Run the cell again, or restart the runtime.")
    return server, thread
