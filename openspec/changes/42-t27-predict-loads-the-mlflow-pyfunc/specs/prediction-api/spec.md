# Spec Delta

## Purpose
HTTP API exposing health, model information and predictions with validated input.

## ADDED Requirements

### Requirement: Prediction response
`/predict` SHALL return the stroke probability, the label and the threshold used.

#### Scenario: Prediction response
- **WHEN** a client posts a valid patient
- **THEN** the response has probability between 0 and 1, a label and the threshold

#### Scenario: Same as the package
- **WHEN** the same patient is scored by the package directly and through the API
- **THEN** both give the same probability

#### Scenario: Flags not accepted from client
- **WHEN** a client sends `bmi_missing`
- **THEN** it is ignored or rejected and the server computes its own value

#### Scenario: Non-binary gender
- **WHEN** a client sends gender `non-binary`
- **THEN** a prediction is returned using the other variables

### Requirement: Missing BMI accepted
`/predict` SHALL accept a null `bmi` and still return a prediction.

#### Scenario: Missing BMI accepted
- **WHEN** a client posts a patient with null `bmi`
- **THEN** a prediction is returned

### Requirement: Invalid input rejected
`/predict` SHALL reject invalid input with a clear validation error.

#### Scenario: Invalid input rejected
- **WHEN** a client posts a negative age
- **THEN** the response is HTTP 422 naming the field

#### Scenario: Out-of-range value
- **WHEN** `age` is 250 or `avg_glucose_level` is negative
- **THEN** the response is 422 naming the field and the allowed range

#### Scenario: Unknown category
- **WHEN** `work_type` is not an allowed value
- **THEN** the response is 422 listing the allowed values

### Requirement: Model failure is reported clearly
If the model cannot score a request, the API SHALL return a server error with a clear message and SHALL NOT return a fake prediction.

#### Scenario: Package error
- **WHEN** the package raises an error
- **THEN** the response is HTTP 500 with a generic message and the error is logged

### Requirement: Same artefact as MLflow
The API SHALL load the package registered in the MLflow registry, at the URI in `MLFLOW_MODEL_URI` (e.g. `models:/ictus/1`), and SHALL NOT use a retrained copy.

#### Scenario: Version match
- **WHEN** `/model-info` is called
- **THEN** its version and run id match the run chosen in the README
