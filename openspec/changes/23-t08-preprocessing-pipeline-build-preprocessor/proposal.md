# Proposal

## Why

GitHub issue #23 (T08): A single code path for training and serving avoids leakage and train/serve skew.

## What Changes

- One sklearn pipeline implementing DECISIONS 4b: blank `bmi` filled by median or KNN, with or without the `bmi_missing` flag (default median + flag until #73 decides), `high_glucose` flag (>= 126), `Never_worked` merged into `children`, one-hot with `handle_unknown=ignore` (no dropped column), scaling. Saved with joblib.

## Capabilities

### New Capabilities
- `preprocessing`: One preprocessing pipeline fitted on train only and reused by training and serving to avoid leakage and skew.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #23 (T08) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #5 (US3)
- Depends on: #22 (T07), #24 (T09)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Model training and the choice of the decision threshold.
