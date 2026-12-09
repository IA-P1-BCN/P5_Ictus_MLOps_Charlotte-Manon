# Spec Delta

## Purpose
A test-set performance report evaluated once, with honest limits.

## ADDED Requirements

### Requirement: Single test evaluation
The test split SHALL be evaluated once, after model and threshold are frozen.

#### Scenario: Single test evaluation
- **WHEN** the final report is produced
- **THEN** test metrics and the train-test gap are reported and no choice depended on them
