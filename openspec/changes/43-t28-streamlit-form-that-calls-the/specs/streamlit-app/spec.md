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
- **WHEN** the user types an age above the allowed range
- **THEN** the form blocks submission and explains the limit

### Requirement: API failure handled
The app SHALL show a clear message when the API is unreachable.

#### Scenario: API failure handled
- **WHEN** the API is stopped
- **THEN** no stack trace is shown, only a clear message

#### Scenario: API error 422
- **WHEN** the API rejects the values
- **THEN** the message names the field in plain words

#### Scenario: Slow API
- **WHEN** the API takes long to answer
- **THEN** a loading indicator is shown

### Requirement: Limits notice is always visible
The app SHALL show that it is a classification prototype trained on a public dataset and that real patient data must not be entered.

#### Scenario: Notice shown
- **WHEN** the app is opened
- **THEN** the notice is visible without scrolling
