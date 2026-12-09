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

Owner: Charlottedoulcet. Part of the user story linked in issue #47. Closes #47 when merged.
