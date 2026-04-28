# Copilot Instructions for pg-rollups

## Project Goal

This repository supports a short presentation about PostgreSQL rollups.
The demo data in the database represents weekly banking transactions for 50 customers.

## Current Scope and Guardrails

- Use the official PostgreSQL container image.
- Use Podman commands for image and container operations, NOT Docker.
- Always use the DB schema named `partner`.
- Keep SQL commands in script files under the `sql/` directory.
- ALWAYS ask before attempting to interact with the database.
- ALWAYS use the .venv for executing Python. If there is no .venv, make it using pip and requirements.txt
- You must NEVER edit AGENTS.md

## Workflow

1. Pull and run PostgreSQL with podman.
2. Generate data with Python in `scripts/`
3. Run SQL scripts from the `sql/` directory.

## Documentation Expectations

- `README.md`: runbook for setting up the project, including creating the data, setting up the database, and running the SQL scripts against the database.
- Update `README.md` when setup steps or script names change.
- `README.md` should be concise, straightforward, and prescriptive.

## Lint and format

Run these after every time that you edit or create a Python file. `filename.py` should be replaced with the name of the file in question.

- Lint with fixes: `ruff --check fix filename.py`
- Format: `ruff format filename.py`
