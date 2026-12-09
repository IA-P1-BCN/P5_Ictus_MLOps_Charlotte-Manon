# Spec Delta

## Purpose
Persistence of every prediction with its inputs in PostgreSQL.

## ADDED Requirements

### Requirement: Prediction persisted
Every valid prediction SHALL be stored with its inputs and the model version.

#### Scenario: Prediction persisted
- **WHEN** a client posts a valid patient
- **THEN** one new row exists with the same inputs and the returned label
