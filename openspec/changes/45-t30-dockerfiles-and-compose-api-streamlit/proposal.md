# Proposal

## Why

GitHub issue #45 (T30): Same versions everywhere, one command to run it.

## What Changes

- Dockerfiles for `back/` and `front/streamlit/` built with uv, and a complete `docker-compose.yml` (postgres, mlflow, api, streamlit) configured from `.env`.

## Capabilities

### New Capabilities
- `containerization`: Containerised services started with one command with identical dependency versions.

### Modified Capabilities
<!-- none -->

## Impact

Owner: Charlottedoulcet. Part of the user story linked in issue #45. Closes #45 when merged.
