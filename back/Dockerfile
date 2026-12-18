# One image for the API and the MLflow server: same lockfile, so client and server versions match.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /usr/local/bin/uv

# UV_NO_CACHE: otherwise uv's download cache stays in the layer (it doubled the image size).
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_NO_CACHE=1 PATH="/app/.venv/bin:$PATH"
WORKDIR /app

# Dependencies first (cached until pyproject.toml / uv.lock change), then the code.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY api ./api
COPY alembic.ini ./
COPY alembic ./alembic
RUN uv sync --frozen --no-dev

# Non-root user; /mlflow-artifacts is the mount point of the MLflow artifacts volume.
RUN useradd --create-home app && mkdir /mlflow-artifacts && chown app /mlflow-artifacts
USER app

EXPOSE 8000
# The API creates / updates its table before serving (the mlflow service overrides this command).
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn api.main:app --host 0.0.0.0 --port 8000"]
