# Proposal

## Why

GitHub issue #28 (T13): The first neural network, compared with the baselines.

## What Changes

- Build and train a dense Keras network (64 -> 32) with Dropout, L2 and EarlyStopping on validation loss; save as `.keras`.

## Capabilities

### New Capabilities
- `neural-network`: Keras dense network with regularisation and evidence that overfitting is controlled.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #28 (T13) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #7 (US5)
- Depends on: #23 (T08)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Imbalance handling beyond what the network needs to train, and tuning.
