# Spec Delta

## Purpose
One preprocessing pipeline fitted on train only and reused by training and serving to avoid leakage and skew.

## ADDED Requirements

### Requirement: Missing BMI is filled in a selectable way
The preprocessor SHALL fill a missing `bmi` with either a train-only median or a train-only KNN estimate (5 neighbours), and SHALL add a `bmi_missing` indicator only when the flag is selected. The default is median with the flag until issue #73 decides.

#### Scenario: Median with the flag
- **WHEN** a patient has a null `bmi` and the default is used
- **THEN** the output has a numeric `bmi` and `bmi_missing` equal to 1

#### Scenario: Flag off
- **WHEN** the flag is not selected
- **THEN** the output has no `bmi_missing` column

#### Scenario: KNN estimate
- **WHEN** KNN is selected and a patient has a null `bmi`
- **THEN** `bmi` is estimated from the nearest train rows on `age`, `avg_glucose_level` (both scaled), `hypertension`, `heart_disease` and `high_glucose`, without the categorical variables, the target or the `bmi_missing` flag

#### Scenario: Median from train only
- **WHEN** the preprocessor is fitted
- **THEN** the stored BMI median equals the median of the train rows and not of the whole dataset

#### Scenario: Non-missing BMI untouched
- **WHEN** a patient has `bmi` 31.2
- **THEN** the output keeps 31.2 (before scaling) and `bmi_missing`, if present, is 0

### Requirement: Glucose flag
The preprocessor SHALL add `high_glucose` equal to 1 when `avg_glucose_level` is at least 126 mg/dL.

#### Scenario: Glucose flag
- **WHEN** a patient has `avg_glucose_level` 126
- **THEN** `high_glucose` is 1; for 125.9 it is 0

#### Scenario: Boundary
- **WHEN** `avg_glucose_level` is exactly 126.0 and then 125.99
- **THEN** the flag is 1 and 0 respectively

#### Scenario: Original value kept
- **WHEN** a patient has `avg_glucose_level` 200
- **THEN** the scaled glucose is still present next to the flag

### Requirement: Unseen categories are neutral
An unseen category SHALL encode as all zeros for that variable and SHALL NOT fail or map to another category.

#### Scenario: Unseen categories are neutral
- **WHEN** a patient has a gender not seen in training
- **THEN** the gender columns are all zero and no error is raised

#### Scenario: Non-binary option
- **WHEN** a patient has gender `Other`
- **THEN** no gender column is 1 and the patient is not encoded as Female

#### Scenario: No dropped baseline column
- **WHEN** gender is encoded
- **THEN** there is one column for each of Female and Male, so unseen is distinguishable from Female

### Requirement: Fit on train only
All fitted statistics SHALL come from the train split only.

#### Scenario: Fit on train only
- **WHEN** the preprocessor is fitted
- **THEN** validation and test rows were never passed to `fit`

### Requirement: Never worked belongs to no work type
The preprocessor SHALL encode `Never_worked` as all zeros in the `work_type` columns, at any age.

#### Scenario: Never worked
- **WHEN** a patient has work type `Never_worked`
- **THEN** no `work_type` column is 1, so the patient is not encoded as `children`

#### Scenario: Other types
- **WHEN** a patient is `Private`
- **THEN** the encoding is unchanged

### Requirement: Unknown smoking status is its own level
The preprocessor SHALL keep `Unknown` smoking status as a separate category and SHALL NOT treat it as never smoked.

#### Scenario: Unknown smoker
- **WHEN** a patient has smoking status `Unknown`
- **THEN** the `Unknown` column is 1 and `never smoked` is 0

### Requirement: Same output columns every time
The preprocessor SHALL produce the same columns in the same order for any valid input, and SHALL be reloadable from disk.

#### Scenario: Save and reload
- **WHEN** the fitted preprocessor is saved and reloaded
- **THEN** it gives identical output for the same input

#### Scenario: Column order
- **WHEN** a single-row DataFrame with columns in another order is given
- **THEN** the output columns are in the training order for the selected options

### Requirement: Invalid input is rejected
The preprocessor SHALL raise a clear error when a required column is absent.

#### Scenario: Missing column
- **WHEN** the column `age` is absent
- **THEN** an error names `age`
