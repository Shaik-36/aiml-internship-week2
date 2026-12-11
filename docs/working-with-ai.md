# Getting a route out of an assistant, and then checking it

Everyone's task this week is the same: add `GET /api/stats` with help from an
AI assistant. The code is the easy part. What you are really practising is
the thing that separates someone who ships from someone who pastes.

## Give it the surrounding code

An assistant that cannot see your file will invent one. Paste the real thing:
the imports at the top of `backend/app/main.py`, the `Ticket` class from
`backend/app/db.py`, and one existing route so it can copy the house style.

A prompt that works:

> Here is a FastAPI route from my project and the SQLAlchemy model it uses.
> [paste them]
> Add a `GET /api/stats` route in the same style. It should return the total
> number of tickets, a count per status and a count per category. Do the
> counting in the database rather than in Python, and use the same
> `Depends(get_session)` pattern as the route above.

Three things made that prompt better than "write me a stats endpoint":
it shows the real code, it says which style to match, and it states a
constraint it would otherwise guess at.

## Then check it, because it will sound right either way

An assistant is fluent whether or not it is correct, and fluency is not
evidence. Work through this list every time.

**Does it run?** Save and watch the uvicorn terminal. A failed reload prints
there, not in the browser.

**Do the numbers match?** Count the tickets another way and compare. From the
command line:

```
curl -s http://localhost:8000/api/tickets | python3 -m json.tool | grep -c '"id"'
```

Or in `psql`, if you are on Options C or D:

```
select status, count(*) from tickets group by status;
```

If the two disagree, your route is wrong, however confident the explanation
was.

**Where did the counting happen?** There are two shapes this answer comes in.

```python
# shape one: everything into Python, then count
tickets = session.scalars(select(Ticket)).all()
by_status = Counter(t.status for t in tickets)
```

```python
# shape two: ask the database to count
rows = session.execute(
    select(Ticket.status, func.count()).group_by(Ticket.status)
).all()
```

Both give the right answer for fifteen tickets. With a hundred thousand, the
first drags every row across the network and builds a hundred thousand Python
objects to throw away. Assistants produce the first shape often, because it
is the more common pattern in the training material. Noticing that is the
point of the exercise.

**Did it invent anything?** A field that is not on the model, a helper that
does not exist, an import from a library you do not have. These are the
easiest errors to catch and the easiest to miss, because they read perfectly.

**Did it repeat itself?** If it wrote its own session handling instead of
using `Depends(get_session)`, it did not read what was already there.

## Write down what happened

Keep a note as you go, not afterwards. For the write up you need:

* how many attempts it took, and what you had to add each time
* one thing it got wrong, quoted exactly
* how you found that out, which should be a check rather than a feeling

"It worked first time" is a legitimate answer if it is true, but then say what
you checked to be sure.

## Never paste a key

If you are using `TRIAGE_MODE=llm`, your Groq key is in `.env` and nowhere
else. Do not paste it into an assistant, a screenshot, a GitHub issue or the
group chat, not even while asking for help. Blur it if it is on screen. If a
key does reach a commit, it is public from that moment: make a new one and
delete the old one rather than trying to tidy up the history.
