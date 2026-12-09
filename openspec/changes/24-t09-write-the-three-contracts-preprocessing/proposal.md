# Proposal

## Why

GitHub issue #24 (T09): Lets each of us work alone against a stable interface.

## What Changes

- Agree and write: (1) preprocessing/split contract, (2) `docs/tech.md` API contract for `/predict` (null `bmi` allowed, `non-binary` gender option, computed flags not sent by the client), (3) model-package contract (raw fields in, probability + label out).

## Capabilities

### New Capabilities
- `project-contracts`: Written contracts (preprocessing, API, model package) that let both teammates work against stable interfaces.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #24 (T09) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #5 (US3)
- Depends on: none
- Assignee: @ManonChab and @Charlottedoulcet (pairing)
- Level: essential
- Out of scope: Implementing the API or the package; only writing the contracts.
