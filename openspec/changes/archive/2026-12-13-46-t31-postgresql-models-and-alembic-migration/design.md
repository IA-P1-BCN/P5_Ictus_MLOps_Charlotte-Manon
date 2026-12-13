# Design

## Context

See proposal.md. One Postgres instance holds two databases (MLflow and app, `docs/DECISIONS.md` §10; the
second one is created by `docker/postgres/init-mlflow-db.sh`, T30). This change adds the app table.
Code: `back/api/db/`, `back/alembic/`; diagram: `docs/diagrams/db.md`.

## Goals / Non-Goals

**Goals:**
- Table `predictions`: the 10 patient fields, probability, label, threshold, model version, timestamp.
- A reversible Alembic migration that applies on an empty database.
- `DATABASE_URL` required, with a clear message when it is missing.

**Non-Goals:**
- Writing rows from `/predict` (T32) and running the migration at API start (T32/T33).
- Storing the real outcome of a patient (the table stores what the model said, not what happened).

## Decisions

- **Layout:** `back/api/db/` (model, settings) and `back/alembic/` + `back/alembic.ini`, as in `CLAUDE.md`.
- **One column per patient field**, not a JSON blob: queryable, and the database refuses a missing field. Only
  `bmi` is nullable (unknown BMI is a normal case). Names are the dataset columns (`RAW_FIELDS`).
- **`created_at` filled by the database** (`server_default now()`, timestamptz).
- **Named `CHECK` constraints** (`label IN (0,1)`, `probability` and `threshold` between 0 and 1): last net behind
  Pydantic; names let the migration drop them and the error say which rule broke.
- **Hand-written migration** (not autogenerate output), plus a test that compares the migrated database with the
  model (`compare_metadata`). It already caught `Float` vs `Double`.
- **`DATABASE_URL` is built by compose** from `POSTGRES_USER/PASSWORD/DB` and is not written in `.env`; one function
  `database_url()` reads it, shared by Alembic now and the API in T32.
- **Tests on SQLite in memory** (no Docker, enforces `NOT NULL` and `CHECK`), plus one manual run on the real
  Postgres 17 in Docker (upgrade, constraints, downgrade, upgrade).
- **Migration run by hand** (`docker compose exec api alembic upgrade head`), not at API start.

## Risks / Trade-offs

- SQLite is not PostgreSQL: a type difference could hide. Mitigation: the manual Postgres run, and the drift test.
- The `alembic/` folder has the library's name. Mitigation: `known-third-party = ["alembic"]` for ruff, and the
  installed package wins over a plain folder; `prepend_sys_path = .` is needed in the container (found on Docker).
- `downgrade` deletes the stored rows. Mitigation: documented as a development tool only.
- Nobody can type the migration command on Render. Mitigation: decide the automatic run in T32/T33.
