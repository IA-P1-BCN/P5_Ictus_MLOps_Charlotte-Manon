# Proposal

## Why

GitHub issue #35 (T20): The app must load the same artefact MLflow registered.

## What Changes

- Build the package first around the LR baseline (#25), then swap in Keras. Wrap the model, the joblib preprocessor and `config.json` (threshold, column names) in one `mlflow.pyfunc` model with an input signature.

## Capabilities

### New Capabilities
- `model-package`: A self-contained model package (model, preprocessor, configuration) loaded identically by the app.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #35 (T20) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #23 (T08), #25 (T10), #32 (T17); Keras swapped in once #28 (T13) exists
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Serving over HTTP (see the API tasks).
