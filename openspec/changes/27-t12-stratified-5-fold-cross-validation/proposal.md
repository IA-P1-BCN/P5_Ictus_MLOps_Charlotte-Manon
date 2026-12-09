# Proposal

## Why

GitHub issue #27 (T12): Shows how stable the baseline is with so few positives.

## What Changes

- Run `StratifiedKFold` (5 folds) on the train split for the baselines and report mean and standard deviation of recall and AUC-PR.

## Capabilities

### New Capabilities
- `baseline-models`: Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #27 (T12) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #6 (US4)
- Depends on: #25 (T10)
- Assignee: @ManonChab
- Level: medium
- Out of scope: Cross-validation of the Keras network.
