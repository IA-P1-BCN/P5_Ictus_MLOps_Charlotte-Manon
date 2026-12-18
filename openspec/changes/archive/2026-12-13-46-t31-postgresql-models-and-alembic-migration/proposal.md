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

- Issue: #46 (T31) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #12 (US10)
- Depends on: #45 (T30)
- Assignee: @Charlottedoulcet
- Level: advanced
- Out of scope: Writing predictions from the API (see the persist task).
