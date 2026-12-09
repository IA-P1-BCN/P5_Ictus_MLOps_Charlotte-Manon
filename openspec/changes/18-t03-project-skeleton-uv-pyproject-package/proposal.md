# Proposal

## Why

GitHub issue #18 (T03): One reproducible environment for both of us.

## What Changes

- Create `back/pyproject.toml` (Python 3.12, uv), the `ictus` package skeleton, ruff config and `.env.example`; remove the hand-written `requirements.txt` and generate it with `uv export`.

## Capabilities

### New Capabilities
- `project-tooling`: Reproducible Python environment and tooling (uv lockfile, ruff, example environment file) shared by every contributor.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #18 (T03) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #3 (US1)
- Depends on: none
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Training code, API code and Docker images (other tasks); only the skeleton and tooling.
