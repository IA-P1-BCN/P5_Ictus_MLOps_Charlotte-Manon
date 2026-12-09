# Proposal

## Why

GitHub issue #44 (T29): Medium-level requirement: unit tests of preprocessing and endpoint.

## What Changes

- Tests for `/health`, `/model-info`, `/predict` valid, invalid, null `bmi`, non-binary gender, written before the code.

## Capabilities

### New Capabilities
- `prediction-api`: HTTP API exposing health, model information and predictions with validated input.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #44. Closes #44 when merged.
