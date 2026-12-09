# Proposal

## Why

GitHub issue #37 (T22): The main graded competence is optimising AI parameters.

## What Changes

- Tune Keras hyper-parameters (units, dropout, L2, learning rate, class weight) with Optuna; each trial is a nested MLflow run; objective computed on validation.

## Capabilities

### New Capabilities
- `hyperparameter-tuning`: Validation-based hyper-parameter search whose trials are all tracked.

### Modified Capabilities
<!-- none -->

## Impact

Owner: ManonChab. Part of the user story linked in issue #37. Closes #37 when merged.
