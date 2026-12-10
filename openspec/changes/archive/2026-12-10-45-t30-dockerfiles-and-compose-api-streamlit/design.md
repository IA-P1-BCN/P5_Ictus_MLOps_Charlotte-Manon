# Design

## Context

Whole stack in one command (docs/DECISIONS.md §10). T17 and T30 were done in one branch.

## Decisions

- **uv in images**: `uv` copied from `ghcr.io/astral-sh/uv:0.13.10`, `uv sync --frozen --no-dev` (fails if `uv.lock` is out of date, never resolves new versions). Dependencies are installed before the code is copied, so code edits reuse the cached layer.
- **One image `ictus-back`** for `api` and `mlflow` (see T17 design). `streamlit` has its own `front/streamlit/pyproject.toml` + `uv.lock`: it is an HTTP client and must not pull TensorFlow.
- **Non-root user** in both images.
- **Healthchecks** use `python -c urllib` (no curl in slim images). `depends_on: condition: service_healthy`: postgres, then mlflow, then api, then streamlit.
- **Streamlit** is a placeholder page calling `/health` until T28 (Manon) replaces `app.py` with the form.
- **Alembic** is not wired here: no table exists yet. T31 changes the api command to run `alembic upgrade head` first.
- **Postgres is not published** on the host (no need yet); other ports are bound to `127.0.0.1`.
- **Check**: `back/tests/test_compose.py` checks the compose promises statically; the stack itself was run by hand (all four healthy, MLflow run and artifact survive a restart).

## Risks / Trade-offs

- `ictus-back` is about 6 GB (TensorFlow and full MLflow in one dependency list). Fine locally; for Render (T33) split dependency groups and try `tensorflow-cpu` (DECISIONS §10).
- The first build is slow (several minutes); later builds are cached.
