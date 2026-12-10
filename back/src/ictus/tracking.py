"""MLflow logging helper: the same metric names for every run."""

import subprocess
from pathlib import Path

import mlflow
import numpy as np
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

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


def log_run(
    *,
    run_name,
    params,
    y_train,
    p_train,
    y_val,
    p_val,
    threshold,
    seed,
    data_version,
    package_dir,
) -> str:
    """Log one training run with the fixed metric set. Returns the MLflow run id.

    Only train and validation data come in: the test set cannot be logged from here.
    `package_dir` is a saved pyfunc package built elsewhere (T20); it is logged as is.
    """
    if not (Path(package_dir) / "MLmodel").is_file():
        raise FileNotFoundError(f"No pyfunc package (MLmodel file) in {package_dir}")
    metrics = compute_metrics(y_val, p_val, threshold)
    train_recall = recall_score(y_train, np.asarray(p_train) >= threshold, zero_division=0)
    metrics["train_val_gap"] = float(train_recall - metrics["val_recall"])

    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(
            {**params, "threshold": threshold, "seed": seed, "data_version": data_version}
        )
        mlflow.set_tag("git_commit", _git_commit())
        mlflow.log_metrics(metrics)
        mlflow.log_artifacts(str(package_dir), artifact_path="model_package")
        return run.info.run_id


def log_final_test_metrics(run_id: str, y_test, p_test) -> dict[str, float]:
    """The one place the test set is scored. Call it once, on the chosen model's run.

    The threshold is read from the run (chosen on validation), never passed in.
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
    for name, value in metrics.items():
        client.log_metric(run_id, name, value)
    return metrics
