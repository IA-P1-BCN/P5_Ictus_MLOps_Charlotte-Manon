# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Baseline metrics
The baseline SHALL report recall, precision, F1, AUC-ROC and AUC-PR on the validation split.

#### Scenario: Baseline metrics
- **WHEN** the baseline is evaluated
- **THEN** all five metrics are produced and the test split is not used
