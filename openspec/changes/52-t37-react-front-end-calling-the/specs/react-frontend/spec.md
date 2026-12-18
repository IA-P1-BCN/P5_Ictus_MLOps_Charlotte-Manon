# Spec Delta

## Purpose
Optional React front-end that reuses the existing API contract.

## ADDED Requirements

### Requirement: Same behaviour as Streamlit
The React app SHALL offer the same prediction flow as the Streamlit app using the existing API.

#### Scenario: Same behaviour as Streamlit
- **WHEN** the user submits the form
- **THEN** the prediction is shown

#### Scenario: Same fields
- **WHEN** the form is compared with the Streamlit one
- **THEN** it has the same fields, options and limits notice

#### Scenario: API error
- **WHEN** the API returns an error
- **THEN** the message is shown in plain words

#### Scenario: Cross-origin
- **WHEN** the app runs on its own origin
- **THEN** calls succeed because the API allows that origin
