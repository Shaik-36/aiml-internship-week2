"""Builds the Option A notebook. Run: python notebook/build_notebook.py"""
import nbformat as nbf
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell

REPO = "https://github.com/Shaik-36/aiml-internship-week2"

cells = [
new_markdown_cell(f"""# Week 2, Option A: a React app and a FastAPI backend, both in this notebook

By the end you will have the whole application running here, add one new
route to the backend with help from an AI assistant, and write down what the
assistant got right and what it got wrong.

Nothing is installed on your computer. Nothing costs money. No account is
needed beyond the Google one you are already signed in with.

**Run the cells in order, top to bottom.** If something breaks, the error
message is part of the assignment, so keep it rather than clearing it.

Repository: {REPO}"""),

new_markdown_cell("## 1. Get the code\n\n"
"This is the same code everyone on the other options is running. Cloning it "
"is also the first half of how you will hand your work in later."),
new_code_cell(f"!git clone --quiet {REPO} app_code\n"
"%cd app_code\n"
"!ls"),

new_markdown_cell("## 2. Install what is missing\n\n"
"Colab already has most of this. Notice that we are **not** using the pinned "
"versions in `backend/requirements.txt`. Those pins are there so that everyone "
"on a laptop gets the same versions. Forcing them here would make Colab "
"download and swap out packages it already has, and then ask you to restart. "
"Same code, different machine, different rules."),
new_code_cell("!pip install -q fastapi uvicorn sqlalchemy\n"
"import fastapi, uvicorn, sqlalchemy, sklearn\n"
"print('fastapi    ', fastapi.__version__)\n"
"print('uvicorn    ', uvicorn.__version__)\n"
"print('sqlalchemy ', sqlalchemy.__version__)\n"
"print('sklearn    ', sklearn.__version__)"),

new_markdown_cell("## 3. Choose where the tickets live, and how they get sorted\n\n"
"`DATABASE_URL` and `TRIAGE_MODE` are read by the application when it starts. "
"They have to be set **before** the app is imported, because that is the moment "
"the database connection is built. Setting them afterwards does nothing, which "
"is a mistake worth making once on purpose.\n\n"
"`:memory:` means the tickets live in the notebook's memory and vanish when the "
"runtime stops. The people on Options B, C and D point this at a real database "
"instead. Nothing else in the code changes."),
new_code_cell("import os, sys\n"
"os.environ['DATABASE_URL'] = 'sqlite+pysqlite:///:memory:'\n"
"os.environ['TRIAGE_MODE']  = 'model'   # try 'rules' later and compare\n"
"sys.path.insert(0, 'backend')\n"
"print('database:', os.environ['DATABASE_URL'])\n"
"print('triage  :', os.environ['TRIAGE_MODE'])"),

new_markdown_cell("## 4. Start the backend\n\n"
"On a laptop you would type `uvicorn app.main:app` in a terminal. A notebook "
"has no terminal, so the server runs in a background thread instead. "
"`backend/app/notebook_server.py` explains the two adjustments that needs."),
new_code_cell("from app.notebook_server import start\n"
"server, thread = start(8000)"),

new_markdown_cell("## 5. Talk to it from Python first\n\n"
"Before involving a browser, prove the API works on its own. If this cell is "
"happy and the page in step 6 is not, you have learned something useful: the "
"problem is in the browser or the network between them, not in the backend."),
new_code_cell("import urllib.request, json\n"
"def get(path):\n"
"    with urllib.request.urlopen('http://127.0.0.1:8000' + path) as r:\n"
"        return json.load(r)\n"
"\n"
"print(json.dumps(get('/api/health'), indent=2))\n"
"tickets = get('/api/tickets')\n"
"print(f'\\n{len(tickets)} tickets. The first three:')\n"
"for t in tickets[:3]:\n"
"    print(f\"  {t['id']:>3}  {t['category']:<9} {t['priority']:<7} {t['title']}\")"),

new_code_cell("# Raise a ticket from Python and watch the backend sort it by itself.\n"
"body = json.dumps({'title': 'I was charged twice for the same invoice',\n"
"                   'body': 'Two identical payments left my card on Tuesday.'}).encode()\n"
"req = urllib.request.Request('http://127.0.0.1:8000/api/tickets', data=body,\n"
"                             headers={'Content-Type': 'application/json'}, method='POST')\n"
"created = json.load(urllib.request.urlopen(req))\n"
"print('the backend decided:', created['category'], '/', created['priority'],\n"
"      '  (sorted by', created['triaged_by'] + ')')"),

new_markdown_cell("## 6. Now the actual page\n\n"
"The React app is served by the same FastAPI server, from `frontend/`. One "
"server, one address, so there is no CORS to configure and no second port.\n\n"
"The cell below puts that page inside this notebook. Scroll inside the box: "
"raise a ticket, change a status, press re-triage. Every one of those is the "
"browser calling the Python above."),
new_code_cell("from google.colab.output import serve_kernel_port_as_iframe\n"
"serve_kernel_port_as_iframe(8000, height=620)"),

new_markdown_cell("""> **If the box is blank or stuck on "Loading"**, the React and Babel files
> come from a CDN, so a blocked network or a very strict ad blocker will stop
> them. Open the browser console and look for a red line. Note down what it
> says; that observation counts for the write up.

> **You should see a yellow warning** near the top saying the dashboard is not
> working. That is not a mistake. It is your task."""),

new_markdown_cell("""## 7. Your task: add the missing route

The page asks the backend for `GET /api/stats` and gets a 404 back, so the
counters never appear. Open `backend/app/main.py` in the file browser on the
left (click the folder icon) and find the comment that begins `# TICKET:`.

**Ask an AI assistant to write that route for you.** Claude, ChatGPT, Gemini,
whichever you have. Give it the surrounding code so it knows what it is
working with. Then paste the result into the cell below, which replaces the
running app with your edited version.

The marks are not for getting working code out of an assistant. They are for
what you notice afterwards:

* Did the numbers it returned actually match the tickets in the database?
* Did it count rows in Python, or ask the database to count? Which would still
  be sensible with a hundred thousand tickets?
* Did it invent a field, a table or a function that does not exist here?
* Did it repeat itself instead of reusing what was already in the file?
* How many goes did it take, and what did you have to tell it?"""),

new_code_cell("""# Paste the route your assistant wrote between the lines, then run this cell.
# It attaches the route to the already running server, so you do not have to
# restart anything.
from app.main import app
from app.db import Ticket, get_session
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from fastapi import Depends

# ----------------------------- your code below -----------------------------

@app.get("/api/stats")
def stats(session: Session = Depends(get_session)):
    raise NotImplementedError("Replace this with the route your assistant wrote.")

# ----------------------------- your code above -----------------------------

print("Route attached. Re-run the iframe cell above to see whether it works.")"""),

new_markdown_cell("## 8. Check it yourself before you believe it\n\n"
"An assistant will tell you its code is correct. This cell asks the database."),
new_code_cell("""from collections import Counter
truth = get('/api/tickets')
print('counted straight from /api/tickets:')
print('  total      ', len(truth))
print('  by status  ', dict(Counter(t['status'] for t in truth)))
print('  by category', dict(Counter(t['category'] for t in truth)))

try:
    print('\\nwhat your /api/stats route says:')
    print(' ', json.dumps(get('/api/stats')))
    print('\\nDo the two agree? If not, which one is wrong, and how do you know?')
except Exception as e:
    print('\\n/api/stats is not answering yet:', type(e).__name__, e)"""),

new_markdown_cell("""## 9. What to hand in

Save this notebook with all of its output showing (**File > Save**), then
**File > Download > Download .ipynb** and send that file, together with a short
write up of a few hundred words covering:

1. The route you ended up with, and how many attempts it took.
2. One thing the assistant got wrong, quoted, and how you spotted it.
3. What `TRIAGE_MODE=rules` does differently from `model`. Change it in step 3,
   restart the runtime, run everything again, and raise the same ticket twice.
   Which one sorted it better, and are you sure, or is it one lucky ticket?
4. One thing in this notebook you could not explain to someone else yet.

Point 4 is worth as much as the rest. Nobody finishes a week like this with
no gaps, and the useful students are the ones who can name theirs."""),
]

nb = new_notebook(cells=cells)
nb.metadata.kernelspec = {"name": "python3", "display_name": "Python 3"}
nb.metadata.colab = {"provenance": [], "toc_visible": True}
nbf.validator.normalize(nb)
nbf.write(nb, "notebook/Week2_OptionA_React_FastAPI.ipynb")
print("wrote notebook with", len(cells), "cells")
