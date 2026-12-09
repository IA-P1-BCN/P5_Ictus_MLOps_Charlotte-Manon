# Spec Delta

## Purpose
MLflow tracking with identical metric names across runs and a persistent local server.

## ADDED Requirements

### Requirement: Persistent tracking server
The tracking server SHALL run locally in containers and SHALL keep runs and artifacts after a restart.

#### Scenario: Persistent tracking server
- **WHEN** the containers are restarted
- **THEN** previously logged runs and artifacts are still visible
