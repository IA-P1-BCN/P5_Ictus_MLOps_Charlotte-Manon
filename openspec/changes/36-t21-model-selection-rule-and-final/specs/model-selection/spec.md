# Spec Delta

## Purpose
A written, validation-only rule that selects the final model reproducibly.

## ADDED Requirements

### Requirement: Written selection rule
The README SHALL state the rule used to choose the final model, based on validation only.

#### Scenario: Written selection rule
- **WHEN** the final model is chosen
- **THEN** the chosen run satisfies the written rule and the test set was not used
