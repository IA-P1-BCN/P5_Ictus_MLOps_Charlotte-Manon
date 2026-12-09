# Spec Delta

## Purpose
Scikit-learn baselines and their comparison metrics, the bar the neural network must beat.

## ADDED Requirements

### Requirement: Baseline metrics
The baseline SHALL report recall, precision, F1, AUC-ROC and AUC-PR on the validation split.

#### Scenario: Baseline metrics
- **WHEN** the baseline is evaluated
- **THEN** all five metrics are produced and the test split is not used

#### Scenario: Always-no check
- **WHEN** the baseline is compared with a model that always answers no
- **THEN** the report shows its recall is clearly above 0 while accuracy is not used as the headline

#### Scenario: Class weight effect
- **WHEN** the baseline is trained with and without `class_weight`
- **THEN** the recall of the positive class is higher with it and the precision cost is shown

#### Scenario: Confusion matrix
- **WHEN** the baseline is evaluated
- **THEN** a confusion matrix of the validation split is saved as a figure

#### Scenario: No test use
- **WHEN** the baseline script runs
- **THEN** no function reads the test split
