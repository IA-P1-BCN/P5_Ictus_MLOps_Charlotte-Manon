# Proposal

## Why

GitHub issue #33 (T18): The briefing says metrics must always be the same.

## What Changes

- A helper that logs the fixed metric set (recall, precision, F1, AUC-ROC, AUC-PR, train-validation gap), parameters and the model package for any model. The helper logs a package it is given; the package is built by the T20 packaging function (#35) following the T09 model-package contract, and the helper never builds its own.

## Capabilities

### New Capabilities
- `experiment-tracking`: MLflow tracking with identical metric names across runs and a persistent local server.

### Modified Capabilities
<!-- none -->

## Impact

- Issue: #33 (T18) in IA-P1-BCN/P5_Ictus_MLOps_Charlotte-Manon; the board status lives on the issue, not here
- User story: #8 (US6)
- Depends on: #32 (T17)
- Assignee: @Charlottedoulcet
- Level: essential
- Out of scope: Training logic; only logging.
