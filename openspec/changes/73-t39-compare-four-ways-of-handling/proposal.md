# Proposal

## Why

GitHub issue #73 (T39): the agreed rule (median plus `bmi_missing` flag) lets a blank BMI act as a stroke signal, which makes no medical sense. The choice between filling methods, with or without the flag, should rest on numbers.

## What Changes

- Compare four runs of the logistic regression baseline that differ only in how a blank `bmi` is handled: median or KNN, with or without the flag.
- Write the winner and the reason in `docs/DECISIONS.md` section 4b and make it the default of the preprocessor.

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities
- `experiment-tracking`: adds a controlled comparison of blank-BMI handling, logged with shared metrics and tags.

## Impact

- Issue: #73 (T39) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #23 (T08), #25 (T10). MLflow logging follows #33 (T18) and #35 (T20)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Resampling (SMOTE), other models, the test split.
