# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Comparable metrics
The Random Forest SHALL be evaluated with the same metrics and split as the logistic regression.

#### Scenario: Comparable metrics
- **WHEN** both baselines are evaluated
- **THEN** their metrics can be compared row by row

#### Scenario: Same split
- **WHEN** both baselines are trained
- **THEN** they use the same split files and the same preprocessor

#### Scenario: Reproducible forest
- **WHEN** the forest is trained twice with the same seed
- **THEN** the validation metrics are identical

#### Scenario: Overfitting visible
- **WHEN** train and validation metrics of the forest are compared
- **THEN** the gap is reported, since a forest often fits train perfectly
