"""T12: 5-fold stratified cross-validation of the two baselines, on the train split only.

Run `uv run python -m ictus.models.cross_validation` from `back/`. It prints the mean and the
standard deviation over the folds of recall, precision, F1, AUC-ROC and AUC-PR for the logistic
regression and the Random Forest, at the fixed threshold 0.5. Validation and test are never read.
With `--log` each model also becomes one MLflow run (with its package refitted on all of train)
and the table is read back from the logged metrics, so the folds are computed once. A model whose
run name already exists in the experiment is not logged again. The script stops if
`MLFLOW_TRACKING_URI` is not set.
"""

import argparse
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import mlflow
import pandas as pd
from sklearn.pipeline import Pipeline

from ictus.config import SPLIT_DIR
from ictus.models.baseline import build_baseline
from ictus.models.bmi_comparison import EXPERIMENT, data_version_of
from ictus.models.forest import MIN_SAMPLES_LEAF, N_TREES, build_forest
from ictus.packaging import save_package
from ictus.split import SEED, TARGET, load_part
from ictus.tracking import (
    CV_THRESHOLD,
    cross_validate,
    existing_run_id,
    log_cv_run,
    require_tracking_server,
)

# model name -> (pipeline builder, hyperparameters shown on the MLflow run)
MODELS: dict[str, tuple[Callable[[], Pipeline], dict]] = {
    "logistic-regression-balanced": (build_baseline, {"class_weight": "balanced"}),
    "random-forest-balanced": (
        build_forest,
        {"class_weight": "balanced", "n_estimators": N_TREES, "min_samples_leaf": MIN_SAMPLES_LEAF},
    ),
}
RUN_PREFIX = "cv-"
# The project's 5 point tolerance: a larger spread between folds makes recall a noisy number.
NOISY_RECALL_STD = 0.05
SHOWN = ["cv_recall", "cv_recall_std", "cv_auc_pr", "cv_auc_pr_std", "cv_precision", "train_cv_gap"]


class CvResult(NamedTuple):
    metrics: dict[str, float]  # the CV_METRIC_NAMES of the model
    run_id: str | None  # None when nothing was logged (no `--log`)
    reused: bool  # True when the run already existed and its metrics were read back


def cross_validate_models(train: pd.DataFrame) -> dict[str, CvResult]:
    """5-fold CV of every model on train; nothing is logged."""
    return {
        name: CvResult(cross_validate(build(), train, train[TARGET], SEED)[0], None, False)
        for name, (build, _) in MODELS.items()
    }


def log_cv_runs(train: pd.DataFrame, data_version: str) -> dict[str, CvResult]:
    """Log one CV run per model (unless its name exists) and return the logged metrics."""
    mlflow.set_experiment(EXPERIMENT)
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (build, hyperparameters) in MODELS.items():
            run_id = existing_run_id(EXPERIMENT, RUN_PREFIX + name)
            reused = run_id is not None
            if run_id is None:
                fitted = build().fit(train, train[TARGET])
                package = save_package(
                    fitted[:-1], fitted[-1], CV_THRESHOLD, name, Path(tmp) / name
                )
                run_id = log_cv_run(
                    run_name=RUN_PREFIX + name,
                    params={**hyperparameters, "model": name},
                    estimator=build(),
                    X_train=train,
                    y_train=train[TARGET],
                    seed=SEED,
                    data_version=data_version,
                    package_dir=package,
                )
            results[name] = CvResult(mlflow.get_run(run_id).data.metrics, run_id, reused)
    return results


def noisy_models(results: dict[str, CvResult]) -> list[str]:
    """Models whose recall varies by more than the tolerance from one fold to the next."""
    return [n for n, r in results.items() if r.metrics["cv_recall_std"] > NOISY_RECALL_STD]


def cv_table(results: dict[str, CvResult]) -> pd.DataFrame:
    return pd.DataFrame({name: r.metrics for name, r in results.items()}).T[SHOWN]


def run(split_dir: Path = SPLIT_DIR, log: bool = False) -> None:
    if log:
        require_tracking_server()
    train = load_part("train", split_dir)
    results = (
        log_cv_runs(train, data_version_of(split_dir)) if log else cross_validate_models(train)
    )
    print(f"5-fold stratified CV on train ({len(train)} patients), threshold {CV_THRESHOLD}:")
    print(cv_table(results).round(3).to_string())

    for name in noisy_models(results):
        print(
            f"\n{name}: recall varies by more than {NOISY_RECALL_STD:.2f} between folds, so a "
            "single validation recall is a noisy number (few positives)."
        )
    if log:
        print("\nMLflow runs:")
        for name, result in results.items():
            note = " (already logged, read back)" if result.reused else ""
            print(f"  {RUN_PREFIX}{name}: {result.run_id}{note}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cross-validate the baselines (T12).")
    parser.add_argument("--log", action="store_true", help="log the runs to MLflow")
    run(log=parser.parse_args().log)
