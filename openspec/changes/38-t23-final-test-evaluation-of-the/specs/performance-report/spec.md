# Spec Delta

## Purpose
A test-set performance report evaluated once, with honest limits.

## ADDED Requirements

### Requirement: Single test evaluation
The test split SHALL be evaluated once, after model and threshold are frozen.

#### Scenario: Single test evaluation
- **WHEN** the final report is produced
- **THEN** test metrics and the train-test gap are reported and no choice depended on them

#### Scenario: Metrics set
- **WHEN** the test evaluation runs
- **THEN** recall, precision, F1, AUC-ROC and the confusion matrix are saved

#### Scenario: Train-test gap
- **WHEN** the gap exceeds 5 points
- **THEN** the report flags it as a warning and explains it, without changing the model

#### Scenario: Frozen inputs
- **WHEN** the evaluation starts
- **THEN** the model run id and the threshold are read from the written selection and not changed

#### Scenario: Small test warning
- **WHEN** the test has about 50 positives
- **THEN** the report says the recall has a wide uncertainty and gives an interval
