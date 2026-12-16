"""MLflow logging helper: the same metric names for every run."""

import os
import subprocess
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold

METRIC_NAMES = (
    "val_recall",
    "val_precision",
    "val_f1",
    "val_auc_roc",
    "val_auc_pr",
    "train_val_gap",  # train recall - validation recall; > 0.05 is the flagged alarm
)

# Same keys with the `test_` prefix. Only log_final_test_metrics() may write them.
TEST_METRIC_NAMES = tuple(n.replace("val_", "test_", 1) for n in METRIC_NAMES[:-1])
# What the final test step writes: the test metrics + train recall - test recall (> 0.05 = alarm).
FINAL_METRIC_NAMES = (*TEST_METRIC_NAMES, "train_test_gap")

# Cross-validated runs on train only (T39). Mean and std over the folds, hence no `val_` prefix.
_CV_BASE = ("cv_recall", "cv_precision", "cv_f1", "cv_auc_roc", "cv_auc_pr")
CV_METRIC_NAMES = (
    *_CV_BASE,
    *(f"{n}_std" for n in _CV_BASE),
    "train_cv_gap",  # mean train recall - mean CV recall; > 0.05 is the flagged alarm
    "cv_recall_at_p015",  # pooled out-of-fold, no std: reported only, AUC-PR decides
)
# AUC-PR of each fold, logged with step = fold index (0..4). The same seed gives the same folds
# for every variant, so T39 can take the paired per-fold differences between two runs.
CV_FOLD_METRIC = "cv_auc_pr_fold"
CV_THRESHOLD = 0.5  # fixed: the real threshold is chosen on validation (T14), not here
CV_FOLDS = 5


def require_tracking_server() -> None:
    """Stop a logging script when no server is named: MLflow would silently log to a local file."""
    if not os.environ.get("MLFLOW_TRACKING_URI"):
        raise SystemExit(
            "MLFLOW_TRACKING_URI is not set, so the runs would not reach the MLflow server. "
            "From the host, use http://localhost:5001."
        )


def existing_run_id(experiment_name: str, run_name: str) -> str | None:
    """Id of a run already logged under this name in the experiment, if any.

    Logging scripts use it to skip a run instead of adding a duplicate on a re-run.
    """
    found = mlflow.search_runs(
        experiment_names=[experiment_name],
        filter_string=f"attributes.run_name = '{run_name}'",
        max_results=1,
        output_format="list",
    )
    return found[0].info.run_id if found else None


class StaleRunError(RuntimeError):
    """An existing run has the name we want but was logged with other data or settings."""


def changed_params(run_id: str, expected: dict) -> dict[str, tuple[str, str | None]]:
    """Params of the run that differ from `expected`: name -> (logged value, expected value).

    MLflow stores every param as a string, so the comparison is on `str(value)`. A param the run
    never logged shows as None.
    """
    logged = mlflow.get_run(run_id).data.params
    return {
        key: (logged.get(key), str(value))
        for key, value in expected.items()
        if logged.get(key) != str(value)
    }


def compute_metrics(y_true, y_proba, threshold: float) -> dict[str, float]:
    """Validation metrics. recall/precision/F1 use the threshold; the AUCs do not."""
    y_pred = np.asarray(y_proba) >= threshold
    return {
        "val_recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "val_precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "val_f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "val_auc_roc": float(roc_auc_score(y_true, y_proba)),
        "val_auc_pr": float(average_precision_score(y_true, y_proba)),
    }


def recall_at_precision(y_true, y_proba, min_precision: float) -> float:
    """Best recall reachable with precision >= min_precision (0.0 if none does)."""
    precision, recall, _ = precision_recall_curve(y_true, y_proba)
    return float(max(recall[precision >= min_precision], default=0.0))


def _git_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=Path(__file__).parent,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"  # e.g. inside the Docker image, which has no git
    return out.stdout.strip()


def _check_package(package_dir) -> None:
    if not (Path(package_dir) / "MLmodel").is_file():
        raise FileNotFoundError(f"No pyfunc package (MLmodel file) in {package_dir}")


def log_to_active_run(
    *,
    params,
    y_train,
    p_train,
    y_val,
    p_val,
    threshold,
    seed,
    data_version,
    package_dir,
) -> None:
    """Log the fixed metric set, params and package into the MLflow run that is already open.

    Only train and validation data come in: the test set cannot be logged from here.
    `package_dir` is a saved pyfunc package built elsewhere (T20); it is logged as is.
    """
    _check_package(package_dir)
    metrics = compute_metrics(y_val, p_val, threshold)
    train_recall = recall_score(y_train, np.asarray(p_train) >= threshold, zero_division=0)
    metrics["train_val_gap"] = float(train_recall - metrics["val_recall"])

    mlflow.log_params(
        {**params, "threshold": threshold, "seed": seed, "data_version": data_version}
    )
    mlflow.set_tag("git_commit", _git_commit())
    mlflow.log_metrics(metrics)
    mlflow.log_artifacts(str(package_dir), artifact_path="model_package")


def log_run(*, run_name, nested=False, package_dir, **logged) -> str:
    """Log one training run with the fixed metric set. Returns the MLflow run id.

    `nested=True` makes it a child of the run that is open (T22 trials). The other arguments are
    those of `log_to_active_run`. A missing package is refused before any run is created.
    """
    _check_package(package_dir)
    with mlflow.start_run(run_name=run_name, nested=nested) as run:
        log_to_active_run(package_dir=package_dir, **logged)
        return run.info.run_id


def log_final_test_metrics(run_id: str, y_test, p_test, before_log=None) -> dict[str, float]:
    """The one place the test set is scored. Call it once, on the chosen model's run.

    The threshold is read from the run (chosen on validation), never passed in.
    `before_log(metrics)` runs first: logged metrics block a rerun, so the report is written there.
    """
    client = mlflow.MlflowClient()
    data = client.get_run(run_id).data
    if any(name in data.metrics for name in FINAL_METRIC_NAMES):
        raise RuntimeError(
            f"Run {run_id} already has test metrics: the test set is looked at once."
        )
    scored = compute_metrics(y_test, p_test, float(data.params["threshold"]))
    metrics = {k.replace("val_", "test_", 1): v for k, v in scored.items()}
    train_recall = data.metrics["train_val_gap"] + data.metrics["val_recall"]
    metrics["train_test_gap"] = float(train_recall - metrics["test_recall"])
    if before_log:
        before_log(metrics)
    for name, value in metrics.items():
        client.log_metric(run_id, name, value)
    return metrics


def cross_validate(estimator, X_train, y_train, seed) -> tuple[dict[str, float], list[float]]:
    """5-fold stratified CV on the train set: the CV_METRIC_NAMES and the AUC-PR of each fold.

    `estimator` is an unfitted pipeline, cloned and fitted on each fold's training rows only.
    """
    # Keep the column names: the T08 preprocessor selects the raw fields by name.
    X_train = X_train if hasattr(X_train, "iloc") else pd.DataFrame(X_train)
    y_train = np.asarray(y_train)
    folds = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=seed)

    scores, train_recalls = [], []
    oof = np.zeros(len(y_train))  # out-of-fold probabilities, pooled for recall at precision
    for fit_idx, eval_idx in folds.split(X_train, y_train):
        model = clone(estimator).fit(X_train.iloc[fit_idx], y_train[fit_idx])
        p_eval = model.predict_proba(X_train.iloc[eval_idx])[:, 1]
        p_fit = model.predict_proba(X_train.iloc[fit_idx])[:, 1]
        oof[eval_idx] = p_eval
        scores.append(compute_metrics(y_train[eval_idx], p_eval, CV_THRESHOLD))
        train_recalls.append(recall_score(y_train[fit_idx], p_fit >= CV_THRESHOLD, zero_division=0))

    metrics = {}
    for name in _CV_BASE:
        values = [s[name.replace("cv_", "val_", 1)] for s in scores]
        metrics[name] = float(np.mean(values))
        metrics[f"{name}_std"] = float(np.std(values))
    metrics["train_cv_gap"] = float(np.mean(train_recalls) - metrics["cv_recall"])
    metrics["cv_recall_at_p015"] = recall_at_precision(y_train, oof, 0.15)
    return metrics, [s["val_auc_pr"] for s in scores]


def log_cv_run(
    *,
    run_name,
    params,
    estimator,
    X_train,
    y_train,
    seed,
    data_version,
    package_dir,
    tags=None,
) -> str:
    """Log one 5-fold CV run on the train set only. Returns the MLflow run id.

    `tags` are extra run tags (T39: `imputer`, `bmi_flag`); `evaluation=cv_train` always wins.

    `estimator` is an UNFITTED pipeline (imputer and scaler inside): it is cloned and fitted on
    each fold's training rows only, so nothing leaks. `package_dir` is the pipeline refitted on
    the whole train set and saved as a pyfunc package elsewhere (T20); it is logged as is.
    Validation and test data cannot come in.
    """
    if not (Path(package_dir) / "MLmodel").is_file():
        raise FileNotFoundError(f"No pyfunc package (MLmodel file) in {package_dir}")
    metrics, fold_auc_pr = cross_validate(estimator, X_train, y_train, seed)

    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(
            {
                **params,
                "threshold": CV_THRESHOLD,
                "n_folds": CV_FOLDS,
                "seed": seed,
                "data_version": data_version,
            }
        )
        # evaluation last: a caller's tag cannot move a CV run into the validation ranking
        mlflow.set_tags({**(tags or {}), "git_commit": _git_commit(), "evaluation": "cv_train"})
        mlflow.log_metrics(metrics)
        for fold, value in enumerate(fold_auc_pr):
            mlflow.log_metric(CV_FOLD_METRIC, value, step=fold)
        mlflow.log_artifacts(str(package_dir), artifact_path="model_package")
        return run.info.run_id
