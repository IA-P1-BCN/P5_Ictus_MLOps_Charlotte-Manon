# Spec Delta

## Purpose
HTTP API exposing health, model information and predictions with validated input.

## ADDED Requirements

### Requirement: Health endpoint
The API SHALL expose `/health` returning a success status when it is running.

#### Scenario: Health endpoint
- **WHEN** a client calls `/health`
- **THEN** it receives HTTP 200

### Requirement: Documented API
Every endpoint SHALL appear in the generated OpenAPI documentation.

#### Scenario: Documented API
- **WHEN** a developer opens the docs page
- **THEN** all endpoints and schemas are listed
