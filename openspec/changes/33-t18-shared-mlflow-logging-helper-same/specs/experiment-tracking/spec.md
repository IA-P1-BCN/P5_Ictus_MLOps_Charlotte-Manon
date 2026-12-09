# Spec Delta

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## ADDED Requirements

### Requirement: Fixed metric names
Every run SHALL log the same metric names.

#### Scenario: Fixed metric names
- **WHEN** any two runs are compared in MLflow
- **THEN** they expose identical metric keys

### Requirement: Test set protected
Routine runs SHALL NOT log test-set metrics.

#### Scenario: Test set protected
- **WHEN** a training run finishes
- **THEN** only train and validation metrics are logged
