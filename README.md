# Postgres ROLLUP and CUBE lightning talk

This repo contains slides and demo data for a 10-minute lightning talk that I gave at the May 7th 2026 Edinburgh PostgreSQL meetup.

The talk covers what `ROLLUP` and `CUBE` are, and when to use them.

## Slides

The slides (`presentation.md`) are written using `marp`. I used the VS Code `marp` extension to render the slides:

- `presentation.pdf` is ready to rock
- `presentation.html` relies on the presence of the `images/` directory, but other than that is ALSO ready to rock

# Demo data setup

The instructions below will set up a local PostgreSQL container, generate demo CSV data, create a `partner` schema, and load the CSV into `partner.clean`.

Database files are persisted in a local `pgdata/` directory.

## Prerequisites

- Podman installed and running
- Local `psql` installed on the host
- A Python virtual environment at `.venv` with the packages from `requirements.txt` installed

## One-time setup

Generate the data:

```bash
.venv/bin/python scripts/01_create_data.py
```

Pull the image, start the container, and connect:

```bash
podman pull docker.io/library/postgres:18-alpine
```

```bash
mkdir -p pgdata

podman run --rm --name pg-rollups-db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  -v "$(pwd)/pgdata:/var/lib/postgresql" \
  -v "$(pwd)/sql:/work/sql" \
  -v "$(pwd)/data:/work/data" \
  -d docker.io/library/postgres:18-alpine
```

```bash
psql -h localhost -U postgres -d postgres
```

Create the schema:

```psql
\i sql/01_schema.sql
```

Load the data:

```psql
\i sql/02_load.sql
```

And so on with the other SQL scripts.

## Helpful commands

Check schemas:

```psql
\dn
```

Check tables:

```psql
\dt partner.*
```
