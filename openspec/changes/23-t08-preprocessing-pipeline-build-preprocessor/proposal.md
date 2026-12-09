# Proposal

## Why

GitHub issue #23 (T08): A single code path for training and serving avoids leakage and train/serve skew.

## What Changes

- One sklearn pipeline implementing DECISIONS 4b: median imputation + `bmi_missing` flag, `high_glucose` flag (>= 126), `Never_worked` merged into `children`, one-hot with `handle_unknown=ignore` (no dropped column), scaling. Saved with joblib.

## Capabilities

### New Capabilities
- `preprocessing`: One preprocessing pipeline fitted on train only and reused by training and serving to avoid leakage and skew.

### Modified Capabilities
<!-- none -->

## Impact

Owner: ManonChab. Part of the user story linked in issue #23. Closes #23 when merged.
