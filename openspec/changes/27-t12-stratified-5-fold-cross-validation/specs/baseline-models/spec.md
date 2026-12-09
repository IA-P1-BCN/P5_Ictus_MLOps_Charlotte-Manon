# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Cross-validated baseline
The baseline SHALL be cross-validated with 5 stratified folds on the train split only.

#### Scenario: Cross-validated baseline
- **WHEN** cross-validation runs
- **THEN** mean and standard deviation of recall and AUC-PR are reported and validation/test are untouched

#### Scenario: Folds keep the rate
- **WHEN** the folds are generated
- **THEN** each fold keeps about 4.9 % positives

#### Scenario: Pipeline refit per fold
- **WHEN** a fold is evaluated
- **THEN** the preprocessor is fitted on that fold's training part only

#### Scenario: Unstable result flagged
- **WHEN** the standard deviation of recall is large
- **THEN** the report says the validation recall is noisy because of the few positives
