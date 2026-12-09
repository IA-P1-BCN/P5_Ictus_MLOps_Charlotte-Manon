# Proposal

## Why

GitHub issue #30 (T15): Shows overfitting is controlled.

## What Changes

- Plot loss and recall curves per epoch and report the train-validation gap for the Keras model; flag any gap above 5 points.

## Capabilities

### New Capabilities
- `neural-network`: Keras dense network with regularisation and evidence that overfitting is controlled.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #30 (T15) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #7 (US5)
- Depends on: #28 (T13)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Tuning the network to reduce the gap (a result of the experiments, not of this task).
