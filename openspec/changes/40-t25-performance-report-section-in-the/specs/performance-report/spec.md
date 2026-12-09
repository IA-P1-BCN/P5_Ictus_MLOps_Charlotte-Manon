# Spec Delta

## Purpose
A test-set performance report evaluated once, with honest limits.

## ADDED Requirements

### Requirement: Honest limits
The report SHALL state that the work is a classification of past stroke, not proof of future risk.

#### Scenario: Honest limits
- **WHEN** a reader opens the report
- **THEN** the limits are written next to the results

#### Scenario: Contents
- **WHEN** the report is read
- **THEN** it has a metrics table, the confusion matrix, the importance figure, the selection rule and the train-test gap

#### Scenario: No accuracy headline
- **WHEN** the results are summarised
- **THEN** the headline is recall with precision, not accuracy

#### Scenario: Data limits
- **WHEN** limits are listed
- **THEN** they include the 5 % positives, the tiny `Other` gender group, unknown BMI and smoking status, and the noisy test

#### Scenario: Figures versioned
- **WHEN** the report refers to a figure
- **THEN** the file exists in `reports/figures/`
