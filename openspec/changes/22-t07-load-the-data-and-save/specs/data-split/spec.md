# Spec Delta

## Purpose
A reproducible, stratified train/validation/test split saved once and shared by every model.

## ADDED Requirements

### Requirement: Reproducible stratified split
The system SHALL produce a 60/20/20 train/validation/test split, stratified on the stroke label, identical on every run.

#### Scenario: Reproducible stratified split
- **WHEN** the split is generated twice
- **THEN** both runs give identical row assignments and a stroke rate of about 4.9 % in each part

#### Scenario: Sizes
- **WHEN** the split is generated on 5,109 usable rows
- **THEN** train has about 60 %, validation about 20 % and test about 20 % of the rows

#### Scenario: Stroke rate preserved
- **WHEN** the split is generated
- **THEN** each part keeps a stroke rate close to 4.9 % and each part has at least 40 positives

#### Scenario: Different seed
- **WHEN** the seed is changed
- **THEN** the assignment changes, and the default seed gives the documented split

### Requirement: Out-of-vocabulary row set aside
The single patient with gender `Other` SHALL be kept out of train, validation and test, and saved separately.

#### Scenario: Out-of-vocabulary row set aside
- **WHEN** the split is generated
- **THEN** that patient appears in no split and is available for a serving test

#### Scenario: Row is reusable
- **WHEN** the serving path is tested
- **THEN** the saved set-aside row can be sent to the model package to check that an unseen gender does not break it

### Requirement: Missing BMI is read as missing
The loader SHALL read the `N/A` text of `bmi` as a missing value and SHALL keep all 5,110 rows.

#### Scenario: N/A strings
- **WHEN** the CSV is loaded
- **THEN** 201 `bmi` values are missing and `bmi` is numeric

#### Scenario: File not found
- **WHEN** the CSV is absent
- **THEN** the error says where to download it and mentions the README

### Requirement: No overlap between parts
A patient SHALL appear in exactly one of train, validation and test.

#### Scenario: Disjoint ids
- **WHEN** the three parts are compared by patient id
- **THEN** their intersection is empty and their union plus the set-aside row is the whole dataset
