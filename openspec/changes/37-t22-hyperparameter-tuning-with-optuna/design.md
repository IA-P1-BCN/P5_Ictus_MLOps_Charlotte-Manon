# Design

## Context

See proposal.md. Project decisions are in `docs/DECISIONS.md` (section 7, T22 entries); this change follows them.

## Goals / Non-Goals

**Goals:**
- Tune the Keras network on validation with Optuna, log every trial as a nested MLflow run, and say honestly whether tuning helped.

**Non-Goals:**
- Tuning sklearn models, a cross-validation objective, test evaluation (T23), the selection rule (T21).

## Decisions

- Objective = validation AUC-PR (threshold-free); each trial's threshold is chosen on validation like every other run. Alternative rejected: validation recall, which moves by 2 points per patient and would tune noise.
- One parent run `keras-optuna` (best trial's shared metrics + package) and one nested child run per trial. `tracking.log_run` gained `nested`, and `log_to_active_run` is the shared body, so there is no parallel logging path.
- Pruned and no-threshold trials are logged as children without `val_*` metrics, so T21 cannot rank them.
- Pruning through a Keras callback (`PruneOnAucPr`), hence an optional `callbacks` argument on `fit_keras`.
- Search space, budget (30 trials, 30 min, seed 42, MedianPruner) as in `docs/DECISIONS.md` section 7.

## Risks / Trade-offs

- The best of N trials chosen on 50 validation strokes is optimistic: stated in the README, the gap alarm is reported and never tuned against.
- Optuna is only in the `train` dependency group: `tests/test_tuning.py` skips itself where it is missing (CI installs the default groups only). Mitigation: ask Charlotte to add the group to CI.
