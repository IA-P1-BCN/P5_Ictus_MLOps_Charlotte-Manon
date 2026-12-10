# Spec Delta

## ADDED Requirements

### Requirement: Controlled comparison of blank BMI handling
The project SHALL compare median and KNN filling, each with and without the `bmi_missing` flag, with everything else identical.

#### Scenario: Only one thing differs
- **WHEN** the four runs are compared
- **THEN** model, hyperparameters, class weight and folds are the same and the target is not an imputer input

#### Scenario: No leakage
- **WHEN** a fold is evaluated
- **THEN** the imputer and the scaler were fitted on that fold's training rows only

#### Scenario: Validation and test untouched
- **WHEN** the comparison runs
- **THEN** only train rows are used

#### Scenario: Traceable runs
- **WHEN** the runs are read in MLflow
- **THEN** each has the shared metric names, the tags `imputer`, `bmi_flag` and `evaluation=cv_train`, and its model package

#### Scenario: Recorded choice
- **WHEN** the comparison ends
- **THEN** `docs/DECISIONS.md` section 4b states the winner, the numbers and the rule applied
