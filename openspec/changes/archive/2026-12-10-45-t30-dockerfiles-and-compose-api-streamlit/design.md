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

- `ictus-back` is 3.4 GB (was 6.2 GB before `UV_NO_CACHE=1`); TensorFlow alone is 1.4 GB. Fine locally.
- **Render (T33)**: measured RAM after imports is 687 MB with TensorFlow (224 MB mlflow/pandas/sklearn, 48 MB FastAPI alone), above the 512 MB of the small Render plans (check the current plans at T33). Splitting dependency groups only slims the MLflow server image, not the API, which needs mlflow + TensorFlow to load the pyfunc. The fix to evaluate is ONNX (`onnxruntime`) serving without TensorFlow, a decision for both teammates (impacts T09 and T20).
- The first build is slow (several minutes); later builds are cached.
