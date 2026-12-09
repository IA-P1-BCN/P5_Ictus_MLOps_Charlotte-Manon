# Spec Delta

## Purpose
Explicit, justified handling of the 5 percent positive class using validation-only decisions.

## ADDED Requirements

### Requirement: Threshold chosen on validation
The decision threshold SHALL be chosen on the validation split only and stored in the model configuration.

#### Scenario: Threshold chosen on validation
- **WHEN** the threshold is tuned
- **THEN** it maximises recall subject to the precision floor on validation and is saved in `config.json`

#### Scenario: Floor respected
- **WHEN** the precision floor is 0.15
- **THEN** the chosen threshold gives precision at least 0.15 on validation, or the task reports that no threshold satisfies it

#### Scenario: Threshold range
- **WHEN** thresholds from 0.01 to 0.99 are scanned
- **THEN** a curve of recall and precision against threshold is saved

#### Scenario: Test untouched
- **WHEN** the threshold is chosen
- **THEN** no test row is used

### Requirement: Imbalance handling justified
The chosen imbalance technique SHALL be compared with no handling and justified with metrics.

#### Scenario: Imbalance handling justified
- **WHEN** the experiments are compared
- **THEN** a table shows recall and precision with and without the technique

#### Scenario: Table
- **WHEN** the experiments are compared
- **THEN** a table lists recall, precision, F1 and AUC-PR with no handling, class weight, and class weight plus threshold

#### Scenario: Always-no baseline
- **WHEN** accuracy is mentioned
- **THEN** it is shown only next to recall, with the 95 % always-no value for context
