# Spec Delta

## Purpose
Validation-based hyper-parameter search whose trials are all tracked.

## ADDED Requirements

### Requirement: Validation-based tuning
Hyper-parameter search SHALL optimise a validation metric and SHALL NOT use the test split.

#### Scenario: Validation-based tuning
- **WHEN** the search runs
- **THEN** every trial is logged as a nested run and the best trial is reported

#### Scenario: Search space written
- **WHEN** the search starts
- **THEN** the ranges of units, dropout, L2, learning rate and class weight are documented

#### Scenario: Nested runs
- **WHEN** trials finish
- **THEN** each trial appears as a child run of one parent run with the shared metrics

#### Scenario: Trial count
- **WHEN** the budget is set
- **THEN** the number of trials and the time used are recorded

#### Scenario: Pruning
- **WHEN** a trial is clearly worse early
- **THEN** it may be stopped early and is logged as pruned

### Requirement: Best trial is compared with the untuned model
The best tuned model SHALL be compared with the untuned Keras model on the same validation metrics.

#### Scenario: Improvement or not
- **WHEN** the comparison is written
- **THEN** it says honestly whether tuning helped, including when it did not
