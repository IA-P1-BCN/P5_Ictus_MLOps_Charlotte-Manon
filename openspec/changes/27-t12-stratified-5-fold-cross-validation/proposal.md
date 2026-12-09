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

Owner: ManonChab. Part of the user story linked in issue #27. Closes #27 when merged.
