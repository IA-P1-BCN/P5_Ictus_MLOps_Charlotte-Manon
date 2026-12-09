# Spec Delta

## Purpose
Explicit, justified handling of the 5 percent positive class using validation-only decisions.

## ADDED Requirements

### Requirement: Threshold chosen on validation
The decision threshold SHALL be chosen on the validation split only and stored in the model configuration.

#### Scenario: Threshold chosen on validation
- **WHEN** the threshold is tuned
- **THEN** it maximises recall subject to the precision floor on validation and is saved in `config.json`

### Requirement: Imbalance handling justified
The chosen imbalance technique SHALL be compared with no handling and justified with metrics.

#### Scenario: Imbalance handling justified
- **WHEN** the experiments are compared
- **THEN** a table shows recall and precision with and without the technique
