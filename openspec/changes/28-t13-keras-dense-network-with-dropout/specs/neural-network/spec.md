# Spec Delta

## Purpose
Keras dense network with regularisation and evidence that overfitting is controlled.

## ADDED Requirements

### Requirement: Regularised network
The network SHALL use Dropout, L2 regularisation and early stopping on validation loss.

#### Scenario: Regularised network
- **WHEN** training runs
- **THEN** training stops when validation loss stops improving and the best weights are kept

### Requirement: Native model format
The trained network SHALL be saved in the native Keras format, not pickled.

#### Scenario: Native model format
- **WHEN** training finishes
- **THEN** a `.keras` file is written and can be reloaded to give the same predictions
