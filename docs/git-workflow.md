# Branch, commit, pull request

If you have never opened a pull request, this is the page to follow. The
commands are the same everywhere; the habits are what people notice.

## Make a branch before you change anything

```
git switch -c add-stats-route
```

Not `main`. Branching costs nothing and means you can throw the attempt away
without losing the working version.

## Commit as you go

```
git status                 what have I actually changed
git add backend/app/main.py
git commit -m "Add /api/stats with counts by status and category"
```

Use `git status` before every `git add`, and add the files you mean rather
than `git add -A`. The second is how `.env` files and database files end up
in public repositories.

A commit message says what changed and why. "fix", "update" and "changes"
say nothing. Someone reading the history in six months is usually you.

## Push and open the pull request

```
git push -u origin add-stats-route
```

GitHub prints a link. Open it, or go to the repository and press the
**Compare & pull request** button that appears.

The description is the part that gets read. Say what you changed, how you
checked it, and anything you are unsure about. "I am not sure whether this
should count closed tickets" is a good line to include, not a weakness.

## When main has moved on

Someone else's work gets merged while yours is open. Bring it into your
branch:

```
git switch add-stats-route
git fetch origin
git merge origin/main
```

If the same lines changed on both sides, git stops and writes both versions
into the file:

```
<<<<<<< HEAD
    return {"total": total, "by_status": by_status}
=======
    return {"total": total, "by_status": by_status, "by_category": by_category}
>>>>>>> origin/main
```

**Read the labels carefully, because they are the opposite of what most
people assume.** You ran `git merge origin/main`, so:

* `HEAD` is **your** branch. The version above the `=======` is yours.
* `origin/main` is the version coming in. It is the one below.

Decide what the file should say, which is often a bit of both rather than one
side. Delete all three marker lines, save, then:

```
git add backend/app/main.py
git commit
```

No `-m` is needed there; git writes the merge message for you.

## If you get into a mess

```
git merge --abort
```

Puts everything back to before the merge. It is not a failure, it is what the
command is for.

To throw away uncommitted changes to one file:

```
git restore backend/app/main.py
```

That cannot be undone, so be sure.

## Before you ask for a review

* `python -m pytest` passes
* `git status` shows nothing you did not mean to include
* no `.env`, no `*.db`, no key anywhere in the diff
* you have actually looked at your own diff: `git diff origin/main`

That last one catches more than any reviewer will.
