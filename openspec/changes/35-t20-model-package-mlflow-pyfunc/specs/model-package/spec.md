# Spec Delta

## Purpose
A self-contained model package (model, preprocessor, configuration) loaded identically by the app.

## ADDED Requirements

### Requirement: Self-contained package
The model package SHALL contain the model, the fitted preprocessor and the configuration, and SHALL accept raw patient fields.

#### Scenario: Self-contained package
- **WHEN** a caller loads the package and passes raw patient fields
- **THEN** it returns the probability and the label using the stored threshold

#### Scenario: Round trip
- **WHEN** the package is saved to MLflow and loaded by run id in a fresh process
- **THEN** predictions on the validation set match those of the training process

#### Scenario: Null BMI
- **WHEN** a patient has a null `bmi`
- **THEN** the package returns a prediction

#### Scenario: Non-binary gender
- **WHEN** a patient has gender `Other`
- **THEN** the package returns a prediction scored from the other variables

#### Scenario: Threshold applied
- **WHEN** the stored threshold is 0.3 and the probability is 0.31
- **THEN** the label is positive

### Requirement: Input validation by signature
The package SHALL reject inputs that do not match its signature.

#### Scenario: Input validation by signature
- **WHEN** a required field is missing
- **THEN** a clear error is raised

#### Scenario: Wrong type
- **WHEN** `age` is sent as text
- **THEN** a clear error names the field

#### Scenario: Extra field
- **WHEN** an unexpected field is sent
- **THEN** it is ignored or rejected as the contract says, never silently used

### Requirement: Package carries its version
The package SHALL expose a model version and the run id it came from.

#### Scenario: Traceability
- **WHEN** `/model-info` reads the package
- **THEN** it can show the version and the run id
