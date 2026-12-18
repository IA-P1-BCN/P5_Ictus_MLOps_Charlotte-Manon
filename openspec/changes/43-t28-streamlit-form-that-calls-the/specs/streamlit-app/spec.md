# Spec Delta

## Purpose
Streamlit front-end that collects patient data and shows the API prediction.

## ADDED Requirements

### Requirement: Form to prediction
The app SHALL let the user enter patient data and show the prediction returned by the API.

#### Scenario: Form to prediction
- **WHEN** the user submits the form
- **THEN** the probability and the label are shown

#### Scenario: Unknown BMI
- **WHEN** the user ticks 'BMI unknown'
- **THEN** the request sends a null `bmi` and a prediction is shown

#### Scenario: Non-binary gender
- **WHEN** the user selects the non-binary option
- **THEN** the request carries it and a prediction is shown

#### Scenario: Positive label
- **WHEN** the label is positive
- **THEN** the app shows the probability, the threshold and the words 'classified as higher risk', never 'will have a stroke'

#### Scenario: Input limits
- **WHEN** the user submits a value outside the API limits (age 0 to 120, glucose above 0 up to 500, BMI above 0 up to 100)
- **THEN** no request is sent and the message names the field and its limit

#### Scenario: Missing value
- **WHEN** the user submits with a field left empty, including an empty BMI without 'BMI unknown' ticked
- **THEN** no request is sent and the message names the field; no field has a silent default

### Requirement: API failure handled
The app SHALL show a clear message when the API is unreachable.

#### Scenario: API failure handled
- **WHEN** the API is stopped
- **THEN** no stack trace is shown, only a clear message

#### Scenario: API error 422
- **WHEN** the API rejects the values
- **THEN** the message names the field in plain words

#### Scenario: No model loaded
- **WHEN** the API answers 503
- **THEN** the message says no model is available and no prediction is shown

#### Scenario: Slow API
- **WHEN** the API takes long to answer
- **THEN** a loading indicator is shown

### Requirement: Limits notice is always visible
The app SHALL show that it is a classification prototype trained on a public dataset and that real patient data must not be entered.

#### Scenario: Notice shown
- **WHEN** the app is opened
- **THEN** the notice is visible without scrolling
