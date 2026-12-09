# Spec Delta

## Purpose
Streamlit front-end that collects patient data and shows the API prediction.

## ADDED Requirements

### Requirement: Form to prediction
The app SHALL let the user enter patient data and show the prediction returned by the API.

#### Scenario: Form to prediction
- **WHEN** the user submits the form
- **THEN** the probability and the label are shown

### Requirement: API failure handled
The app SHALL show a clear message when the API is unreachable.

#### Scenario: API failure handled
- **WHEN** the API is stopped
- **THEN** no stack trace is shown, only a clear message
