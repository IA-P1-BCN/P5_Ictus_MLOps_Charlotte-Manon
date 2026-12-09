# Proposal

## Why

GitHub issue #22 (T07): Both of us compare models on exactly the same rows.

## What Changes

- Load the CSV (`bmi` `N/A` strings), set aside the single `gender = Other` row, and save a stratified 60/20/20 split with seed 42.

## Capabilities

### New Capabilities
- `data-split`: A reproducible, stratified train/validation/test split saved once and shared by every model.

### Modified Capabilities
<!-- none -->

## Impact

Owner: ManonChab. Part of the user story linked in issue #22. Closes #22 when merged.
