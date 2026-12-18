# Spec Delta

## Purpose
Explicit, justified handling of the 5 percent positive class using validation-only decisions.

## ADDED Requirements

### Requirement: Threshold chosen on validation
The decision threshold SHALL be chosen on the validation split only, as the threshold with the highest recall among
those whose precision is at least the precision floor, and SHALL be stored for the model package.

#### Scenario: Highest recall above the floor
- **WHEN** the thresholds from 0.01 to 0.99 are scanned on validation probabilities
- **THEN** the chosen threshold is the one with the highest recall among those with precision at least the floor, and
  a tie goes to the higher precision

#### Scenario: Floor respected
- **WHEN** the precision floor is 0.15 (provisional, one constant)
- **THEN** the chosen threshold gives precision of at least 0.15 on validation

#### Scenario: No threshold reaches the floor
- **WHEN** no scanned threshold gives precision of at least the floor
- **THEN** no threshold is chosen, the run reports it, and the floor is not lowered silently

#### Scenario: Curve saved
- **WHEN** the thresholds are scanned
- **THEN** a figure of recall and precision against the threshold, with the chosen one marked, is saved under
  `reports/figures/`

#### Scenario: Threshold stored
- **WHEN** a threshold is chosen
- **THEN** it is saved in `back/models/threshold.json` with the precision floor, `selected_on` set to validation and
  the model name, and it is the value passed to the model package that writes `config.json`

#### Scenario: Test untouched
- **WHEN** the threshold is chosen
- **THEN** no test row is read or used

### Requirement: Imbalance handling justified
The imbalance handling SHALL be compared with no handling on validation, using the shared metric names, and the
choice SHALL be justified in the README.

#### Scenario: Comparison table
- **WHEN** the experiments are compared
- **THEN** a table lists `val_recall`, `val_precision`, `val_f1` and `val_auc_pr` for no handling, class weight, and
  class weight plus the tuned threshold, with no handling plus the tuned threshold as a reference row

#### Scenario: Same data path
- **WHEN** the variants are fitted
- **THEN** each is the same preprocessing and model pipeline fitted on train only, and only `class_weight` and the
  threshold differ

#### Scenario: Always-no reference
- **WHEN** accuracy is mentioned
- **THEN** it is shown only next to recall, with the 95 percent always-no value for context

#### Scenario: Justification written
- **WHEN** the task is finished
- **THEN** the README explains which technique and threshold were kept, why, the provisional status of the floor, and
  that 50 validation positives make the threshold noisy
