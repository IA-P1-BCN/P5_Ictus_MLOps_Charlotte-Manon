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

- Issue: #44 (T29) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #10 (US8)
- Depends on: #41 (T26)
- Assignee: @ManonChab
- Level: medium
- Out of scope: Tests of the Streamlit app.
