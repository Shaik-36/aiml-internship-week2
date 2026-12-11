# Working on this repository

## The loop

1. `git switch -c a-short-name`
2. Change one thing.
3. `cd backend && python -m pytest`
4. `git status`, then add the files you meant.
5. Commit with a message that says what and why.
6. Push, open a pull request, fill in the template honestly.

[docs/git-workflow.md](docs/git-workflow.md) has the commands in full,
including what to do when a merge conflict appears.

## House style

Nothing is enforced by a linter, so these are habits rather than rules.

* Four spaces, no tabs.
* A comment should say why, not what. The code already says what.
* Route handlers stay short. Anything with real logic in it belongs in
  `triage.py` or `db.py` where a test can reach it without HTTP.
* A new route gets a test in the same pull request.
* Never catch an exception just to hide it. If something cannot work, say so
  with a status code and a message a person could act on.

## Tests

```
cd backend
python -m pytest              all of them
python -m pytest -q           quietly
python -m pytest -k stats     just the ones matching
python -m pytest -x           stop at the first failure
```

Every test gets its own empty database, built in `tests/conftest.py`. If you
add a test that needs data, create it in the test rather than relying on
something another test left behind.

There is a test called `test_stats_is_not_built_yet` that asserts `/api/stats`
returns 404. When you add the route, that test should start failing. Change
it to check the numbers instead of deleting it.

## Before you ask for a review

* the tests pass
* `git diff origin/main` contains only what you intended
* no `.env`, no `*.db`, no key
* the pull request says how you checked your work, not just what you changed

CI runs the tests on every pull request and also fails if anything shaped
like an API key appears anywhere in the repository.
