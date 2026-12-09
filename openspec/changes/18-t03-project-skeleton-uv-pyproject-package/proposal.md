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

Owner: Charlottedoulcet. Part of the user story linked in issue #18. Closes #18 when merged.
