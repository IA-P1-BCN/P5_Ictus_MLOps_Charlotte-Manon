# Spec Delta

## Purpose
Automated checks on pull requests so broken code or noisy notebook diffs never reach the integration branch.

## ADDED Requirements

### Requirement: Checks on pull requests
Every pull request to `dev` SHALL run lint and tests, and SHALL NOT be mergeable while they fail.

#### Scenario: Checks on pull requests
- **WHEN** a pull request has a failing test
- **THEN** the merge is blocked and the failing check is shown

#### Scenario: All checks pass
- **WHEN** a pull request has passing tests and clean lint
- **THEN** the checks are green and the merge is allowed after one approval

#### Scenario: Lint failure
- **WHEN** a pull request introduces a lint error
- **THEN** the lint check fails and the merge is blocked

#### Scenario: Target branch
- **WHEN** a pull request targets `main` instead of `dev`
- **THEN** the author is told it must target `dev`

### Requirement: Clean notebooks
Notebooks SHALL be committed without outputs.

#### Scenario: Clean notebooks
- **WHEN** a contributor commits an executed notebook
- **THEN** the committed version has no outputs

#### Scenario: Executed notebook staged
- **WHEN** a notebook with outputs and images is staged
- **THEN** the commit contains it without outputs and the working copy keeps its outputs

#### Scenario: Diff stays small
- **WHEN** a notebook is re-run without code changes
- **THEN** the commit shows no diff
