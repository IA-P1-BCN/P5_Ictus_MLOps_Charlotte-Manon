# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Cross-validated baseline
The baseline SHALL be cross-validated with 5 stratified folds on the train split only.

#### Scenario: Cross-validated baseline
- **WHEN** cross-validation runs
- **THEN** mean and standard deviation of recall and AUC-PR are reported and validation/test are untouched
