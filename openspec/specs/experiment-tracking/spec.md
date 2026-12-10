# experiment-tracking Specification

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## Requirements

### Requirement: Persistent tracking server
The tracking server SHALL run locally in containers and SHALL keep runs and artifacts after a restart.

#### Scenario: Persistent tracking server
- **WHEN** the containers are restarted
- **THEN** previously logged runs and artifacts are still visible

#### Scenario: UI reachable
- **WHEN** the compose stack is started
- **THEN** the tracking UI answers on localhost on the documented port

#### Scenario: Backend database
- **WHEN** a run is logged
- **THEN** its metadata is stored in PostgreSQL and its artifacts in the mounted volume

#### Scenario: Missing credentials
- **WHEN** a required variable is absent from `.env`
- **THEN** the service refuses to start with a clear message

#### Scenario: Not exposed publicly
- **WHEN** the compose file is read
- **THEN** the tracking port is bound to localhost only
