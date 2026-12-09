# Spec Delta

## Purpose
Reproducible Python environment and tooling (uv lockfile, ruff, example environment file) shared by every contributor.

## ADDED Requirements

### Requirement: Reproducible environment
The project SHALL install from the lockfile with one command on Python 3.12.

#### Scenario: Reproducible environment
- **WHEN** a contributor runs the documented install command on a clean clone
- **THEN** the same pinned dependency versions are installed

#### Scenario: Wrong Python version
- **WHEN** a contributor uses Python 3.13 or 3.11
- **THEN** the installer refuses with a message naming the supported version 3.12

#### Scenario: Offline lockfile check
- **WHEN** the lockfile and the project file disagree
- **THEN** the install command fails and says the lockfile is out of date

### Requirement: Generated requirements file
A `requirements.txt` SHALL be produced from the lockfile and SHALL NOT be edited by hand.

#### Scenario: Generated requirements file
- **WHEN** the lockfile changes
- **THEN** regenerating the requirements file yields the new pins

#### Scenario: File header marks it as generated
- **WHEN** the requirements file is opened
- **THEN** it states that it is generated and must not be edited by hand

### Requirement: Lint and format are one command
The project SHALL provide a single documented command that checks lint and formatting, and it SHALL pass on a clean checkout.

#### Scenario: Clean checkout passes
- **WHEN** the lint command is run on a fresh clone
- **THEN** it exits successfully

#### Scenario: Style violation fails
- **WHEN** a file has an unused import
- **THEN** the command exits with a failure naming the file and line

### Requirement: Environment variables are documented
Every environment variable used by the project SHALL be listed with a placeholder value in `.env.example`, and real secrets SHALL NOT be committed.

#### Scenario: New contributor copies the example
- **WHEN** a contributor copies `.env.example` to `.env`
- **THEN** the services start with the placeholder values

#### Scenario: Real secret committed
- **WHEN** a `.env` file is staged
- **THEN** it is ignored by Git
