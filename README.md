# pg-rollups demo setup

This repository sets up a local PostgreSQL container, generates demo CSV data, creates the `partner` schema, and loads the CSV into `partner.clean`.

Database files are persisted in `pgdata`.

## Prerequisites

- Podman installed and running
- Local `psql` installed on the host
- A Python virtual environment at `.venv` with the packages from `requirements.txt` installed

## Setup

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
