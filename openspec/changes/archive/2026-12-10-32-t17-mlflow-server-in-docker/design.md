# Design

## Context

Tracking server shared by both teammates, local only (docs/DECISIONS.md §6, §10).

## Decisions

- **Image**: MLflow runs from the same `back/Dockerfile` image as the API (`mlflow server`), not the official MLflow image. Why: the official image lacks the Postgres driver, and one image means one `uv.lock`, so client and server versions cannot drift. Cost: a large image (see T30 design).
- **Backend store**: PostgreSQL, database `mlflow`, created by `docker/postgres/init-mlflow-db.sh` (one instance, two databases). The script runs only when the data volume is empty.
- **Artifacts**: `--serve-artifacts --artifacts-destination=/mlflow-artifacts` on the named volume `mlflow_artifacts`. Clients upload through HTTP, so they never need the container's filesystem.
- **Exposure**: published as `127.0.0.1:5001:5000` (no authentication, so localhost only). Host port 5001 because macOS AirPlay Receiver owns 5000 and answers `403` on `localhost:5000`.
- **Credentials**: `${VAR:?message}` in compose, so a missing variable stops `docker compose up` with a clear message.

## Risks / Trade-offs

- A password containing `@`, `:` or `/` breaks the connection URL: documented in the README.
- Re-running the init script needs a fresh volume (`docker compose down -v`): documented in the README.
