# Spec Delta

## Purpose
A self-contained model package (model, preprocessor, configuration) loaded identically by the app.

## ADDED Requirements

### Requirement: Self-contained package
The model package SHALL contain the model, the fitted preprocessor and the configuration, and SHALL accept raw patient fields.

#### Scenario: Self-contained package
- **WHEN** a caller loads the package and passes raw patient fields
- **THEN** it returns the probability and the label using the stored threshold

### Requirement: Input validation by signature
The package SHALL reject inputs that do not match its signature.

#### Scenario: Input validation by signature
- **WHEN** a required field is missing
- **THEN** a clear error is raised
