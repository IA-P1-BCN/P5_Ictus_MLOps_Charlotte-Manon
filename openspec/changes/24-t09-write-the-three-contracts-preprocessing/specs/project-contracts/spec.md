# Spec Delta

## Purpose
Written contracts (preprocessing, API, model package) that let both teammates work against stable interfaces.

## ADDED Requirements

### Requirement: Predict request contract
The API contract SHALL define the raw patient fields, allow a null `bmi`, and offer a non-binary gender option.

#### Scenario: Predict request contract
- **WHEN** a client reads `docs/tech.md`
- **THEN** it can build a valid request without knowing the preprocessing

### Requirement: Model package contract
The model package SHALL accept raw patient fields and return a probability and a label using the stored threshold.

#### Scenario: Model package contract
- **WHEN** a caller passes raw fields to the package
- **THEN** it returns probability and label without any extra preprocessing
