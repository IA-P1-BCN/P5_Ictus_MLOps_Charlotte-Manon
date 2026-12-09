# Spec Delta

## Purpose
A written, validation-only rule that selects the final model reproducibly.

## ADDED Requirements

### Requirement: Written selection rule
The README SHALL state the rule used to choose the final model, based on validation only.

#### Scenario: Written selection rule
- **WHEN** the final model is chosen
- **THEN** the chosen run satisfies the written rule and the test set was not used

#### Scenario: Rule applied
- **WHEN** the runs are ranked
- **THEN** the model with the highest validation recall among those with precision at least the floor wins, ties broken by AUC-PR

#### Scenario: Tuned runs compete
- **WHEN** the Optuna runs (T22) exist
- **THEN** the best tuned run is ranked with the five base runs by the same rule, so a tuned model can become the final one

#### Scenario: Nobody meets the floor
- **WHEN** no run reaches the precision floor
- **THEN** the README says so and the floor is discussed instead of silently lowered

#### Scenario: Floor is revisited
- **WHEN** the first results are available
- **THEN** the floor value is confirmed or changed in docs/DECISIONS.md with the reason

### Requirement: Choice is traceable
The README SHALL link the chosen run by its run id.

#### Scenario: Reader checks the choice
- **WHEN** a reader opens the linked run
- **THEN** they find the metrics that justify the choice
