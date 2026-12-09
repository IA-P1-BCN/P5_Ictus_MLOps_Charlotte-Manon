# Proposal

## Why

GitHub issue #36 (T21): The briefing wants the rule written.

## What Changes

- Write the rule in the README (best validation recall with precision >= 0.15, tie-break AUC-PR; revisit the floor after first results) and apply it to the runs.

## Capabilities

### New Capabilities
- `model-selection`: A written, validation-only rule that selects the final model reproducibly.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #36 (T21) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #34 (T19), #37 (T22)
- Assignee: @ManonChab and @Charlottedoulcet (pairing)
- Level: essential
- Out of scope: Changing the metrics; the rule only selects among existing runs.
