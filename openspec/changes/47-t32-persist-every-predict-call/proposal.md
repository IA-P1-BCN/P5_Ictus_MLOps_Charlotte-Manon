# Proposal

## Why

GitHub issue #47 (T32): Audit trail of the prototype's use.

## What Changes

- Store each valid prediction in the database; a database failure must not hide the prediction but must be logged.

## Capabilities

### New Capabilities
- `prediction-storage`: Persistence of every prediction with its inputs in PostgreSQL.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #47 (T32) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #12 (US10)
- Depends on: #42 (T27), #46 (T31)
- Assignee: @Charlottedoulcet
- Level: advanced
- Out of scope: Reading or exporting stored predictions.
