# Proposal

## Why

GitHub issue #45 (T30): Same versions everywhere, one command to run it.

## What Changes

- Dockerfiles for `back/` and `front/streamlit/` built with uv, and add the api and streamlit services to the `docker-compose.yml` that T17 (#32) started with postgres and mlflow. The streamlit service is added once #43 (T28) exists; it does not block the api, the database or the later tasks configured from `.env`.

## Capabilities

### New Capabilities
- `containerization`: Containerised services started with one command with identical dependency versions.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #45 (T30) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #11 (US9)
- Depends on: #32 (T17), #41 (T26)
- Assignee: @Charlottedoulcet
- Level: advanced
- Out of scope: Public deployment.
