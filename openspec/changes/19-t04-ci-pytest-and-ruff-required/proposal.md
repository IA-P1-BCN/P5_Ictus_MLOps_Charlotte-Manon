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

Owner: Charlottedoulcet. Part of the user story linked in issue #19. Closes #19 when merged.
