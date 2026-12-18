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

- Issue: #37 (T22) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #29 (T14), #33 (T18)
- Assignee: @ManonChab
- Level: medium
- Out of scope: Tuning scikit-learn models.
