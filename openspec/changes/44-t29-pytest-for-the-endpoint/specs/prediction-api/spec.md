# Spec Delta

## Purpose
HTTP API exposing health, model information and predictions with validated input.

## ADDED Requirements

### Requirement: Endpoint test coverage
The test suite SHALL cover success and error cases of every endpoint.

#### Scenario: Endpoint test coverage
- **WHEN** the suite runs in CI
- **THEN** all endpoint cases pass

#### Scenario: Cases listed
- **WHEN** the suite is read
- **THEN** it covers `/health`, `/model-info`, valid predict, missing field, wrong type, out-of-range value, null BMI and non-binary gender

#### Scenario: Tests first
- **WHEN** the endpoint is implemented
- **THEN** the tests were committed before the implementation

#### Scenario: No real model needed
- **WHEN** the tests run in CI
- **THEN** they use a fake model so they are fast and do not need MLflow
