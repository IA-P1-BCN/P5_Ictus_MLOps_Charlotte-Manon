# Spec Delta

## Purpose
Containerised services started with one command with identical dependency versions.

## ADDED Requirements

### Requirement: One-command start
The system SHALL start all services with one compose command.

#### Scenario: One-command start
- **WHEN** a contributor runs the compose command on a clean clone
- **THEN** the API, Streamlit, MLflow and Postgres are reachable on localhost
