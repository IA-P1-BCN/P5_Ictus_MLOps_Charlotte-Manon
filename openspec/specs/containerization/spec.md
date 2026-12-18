# containerization Specification

## Purpose
Containerised services started with one command with identical dependency versions.

## Requirements

### Requirement: One-command start
The system SHALL start all services with one compose command.

#### Scenario: One-command start
- **WHEN** a contributor runs the compose command on a clean clone
- **THEN** the API, Streamlit, MLflow and Postgres are reachable on localhost

#### Scenario: Start order
- **WHEN** the stack starts
- **THEN** the database is ready before MLflow and the API connect to it

#### Scenario: Pinned dependencies
- **WHEN** an image is built
- **THEN** it installs from the lockfile and not from latest versions

#### Scenario: Secrets
- **WHEN** the compose file is read
- **THEN** no password is written in it; values come from `.env`

#### Scenario: Persistence
- **WHEN** the stack is stopped and restarted
- **THEN** database and MLflow data are still there

#### Scenario: Healthchecks
- **WHEN** a service is not ready
- **THEN** dependent services wait and the status shows unhealthy
