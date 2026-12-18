# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Comparison table
The project SHALL provide one table comparing the baselines and the Keras network on the same validation metrics.

#### Scenario: Comparison table
- **WHEN** the table is generated
- **THEN** every model has all metrics and no test metric appears

#### Scenario: Rows
- **WHEN** the table is generated
- **THEN** it has one row for logistic regression, one for Random Forest and one for each Keras variant

#### Scenario: Best per column
- **WHEN** the table is read
- **THEN** the best value of each metric is highlighted

#### Scenario: Reproducible
- **WHEN** the notebook or script is re-run
- **THEN** the table is regenerated from MLflow, not typed by hand
