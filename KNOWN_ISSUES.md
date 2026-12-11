# Known issues

Things that are wrong on purpose, and things that are wrong by accident but
known about. Deliberately kept out of `docs/` so that it is not sitting next
to the guides as a spoiler.

## On purpose

**`GET /api/stats` does not exist.** That is the assignment. The page shows a
yellow warning instead of counters, and `test_stats_is_not_built_yet` checks
that it is still missing.

**The priority rule is crude.** `guess_priority` in `triage.py` counts words
from a fixed list and gives most bugs `low`, which is plainly wrong for a
support desk. There are no priority labels in the data, so it cannot be
scored the way categories can. Option D is asked to decide how it would.

**`unsorted` counts as wrong in the evaluation.** When the keyword rules match
nothing they answer `unsorted`, and `eval/run_eval.py` scores that as an
error. Whether that is fair is a real question: a triage that admits it does
not know is not the same as one that confidently sends a ticket to the wrong
team. Option D may change the scoring, as long as it says so.

## By accident, but known

**The classifier has partly memorised.** It scores 100% on the 50 tickets it
trained on and 76% on the 25 it has not seen. That 24 point gap is normal for
a small model on a small dataset and is not a bug, but anyone quoting the
100% as a result has misread it.

**75 labelled tickets is not many.** The difference between the rules at 68%
and the classifier at 76% is 8%, which on 25 held out tickets is two tickets.
That is well inside the noise. Any conclusion of the form "the model is
better" should carry that caveat.

**In memory SQLite needs help to work at all here.** An in memory database
normally belongs to the connection that created it, and the API serves
requests from a pool of threads, so each one would see a different empty
database. `db.py` uses `StaticPool` and `check_same_thread=False` to force
one shared connection. This is the correct fix for a notebook and the wrong
one for a real deployment, which would use a real database.

**The frontend compiles in the browser.** Babel turns the JSX in `app.jsx`
into JavaScript every time the page loads. That is roughly 3 MB of Babel and
a visible pause on a slow connection. A production React app compiles ahead
of time. It is done this way so that the identical code runs inside Colab,
where there is no npm.

**No authentication.** Anyone who can reach the page can change any ticket.
Deliberate, to keep the surface small, but worth noticing before anyone
copies this shape into something real.

**The LLM mode trusts nothing and checks everything, by design.** A model can
answer with any text at all, so `LlmTriager.categorise` only accepts a reply
that contains one of the five known categories and falls back to `unsorted`.
If you change that, you have given a language model write access to a column
with a fixed set of values.
