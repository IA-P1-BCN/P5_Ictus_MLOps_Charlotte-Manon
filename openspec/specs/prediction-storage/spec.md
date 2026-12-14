# prediction-storage Specification

## Purpose
Persistence of every prediction with its inputs in PostgreSQL.

## Requirements

### Requirement: Prediction table
The database SHALL have a table storing inputs, probability, threshold, label, model version and timestamp of each prediction.

#### Scenario: Prediction table
- **WHEN** the migration is applied to an empty database
- **THEN** the table exists with those columns

#### Scenario: Reversible
- **WHEN** the migration is downgraded
- **THEN** the table is removed cleanly

#### Scenario: Two databases
- **WHEN** the stack starts
- **THEN** MLflow and the app use separate databases in the same instance

#### Scenario: Constraints
- **WHEN** a row without probability is inserted
- **THEN** the database rejects it

#### Scenario: Connection settings
- **WHEN** the app starts without database variables
- **THEN** it fails with a clear message
