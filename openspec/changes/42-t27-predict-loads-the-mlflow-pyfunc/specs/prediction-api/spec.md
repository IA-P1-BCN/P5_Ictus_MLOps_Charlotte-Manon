# Spec Delta

## Purpose
HTTP API exposing health, model information and predictions with validated input.

## ADDED Requirements

### Requirement: Prediction response
`/predict` SHALL return the stroke probability, the label and the threshold used.

#### Scenario: Prediction response
- **WHEN** a client posts a valid patient
- **THEN** the response has probability between 0 and 1, a label and the threshold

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
