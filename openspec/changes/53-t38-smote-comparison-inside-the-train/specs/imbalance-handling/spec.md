# Spec Delta

## Purpose
Explicit, justified handling of the 5 percent positive class using validation-only decisions.

## ADDED Requirements

### Requirement: No leakage from oversampling
Oversampling SHALL be applied to training data only and never to validation or test.

#### Scenario: No leakage from oversampling
- **WHEN** an oversampled run is evaluated
- **THEN** validation and test rows contain no synthetic samples
