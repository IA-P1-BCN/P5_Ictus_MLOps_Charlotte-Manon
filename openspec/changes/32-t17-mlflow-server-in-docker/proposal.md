# Proposal

## Why

GitHub issue #32 (T17): A shared tracking server both of us can use locally.

## What Changes

- Add `postgres` and `mlflow` services to `docker-compose.yml`: MLflow uses Postgres as backend store and a volume for artifacts.

## Capabilities

### New Capabilities
- `experiment-tracking`: MLflow tracking with identical metric names across runs and a persistent local server.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #32. Closes #32 when merged.
