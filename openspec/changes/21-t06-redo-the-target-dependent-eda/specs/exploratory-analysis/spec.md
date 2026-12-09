# Spec Delta

## Purpose
Exploratory analysis of the stroke dataset that never lets the test split influence decisions.

## ADDED Requirements

### Requirement: No test leakage in the EDA
Any analysis that uses the stroke label SHALL use the train split only.

#### Scenario: No test leakage in the EDA
- **WHEN** the EDA notebook is executed end to end
- **THEN** no cell computes a target-based statistic on validation or test rows
