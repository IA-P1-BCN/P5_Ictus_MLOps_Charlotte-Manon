# Proposal

## Why

GitHub issue #46 (T31): Persistence of what the app was asked.

## What Changes

- SQLAlchemy 2 model and the first Alembic migration for `predictions` (inputs, probability, threshold, label, model version, timestamp); one Postgres instance, two databases (MLflow and app).

## Capabilities

### New Capabilities
- `prediction-storage`: Persistence of every prediction with its inputs in PostgreSQL.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #46. Closes #46 when merged.
