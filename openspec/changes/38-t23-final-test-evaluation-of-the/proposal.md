# Proposal

## Why

GitHub issue #38 (T23): The briefing requires the test to be looked at once.

## What Changes

- Evaluate the selected model on test one single time: recall, precision, F1, AUC-ROC, confusion matrix, train-test gap.

## Capabilities

### New Capabilities
- `performance-report`: A test-set performance report evaluated once, with honest limits.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #38 (T23) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #9 (US7)
- Depends on: #36 (T21)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Any change of model or threshold after seeing the test result.
