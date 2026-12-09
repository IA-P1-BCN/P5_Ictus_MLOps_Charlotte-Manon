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

Owner: ManonChab. Part of the user story linked in issue #28. Closes #28 when merged.
