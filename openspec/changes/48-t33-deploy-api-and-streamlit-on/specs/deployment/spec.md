# Spec Delta

## Purpose
Public deployment of the API and the Streamlit app.

## ADDED Requirements

### Requirement: Public service
The API and the Streamlit app SHALL be reachable on public URLs.

#### Scenario: Public service
- **WHEN** a person opens the public Streamlit URL
- **THEN** they can submit a patient and get a prediction

#### Scenario: Cold start
- **WHEN** the service was idle
- **THEN** the first request may be slow and the README says so

#### Scenario: Secrets
- **WHEN** the repository is searched
- **THEN** no secret is committed; Render holds them

#### Scenario: Image too big
- **WHEN** the build fails or is too slow with TensorFlow
- **THEN** the fallback (CPU build or ONNX) is documented and tried

#### Scenario: Streamlit reaches the API
- **WHEN** a user submits a patient on the public app
- **THEN** the public API answers and the row is stored
