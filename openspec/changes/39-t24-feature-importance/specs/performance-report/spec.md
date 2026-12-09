# Spec Delta

## Purpose
A test-set performance report evaluated once, with honest limits.

## ADDED Requirements

### Requirement: Variable importance
The report SHALL rank the variables by importance for the final model.

#### Scenario: Variable importance
- **WHEN** the report is generated
- **THEN** a ranked figure and a short interpretation are included

#### Scenario: Computed on validation
- **WHEN** permutation importance runs
- **THEN** it uses validation data and the final model

#### Scenario: Age expected
- **WHEN** the ranking is shown
- **THEN** the report compares it with the EDA, where age is the strongest link

#### Scenario: No causal claim
- **WHEN** the interpretation is written
- **THEN** it says importance is not causation
