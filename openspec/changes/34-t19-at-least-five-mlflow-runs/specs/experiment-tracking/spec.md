# Spec Delta

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## ADDED Requirements

### Requirement: Enough experiments
The tracking server SHALL contain at least five comparable runs.

#### Scenario: Enough experiments
- **WHEN** the runs are listed
- **THEN** five or more runs have parameters, the shared metrics and a model package
