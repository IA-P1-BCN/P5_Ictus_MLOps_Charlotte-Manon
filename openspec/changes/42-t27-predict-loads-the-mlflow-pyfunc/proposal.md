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

- Issue: #42 (T27) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #10 (US8)
- Depends on: #35 (T20), #41 (T26)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Database persistence (see the storage tasks).
