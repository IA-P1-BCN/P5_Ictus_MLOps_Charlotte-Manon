# Proposal

## Why

GitHub issue #29 (T14): With 5 % positives, accuracy is useless; recall is the key metric.

## What Changes

- Compare no handling vs `class_weight`, then choose the decision threshold on validation (maximum recall with precision above the agreed floor). Justify in the README.

## Capabilities

### New Capabilities
- `imbalance-handling`: Explicit, justified handling of the 5 percent positive class using validation-only decisions.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #29 (T14) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #7 (US5)
- Depends on: #25 (T10)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Oversampling (SMOTE), which is an extra task.
