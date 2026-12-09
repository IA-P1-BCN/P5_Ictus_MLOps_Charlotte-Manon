# Spec Delta

## Purpose
Exploratory analysis of the stroke dataset that never lets the test split influence decisions.

## ADDED Requirements

### Requirement: No test leakage in the EDA
Any analysis that uses the stroke label SHALL use the train split only.

#### Scenario: No test leakage in the EDA
- **WHEN** the EDA notebook is executed end to end
- **THEN** no cell computes a target-based statistic on validation or test rows

#### Scenario: Rates recomputed on train
- **WHEN** the stroke rate per variable is shown
- **THEN** it is computed on train rows only and the number of rows is printed next to it

#### Scenario: Descriptive views stay global
- **WHEN** counts, nulls and outliers are shown
- **THEN** they may use all rows because they do not use the label

#### Scenario: Difference with the first EDA
- **WHEN** a number of docs/DECISIONS.md section 4b changes on train
- **THEN** the difference is written down and the decision is re-checked

### Requirement: EDA is exported for reviewers
The executed EDA SHALL be exported as HTML in `reports/` so a reviewer sees tables and charts without running the notebook.

#### Scenario: Export is current
- **WHEN** the notebook is changed
- **THEN** the HTML export is regenerated before the pull request is opened

#### Scenario: Notebook stays stripped
- **WHEN** the notebook is committed
- **THEN** only the HTML carries the outputs
