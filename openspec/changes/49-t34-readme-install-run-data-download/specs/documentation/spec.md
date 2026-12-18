# Spec Delta

## Purpose
Documentation and rehearsed demo that let anyone run and present the project.

## ADDED Requirements

### Requirement: Run from the README
The README SHALL contain every step needed to install and run the project.

#### Scenario: Run from the README
- **WHEN** a new person follows the README only
- **THEN** they reach a working prediction

#### Scenario: Data download
- **WHEN** the data is missing
- **THEN** the README says where to get it and which folder to put it in

#### Scenario: Commands
- **WHEN** the README is read
- **THEN** it has the commands for setup, training, MLflow, API, Streamlit, tests and Docker

#### Scenario: Selection rule and report
- **WHEN** the README is read
- **THEN** the selection rule and the report section are present

#### Scenario: Warning
- **WHEN** the README is read
- **THEN** it warns that real patient data must never be entered and that results are classification, not proven future risk
