# Proposal

## Why

GitHub issue #25 (T10): The simple reference the neural network must beat.

## What Changes

- Train a logistic regression with `class_weight`, choose nothing on test, report recall, precision, F1, AUC-ROC and AUC-PR on validation.

## Capabilities

### New Capabilities
- `baseline-models`: Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #25 (T10) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #6 (US4)
- Depends on: #23 (T08)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Threshold tuning and MLflow logging (separate tasks).
