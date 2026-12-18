# Design

## Context

See proposal.md. `bmi` is blank for 201 of 5,110 patients. Train has 149 strokes and validation about 50, so one validation patient moves recall by about 2 points.

## Goals / Non-Goals

**Goals:**
- Isolate the effect of the filling method and of the flag.

**Non-Goals:**
- Choosing the final model or threshold (T21, T14).

## Decisions

- **Four runs, a 2 x 2 grid** (median or KNN, flag or not). Alternative: only median+flag against KNN+flag, rejected because it cannot show whether the flag matters.
- **5-fold stratified cross-validation on train** (seed 42), same folds for all runs. Alternative: compare on validation, rejected as too noisy.
- **AUC-PR, and recall at precision >= 0.15**. Alternative: recall at threshold 0.5, rejected because a run can win just by flagging more people.
- **AUC-PR decides, recall at precision >= 0.15 is reported.** AUC-PR is computed per fold (mean and std). Recall at precision >= 0.15 is computed once on the pooled out-of-fold predictions, so it has no fold std. Alternative: per fold, rejected because about 30 strokes per fold is too noisy.
- **Metric names**: `cv_recall`, `cv_precision`, `cv_f1`, `cv_auc_roc`, `cv_auc_pr` (fold means), the same with `_std`, `train_cv_gap` (on recall) and `cv_recall_at_p015` (pooled). Alternative: reuse the `val_` names and rely on the tag, rejected because CV and validation numbers would share a column in MLflow. A CV logging function is added to `ictus.tracking` as a follow-up to T18.
- **One MLflow run per variant** (four runs, no parent or child runs). Its model package is the pipeline refit on the whole train set; fold models are not stored.
- **KNN** uses `KNNImputer(n_neighbors=5)` after encoding and `StandardScaler`, so that large-valued columns such as glucose do not dominate the distance. The scaler ignores blank values when fitted. Neither the target nor the `bmi_missing` flag is an input of the distance: a flag in it would pull the rows with a blank `bmi` toward each other.
- **Tags** `evaluation=cv_train` keep these runs out of the validation-based ranking of T21.

## Decision rule (confirmed by Manon on 2026-12-11, before the first run)

The four runs share their folds, so each comparison is paired: take the AUC-PR difference (variant minus baseline) in each fold, then its mean and standard deviation across folds.

- KNN replaces the median only if the mean difference (KNN minus median, both with the flag) is larger than the standard deviation of those differences.
- The flag is kept only if the mean difference (with minus without the flag, using the filling method chosen above) is larger than the standard deviation of those differences.

## Risks / Trade-offs

- Differences smaller than the noise → the rule falls back to the simpler option.
- A flag that scores better can still be a data-collection artefact → state it as a limit whatever the result.
- T18 and T20 are not done yet → decide right after T10 from this task's own cross-validation, and log the runs in MLflow afterwards.
