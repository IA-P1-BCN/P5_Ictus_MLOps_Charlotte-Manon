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

Owner: ManonChab. Part of the user story linked in issue #21. Closes #21 when merged.
