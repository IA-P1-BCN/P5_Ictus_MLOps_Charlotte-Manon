# Proposal

## Why

GitHub issue #35 (T20): The app must load the same artefact MLflow registered.

## What Changes

- Wrap the Keras model, the joblib preprocessor and `config.json` (threshold, column names) in one `mlflow.pyfunc` model with an input signature.

## Capabilities

### New Capabilities
- `model-package`: A self-contained model package (model, preprocessor, configuration) loaded identically by the app.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #35. Closes #35 when merged.
