# Spec Delta

## Purpose
One preprocessing pipeline fitted on train only and reused by training and serving to avoid leakage and skew.

## ADDED Requirements

### Requirement: Missing BMI handled with a flag
The preprocessor SHALL replace a missing `bmi` with a train-only median and SHALL add a `bmi_missing` indicator.

#### Scenario: Missing BMI handled with a flag
- **WHEN** a patient has a null `bmi`
- **THEN** the output has a numeric `bmi` and `bmi_missing` equal to 1

### Requirement: Glucose flag
The preprocessor SHALL add `high_glucose` equal to 1 when `avg_glucose_level` is at least 126 mg/dL.

#### Scenario: Glucose flag
- **WHEN** a patient has `avg_glucose_level` 126
- **THEN** `high_glucose` is 1; for 125.9 it is 0

### Requirement: Unseen categories are neutral
An unseen category SHALL encode as all zeros for that variable and SHALL NOT fail or map to another category.

#### Scenario: Unseen categories are neutral
- **WHEN** a patient has a gender not seen in training
- **THEN** the gender columns are all zero and no error is raised

### Requirement: Fit on train only
All fitted statistics SHALL come from the train split only.

#### Scenario: Fit on train only
- **WHEN** the preprocessor is fitted
- **THEN** validation and test rows were never passed to `fit`
