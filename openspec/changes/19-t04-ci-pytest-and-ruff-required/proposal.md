# Proposal

## Why

GitHub issue #19 (T04): Broken code or noisy notebook diffs never reach `dev`.

## What Changes

- Add a GitHub Actions workflow running pytest and ruff on pull requests, and an nbstripout pre-commit hook.

## Capabilities

### New Capabilities
- `continuous-integration`: Automated checks on pull requests so broken code or noisy notebook diffs never reach the integration branch.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #19 (T04) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #3 (US1)
- Depends on: #18 (T03)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Deployment pipelines and Docker image builds in CI.
