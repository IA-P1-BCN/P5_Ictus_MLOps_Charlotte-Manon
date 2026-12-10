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

- Issue: #32 (T17) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #18 (T03)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Model registry stages and remote hosting of MLflow.
