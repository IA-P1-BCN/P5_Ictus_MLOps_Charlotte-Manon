# Spec Delta

## Purpose
Documentation and rehearsed demo that let anyone run and present the project.

## ADDED Requirements

### Requirement: Verified instructions
The README steps SHALL be verified on a clean clone before delivery.

#### Scenario: Verified instructions
- **WHEN** the clean-clone test is done
- **THEN** the result and the fixes are recorded

#### Scenario: Fresh folder
- **WHEN** the test is done in a new folder with no cached data
- **THEN** every step works or a gap is listed

#### Scenario: Handoff
- **WHEN** a gap is found
- **THEN** it is sent to the owner as a handoff issue

#### Scenario: Other teammate
- **WHEN** the test is run
- **THEN** it is done by the person who did not write the README
