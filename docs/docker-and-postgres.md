# Postgres in Docker

For Options C and D. Options A and B do not need any of this.

## Why bother

SQLite is a file. It is excellent, and for one person on one laptop it is
often the right answer. But it is not what the application you join at work
will be talking to, and some things behave differently: concurrent writers,
types, and what happens when two people change the same row.

The point of this part is not that Postgres is better. It is that moving
between them should cost you one line, and you should see for yourself
whether it does.

## What Docker is doing here

Running the database, and nothing else. You still run the Python yourself.

That split is deliberate. If the application were also in a container, every
code change would need a rebuild, and you would meet the single most common
Docker confusion straight away: a container saying `localhost` means itself,
not your machine. Keeping the app outside avoids both.

## Start it

Install Docker Desktop if you have not. The instructions for Windows, Mac
and Linux are all on one page: https://docs.docker.com/get-docker/desktop/

Docker Desktop is free for personal use and for small companies. The paid
licence only applies to businesses above 250 employees or 10 million dollars
of revenue, so nothing on this course will ask you for a card.

Then, from the top of the repository:

```
docker compose up -d
```

The first run downloads the Postgres image, roughly 150 MB. After that it
starts in a second or two.

Check it is actually ready, not merely started:

```
docker compose ps
```

Look for `healthy` in the status column. `running` is not the same thing:
Postgres accepts the port before it is ready to answer, and connecting in
that gap gives a confusing error. The healthcheck in `docker-compose.yml` is
what makes compose report the difference.

## Point the app at it

```
export DATABASE_URL="postgresql+psycopg://triage:triage@localhost:5433/triage"
```

PowerShell:

```
$env:DATABASE_URL="postgresql+psycopg://triage:triage@localhost:5433/triage"
```

**Note the 5433.** Inside the container Postgres listens on its usual 5432.
The `ports: - "5433:5432"` line maps that to 5433 on your machine. If you
already have Postgres installed it owns 5432, and without this mapping the
two would fight over it. Reading that line and understanding which number is
which is worth more than anything else on this page.

Now start the app as usual. `GET /api/health` reports which database it
reached, so you can confirm rather than assume:

```
curl http://localhost:8000/api/health
```

It should say `"database": "postgresql+psycopg"`. If it still says sqlite,
the variable was set in a different terminal from the one running uvicorn,
or it was set after the server had already started.

## Looking inside the database

```
docker compose exec db psql -U triage -d triage
```

Useful once you are there:

```
\dt                                  list the tables
select count(*) from tickets;        how many
select category, count(*) from tickets group by category;
\q                                   leave
```

That last query is worth running before you write `/api/stats`. If an
assistant hands you a route that counts in Python, this is the thing it could
have asked the database to do instead.

## Stopping and starting over

```
docker compose down       stop, keep the data
docker compose down -v    stop and delete the data
docker compose logs db    what the database is saying
```

`down -v` is how you get back to a clean slate. The app recreates the tables
and the fifteen starter tickets on its next start.

## When it will not start

| What you see | What it usually is |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop is not running. Start the application, wait for the whale to settle, try again. |
| `port is already allocated` | Something already has 5433. Find it, or change the left hand number in `docker-compose.yml`, and change your `DATABASE_URL` to match. |
| `password authentication failed` | The volume was made with different credentials. `docker compose down -v` and up again. |
| `connection refused` from Python but compose says running | It is not healthy yet. Wait, and check `docker compose ps`. |
| Everything is slow on Windows | Docker Desktop with the WSL 2 backend is much faster than Hyper-V. Check Settings > General. |
