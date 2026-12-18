# Design

## Context

See proposal.md. Rules from `CLAUDE.md` and `docs/DECISIONS.md` section 5: the headline metric is recall of the
positive class, the model and the threshold are chosen on validation, the test split is never read, and the
threshold lives in `config.json`.

What exists today (observed in the code):
- `ictus/models/baseline.py`: `build_baseline(class_weight)` and `evaluate_baselines`, which already scores
  "unweighted" and "balanced" logistic regression on validation, but only at `THRESHOLD = 0.5`.
- `ictus/tracking.py`: `compute_metrics(y_true, y_proba, threshold)` (the shared metric names) and
  `recall_at_precision`.
- `ictus/evaluate.py`: figure helpers shared by every model.
- PR #100 (T20, not merged yet): `save_package(preprocessor, model, threshold, model_version, path)` writes the
  threshold into the package `config.json` and rejects values outside [0, 1].

## Goals / Non-Goals

**Goals:**
- A reusable `choose_threshold` that any model (logistic regression now, Keras in T16/T19) can call with its
  validation probabilities.
- A comparison table and a threshold curve, produced by one command, with validation data only.
- A stored threshold that T20/T27 can load without recomputing it.

**Non-Goals:**
- Choosing the final model (T21), logging to MLflow (T19), tuning hyper-parameters (T22), oversampling (T38).

## Decisions

1. **Which model:** the logistic regression baseline with `class_weight="balanced"`, as planned in
   `docs/DECISIONS.md` section 11 ("T14 imbalance + threshold on the LR baseline"). Alternative: wait for the Keras
   network. Rejected: it would block T14 on T16, and the function is model-agnostic anyway.
2. **Threshold rule:** scan 0.01 to 0.99 in steps of 0.01 on validation probabilities; keep the thresholds with
   precision >= the floor; take the highest recall; break ties with the higher precision, then the higher
   threshold. Alternative: maximise F1. Rejected: it does not follow the project's rule (recall first, precision
   floor).
3. **Precision floor = 0.15, provisional.** It is the value in `docs/DECISIONS.md` section 5, "to confirm after the
   first results". It is a parameter (`PRECISION_FLOOR`), never hard-coded in the scan, and the README says it is
   a team choice, not a medical one. If no threshold reaches the floor, the function returns `None` and the run
   says so; it never lowers the floor by itself.
4. **No class_weight vs class_weight:** reuse `build_baseline`, not a second pipeline. One preprocessing code
   path, fitted on train only, as the project requires.
5. **Where the code lives:** `ictus/threshold.py` (`choose_threshold`, `save_threshold`) and
   `ictus/models/imbalance.py` (`run`, same pattern as `baseline.py`). The curve figure helper goes next to the
   other figure helpers in `ictus/evaluate.py`.
6. **Storing the threshold:** write `back/models/threshold.json` (`threshold`, `precision_floor`, `selected_on:
   "validation"`, `model`). T20's `save_package` takes the number and writes it into `config.json`, so there is one
   source of truth and the two never disagree. `back/models/` is git-ignored.
7. **Metrics:** only `compute_metrics` names (`val_recall`, `val_precision`, `val_f1`, `val_auc_roc`,
   `val_auc_pr`), so T19 can log them unchanged. Accuracy is never a column on its own.

## Risks / Trade-offs

- **Only 50 positives in validation:** the chosen threshold is noisy, and a small shift changes recall by whole
  percentage points. Mitigation: show the full curve, not only the optimum, and say it in the README.
- **The floor 0.15 may change:** the team may revisit it after the first results. Mitigation: it is one constant,
  and the threshold file records the floor it was chosen with.
- **Threshold tuned on validation is optimistic on validation:** the honest number is the one on the test split,
  looked at once in T23. Mitigation: no test row is read here, and the README does not quote the validation
  recall as a final result.
- **T20 is not merged yet:** the link to `save_package` is a one-line call, tested once PR #100 is in `dev`.
  Until then the test only checks the JSON file.
