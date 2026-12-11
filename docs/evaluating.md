# Measuring whether the triage is any good

For Option D. Everyone else is welcome to read it.

## The question

The app sorts every ticket into a category by itself. Is it right? "It seems
fine" is not an answer anybody can act on. A number is.

## The data

`backend/app/seed_data.py` holds 75 tickets that a human has labelled:

* `TRAINING`, 50 tickets, 10 per category. The classifier learns from these.
* `HELD_OUT`, 25 tickets, 5 per category. Nothing is ever trained on these.

The split matters more than it looks. Scoring a model on tickets it learned
from tells you whether it can memorise, which is not a thing you need to know.

## Run it

```
cd backend
python eval/run_eval.py rules model
```

That prints, for each mode, accuracy on the training tickets, accuracy on the
held out tickets, the gap between them, and a table showing what got confused
with what.

## What the numbers actually were

Measured on this repository, with the data as shipped:

| | rules | model |
|---|---|---|
| on tickets it was built from | 82% | 100% |
| on tickets it has never seen | 68% | 76% |
| gap | 14% | 24% |
| weakest category | feature, 2 of 5 | access, 3 of 5 |

Three things are worth sitting with.

**The model scores 100% on its own training data.** That is not a good
result, it is a warning. It has partly memorised fifty specific tickets.

**The model is better overall and worse in places.** It beats the rules on
`feature` and `howto` by a distance, and it is *worse* on `billing` and
`access`. An average hides that. The confusion table does not.

**The difference between them is eight percent.** On twenty five tickets,
eight percent is two tickets. Two tickets is well within the range of "we
happened to pick these twenty five". Before telling anyone the model is
better, work out whether you believe a two ticket difference.

## What to do with that

Pick one real improvement, make it, and measure again with the same command.
Report the before and the after, even if the after is worse. Some options:

* The priority rule in `triage.py` is crude. It keys off a list of words and
  gives most bugs `low`. There are no priority labels in the data, so you
  cannot score it the way you score category. Decide how you would, and say
  what you would need.
* Add held out tickets. Does the gap between the two modes survive at 50?
* `unsorted` is what the rules say when nothing matches. It is counted as
  wrong at the moment. Is that fair? A triage that admits it does not know is
  not the same as one that guesses wrong and sends the ticket to the wrong
  team. Make the argument either way, and if you change the scoring, say so.
* The classifier sees the title and body glued together. Try the title alone.

## What to hand in

A short report with the before numbers, what you changed and why, the after
numbers, and an honest sentence about whether the change is real or noise.
A change that did not help, reported clearly, is worth more than a number
that went up for reasons you cannot explain.
