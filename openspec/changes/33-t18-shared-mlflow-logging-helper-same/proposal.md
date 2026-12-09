# Proposal

## Why

GitHub issue #33 (T18): The briefing says metrics must always be the same.

## What Changes

- A helper that logs the fixed metric set (recall, precision, F1, AUC-ROC, AUC-PR, train-validation gap), parameters and the model package for any model.

## Capabilities

### New Capabilities
- `experiment-tracking`: MLflow tracking with identical metric names across runs and a persistent local server.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #33. Closes #33 when merged.
