# Spec Delta

## Purpose
A reproducible, stratified train/validation/test split saved once and shared by every model.

## ADDED Requirements

### Requirement: Reproducible stratified split
The system SHALL produce a 60/20/20 train/validation/test split, stratified on the stroke label, identical on every run.

#### Scenario: Reproducible stratified split
- **WHEN** the split is generated twice
- **THEN** both runs give identical row assignments and a stroke rate of about 4.9 % in each part

### Requirement: Out-of-vocabulary row set aside
The single patient with gender `Other` SHALL be kept out of train, validation and test, and saved separately.

#### Scenario: Out-of-vocabulary row set aside
- **WHEN** the split is generated
- **THEN** that patient appears in no split and is available for a serving test
