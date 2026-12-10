# prediction-api Specification

## Purpose
HTTP API exposing health, model information and predictions with validated input.

## Requirements

### Requirement: Health endpoint
The API SHALL expose `/health` returning a success status when it is running.

#### Scenario: Health endpoint
- **WHEN** a client calls `/health`
- **THEN** it receives HTTP 200

#### Scenario: Model not loaded
- **WHEN** the model package cannot be loaded
- **THEN** `/health` still answers but reports the model as unavailable

### Requirement: Documented API
Every endpoint SHALL appear in the generated OpenAPI documentation.

#### Scenario: Documented API
- **WHEN** a developer opens the docs page
- **THEN** all endpoints and schemas are listed

#### Scenario: Schema examples
- **WHEN** the docs page is opened
- **THEN** the predict request has an example with valid values

#### Scenario: Unknown route
- **WHEN** a client calls an unknown path
- **THEN** the response is a JSON 404 error

### Requirement: Model information
`/model-info` SHALL return the model version, the decision threshold and the list of input fields.

#### Scenario: Info returned
- **WHEN** a client calls `/model-info`
- **THEN** version, threshold and fields are returned

#### Scenario: Dummy model
- **WHEN** the dummy model is used
- **THEN** the version says it is a dummy so nobody mistakes it for the real model

### Requirement: Cross-origin calls allowed
The API SHALL accept browser calls from the origins listed in its configuration.

#### Scenario: Allowed origin
- **WHEN** a browser app on a listed origin calls the API
- **THEN** the call succeeds

#### Scenario: Other origin
- **WHEN** an unlisted origin calls the API
- **THEN** the browser blocks it
