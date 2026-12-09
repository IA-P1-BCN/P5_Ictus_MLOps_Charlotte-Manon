# Spec Delta

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## ADDED Requirements

### Requirement: Enough experiments
The tracking server SHALL contain at least five comparable runs.

#### Scenario: Enough experiments
- **WHEN** the runs are listed
- **THEN** five or more runs have parameters, the shared metrics and a model package

#### Scenario: Run list
- **WHEN** the runs are listed
- **THEN** they include logistic regression, Random Forest, Keras base, Keras with class weight and Keras with Dropout and L2

#### Scenario: Comparable names
- **WHEN** the runs are sorted
- **THEN** names follow one pattern such as `<model>-<variant>`

#### Scenario: Model package attached
- **WHEN** a run is opened
- **THEN** it holds the model, the preprocessor and the configuration

### Requirement: Experiments share one split
All runs SHALL use the same split files and seed.

#### Scenario: Same data
- **WHEN** two runs are compared
- **THEN** their recorded split seed is the same
