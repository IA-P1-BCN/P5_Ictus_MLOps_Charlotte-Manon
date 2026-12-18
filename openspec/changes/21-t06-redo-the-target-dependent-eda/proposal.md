# Proposal

## Why

GitHub issue #21 (T06): The test set must not influence any decision.

## What Changes

- After the split, recompute stroke rates, correlations and variable rankings on train; keep descriptive views (counts, nulls, outliers) as they are.

## Capabilities

### New Capabilities
- `exploratory-analysis`: Exploratory analysis of the stroke dataset that never lets the test split influence decisions.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #21 (T06) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #4 (US2)
- Depends on: #22 (T07)
- Assignee: @ManonChab
- Level: essential
- Out of scope: Choosing preprocessing rules (already decided in docs/DECISIONS.md section 4b).
