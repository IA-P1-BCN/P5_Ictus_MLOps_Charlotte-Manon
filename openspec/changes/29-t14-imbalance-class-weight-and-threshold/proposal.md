# Proposal

## Why

Only about 5 % of the patients had a stroke, so a model that always answers "no" is right 95 % of the time and
catches nobody. The project's headline metric is the recall of the positive class, without letting precision
collapse. Two things are still missing after the T10 baseline:

- the baseline compares "no handling" and `class_weight` only at the default threshold 0.5, and the Keras network
  (T13) has recall 0 there, so 0.5 is clearly not the right cut-off;
- no threshold has been chosen, and nothing stores it for the model package (T20) and the API (T27).

## What Changes

- Compare, on the logistic regression baseline and on validation only: no handling, `class_weight="balanced"`, and
  `class_weight="balanced"` plus a tuned threshold (with "no handling plus a tuned threshold" as a fourth row, to
  show which of the two tools does the work).
- Choose the threshold on validation: scan 0.01 to 0.99, keep the thresholds whose precision is at least the floor
  (0.15, provisional), and take the one with the highest recall.
- Save the chosen threshold with its context (floor, split, model) as `back/models/threshold.json`, in the shape the
  model package writes into `config.json`, and save the recall/precision-against-threshold curve as a figure.
- Write the justification (which technique, which threshold, why) in the README performance section.

## Capabilities

### New Capabilities
- `imbalance-handling`: Explicit, justified handling of the 5 percent positive class using validation-only decisions.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #29 (T14) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #7 (US5)
- Depends on: #25 (T10), merged
- Blocks: #37 (T22) and gives T16, T19 and T21 the threshold they need
- Touches Charlotte's work only through one value: the threshold goes into `save_package(..., threshold, ...)` of
  T20 (PR #100), which writes it to `config.json`. No change to her code is needed.
- Assignee: @ManonChab
- Level: essential
- Out of scope: oversampling (SMOTE, T38), the Keras network's own imbalance handling (T16/T19 reuse the same
  function), MLflow logging (T19), and any look at the test split.
