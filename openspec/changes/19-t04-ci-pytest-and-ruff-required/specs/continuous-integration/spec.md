# Spec Delta

## Purpose
Automated checks on pull requests so broken code or noisy notebook diffs never reach the integration branch.

## ADDED Requirements

### Requirement: Checks on pull requests
Every pull request to `dev` SHALL run lint and tests, and SHALL NOT be mergeable while they fail.

#### Scenario: Checks on pull requests
- **WHEN** a pull request has a failing test
- **THEN** the merge is blocked and the failing check is shown

### Requirement: Clean notebooks
Notebooks SHALL be committed without outputs.

#### Scenario: Clean notebooks
- **WHEN** a contributor commits an executed notebook
- **THEN** the committed version has no outputs
