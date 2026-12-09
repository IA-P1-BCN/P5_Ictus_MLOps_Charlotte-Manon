# Proposal

## Why

GitHub issue #42 (T27): The app must use the exact artefact MLflow registered.

## What Changes

- Implement `/predict`: validate the raw patient fields (null `bmi` allowed, non-binary gender option), call the registered package, return probability, label and threshold.

## Capabilities

### New Capabilities
- `prediction-api`: HTTP API exposing health, model information and predictions with validated input.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #42. Closes #42 when merged.
