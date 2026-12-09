# Spec Delta

## Purpose
Keras dense network with regularisation and evidence that overfitting is controlled.

## ADDED Requirements

### Requirement: Overfitting evidence
Each Keras run SHALL produce loss curves and report the train-validation gap.

#### Scenario: Overfitting evidence
- **WHEN** a run finishes
- **THEN** the curves are saved and the gap is logged
