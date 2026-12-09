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

Owner: ManonChab. Part of the user story linked in issue #29. Closes #29 when merged.
