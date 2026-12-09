# Spec Delta

## Purpose
Keras dense network with regularisation and evidence that overfitting is controlled.

## ADDED Requirements

### Requirement: Regularised network
The network SHALL use Dropout, L2 regularisation and early stopping on validation loss.

#### Scenario: Regularised network
- **WHEN** training runs
- **THEN** training stops when validation loss stops improving and the best weights are kept

#### Scenario: Best weights restored
- **WHEN** early stopping triggers
- **THEN** the model restores the weights of the best validation epoch

#### Scenario: Output in range
- **WHEN** the network predicts
- **THEN** every output is a probability between 0 and 1

#### Scenario: Config-driven
- **WHEN** units, dropout rate, L2 strength and learning rate are changed in the config
- **THEN** the next run uses them without code changes

### Requirement: Native model format
The trained network SHALL be saved in the native Keras format, not pickled.

#### Scenario: Native model format
- **WHEN** training finishes
- **THEN** a `.keras` file is written and can be reloaded to give the same predictions

#### Scenario: Reload equality
- **WHEN** the saved file is reloaded
- **THEN** its predictions on 20 validation rows equal the original within a small tolerance

### Requirement: Runs are reproducible
Training SHALL set the random seeds so that two runs with the same configuration give the same validation metrics within a small tolerance.

#### Scenario: Same seed twice
- **WHEN** the same configuration is trained twice
- **THEN** the validation recall differs by no more than the documented tolerance
