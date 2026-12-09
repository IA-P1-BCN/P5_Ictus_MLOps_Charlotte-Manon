# Spec Delta

## Purpose
Reproducible Python environment and tooling (uv lockfile, ruff, example environment file) shared by every contributor.

## ADDED Requirements

### Requirement: Reproducible environment
The project SHALL install from the lockfile with one command on Python 3.12.

#### Scenario: Reproducible environment
- **WHEN** a contributor runs the documented install command on a clean clone
- **THEN** the same pinned dependency versions are installed

### Requirement: Generated requirements file
A `requirements.txt` SHALL be produced from the lockfile and SHALL NOT be edited by hand.

#### Scenario: Generated requirements file
- **WHEN** the lockfile changes
- **THEN** regenerating the requirements file yields the new pins
