# Spec Delta

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## ADDED Requirements

### Requirement: Fixed metric names
Every run SHALL log the same metric names.

#### Scenario: Fixed metric names
- **WHEN** any two runs are compared in MLflow
- **THEN** they expose identical metric keys

#### Scenario: Metric set
- **WHEN** a run is logged
- **THEN** the run has recall, precision, F1, AUC-ROC, AUC-PR and the train-validation gap

#### Scenario: Unknown model
- **WHEN** the helper is used with a scikit-learn model and with a Keras model
- **THEN** both appear with the same keys

#### Scenario: Metrics at the validation threshold
- **WHEN** a run logs recall, precision and F1
- **THEN** they are computed at the run's stored validation threshold, and that threshold is logged as a parameter

#### Scenario: Package built by T20
- **WHEN** a run logs its model package
- **THEN** the helper logs the package it is given (built by the T20 function) and never builds its own

### Requirement: Test set protected
Routine runs SHALL NOT log test-set metrics.

#### Scenario: Test set protected
- **WHEN** a training run finishes
- **THEN** only train and validation metrics are logged

#### Scenario: Explicit final step
- **WHEN** the final model is evaluated on test
- **THEN** this is done by a separate, clearly named function that is called once

### Requirement: Parameters and context are logged
Every run SHALL log its parameters, the split seed, the data version and the git commit.

#### Scenario: Reproduce a run
- **WHEN** a run is opened in MLflow
- **THEN** its parameters, seed and commit are enough to rerun it
