# Spec Delta

## Purpose
Persistence of every prediction with its inputs in PostgreSQL.

## ADDED Requirements

### Requirement: Prediction persisted
Every valid prediction SHALL be stored with its inputs and the model version.

#### Scenario: Prediction persisted
- **WHEN** a client posts a valid patient
- **THEN** one new row exists with the same inputs and the returned label

#### Scenario: Invalid call
- **WHEN** a request fails validation
- **THEN** no row is created

#### Scenario: Database down
- **WHEN** the database is unreachable
- **THEN** the prediction is still returned and the failure is logged

#### Scenario: Values stored exactly
- **WHEN** a patient with null BMI is scored
- **THEN** the row stores the null and the returned flag values

#### Scenario: Model version
- **WHEN** a row is read
- **THEN** it has the model version and the threshold used

### Requirement: Stored data is not exposed
The API SHALL NOT offer an endpoint that lists stored patient inputs.

#### Scenario: No listing route
- **WHEN** the API routes are read
- **THEN** there is no route returning stored rows
