# Proposal

## Why

GitHub issue #26 (T11): Shows whether a non-linear model changes the picture.

## What Changes

- Train a Random Forest with `class_weight` as a comparison point and report the same metrics.

## Capabilities

### New Capabilities
- `baseline-models`: Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #26 (T11) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #6 (US4)
- Depends on: #23 (T08)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Hyper-parameter tuning of the forest.
