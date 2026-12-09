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

- Issue: #22 (T07) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #5 (US3)
- Depends on: #18 (T03)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Preprocessing of the features; only the loading and the split.
