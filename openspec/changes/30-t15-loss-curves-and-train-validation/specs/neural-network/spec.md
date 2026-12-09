# Spec Delta

## Purpose
Keras dense network with regularisation and evidence that overfitting is controlled.

## ADDED Requirements

### Requirement: Overfitting evidence
Each Keras run SHALL produce loss curves and report the train-validation gap.

#### Scenario: Overfitting evidence
- **WHEN** a run finishes
- **THEN** the curves are saved and the gap is logged

#### Scenario: Curves saved
- **WHEN** a run finishes
- **THEN** a figure with train and validation loss per epoch is saved in `reports/figures/`

#### Scenario: Gap above 5 points
- **WHEN** the train-validation gap of recall exceeds 5 points
- **THEN** the report flags it and explains the likely cause instead of tuning on test

#### Scenario: Early stopping visible
- **WHEN** early stopping ended training
- **THEN** the best epoch is marked on the curve
