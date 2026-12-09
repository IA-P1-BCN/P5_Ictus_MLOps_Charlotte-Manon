# Proposal

## Why

GitHub issue #34 (T19): Experiments are required for the model choice.

## What Changes

- Log at least five runs: logistic regression, Random Forest, Keras base, Keras + class_weight, Keras + Dropout/L2.

## Capabilities

### New Capabilities
- `experiment-tracking`: MLflow tracking with identical metric names across runs and a persistent local server.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #34 (T19) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #25 (T10), #26 (T11), #28 (T13), #33 (T18), #35 (T20)
- Assignee: @ManonChab (logistic regression, Random Forest) and @Charlottedoulcet (the three Keras variants); each logs through the T18 helper without waiting for the other
- Level: essential
- Out of scope: Hyper-parameter search (see the Optuna task).
