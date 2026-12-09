# Spec Delta

## Purpose
Persistence of every prediction with its inputs in PostgreSQL.

## ADDED Requirements

### Requirement: Prediction table
The database SHALL have a table storing inputs, probability, threshold, label, model version and timestamp of each prediction.

#### Scenario: Prediction table
- **WHEN** the migration is applied to an empty database
- **THEN** the table exists with those columns
