# Spec Delta

## Purpose
Validation-based hyper-parameter search whose trials are all tracked.

## ADDED Requirements

### Requirement: Validation-based tuning
Hyper-parameter search SHALL optimise a validation metric and SHALL NOT use the test split.

#### Scenario: Validation-based tuning
- **WHEN** the search runs
- **THEN** every trial is logged as a nested run and the best trial is reported
