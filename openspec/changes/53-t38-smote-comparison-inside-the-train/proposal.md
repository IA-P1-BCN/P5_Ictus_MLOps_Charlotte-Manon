# Proposal

## Why

GitHub issue #53 (T38): Extra comparison for the imbalance section.

## What Changes

- Compare oversampling (applied inside train folds only) with `class_weight`.

## Capabilities

### New Capabilities
- `imbalance-handling`: Explicit, justified handling of the 5 percent positive class using validation-only decisions.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #53 (T38) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #15 (US13)
- Depends on: #28 (T13)
- Assignee: @ManonChab
- Level: advanced
- Out of scope: Replacing class_weight as the main technique.
