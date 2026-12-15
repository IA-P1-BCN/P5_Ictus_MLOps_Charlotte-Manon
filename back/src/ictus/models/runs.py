"""T19: the logistic regression and Random Forest runs, logged to MLflow with their packages.

Run `uv run python -m ictus.models.runs --log` from `back/`. Each model is fitted on train, its own
threshold is chosen on validation (never the other model's), and the run is logged through
`log_run` with the shared metric names. The test split is never read. Without `--log` it only
prints the validation table; with it the script stops if `MLFLOW_TRACKING_URI` is not set.
"""

import argparse
import tempfile
from collections.abc import Callable
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from ictus.config import SPLIT_DIR
from ictus.models.baseline import build_baseline
from ictus.models.bmi_comparison import EXPERIMENT, data_version_of
from ictus.models.forest import MIN_SAMPLES_LEAF, N_TREES, build_forest
from ictus.packaging import save_package
from ictus.split import SEED, TARGET, load_part
from ictus.threshold import PRECISION_FLOOR, choose_threshold
from ictus.tracking import compute_metrics, log_run, require_tracking_server

# name -> (pipeline builder, hyperparameters shown on the MLflow run)
MODELS: dict[str, tuple[Callable[[], Pipeline], dict]] = {
    "logreg": (build_baseline, {"class_weight": "balanced"}),
    "rf": (
        build_forest,
        {"class_weight": "balanced", "n_estimators": N_TREES, "min_samples_leaf": MIN_SAMPLES_LEAF},
    ),
}
RUN_NAMES = {"logreg": "logistic-regression-balanced", "rf": "random-forest-balanced"}


def fit_and_choose(
    build: Callable[[], Pipeline],
    train: pd.DataFrame,
    val: pd.DataFrame,
    precision_floor: float = PRECISION_FLOOR,
) -> tuple[Pipeline, np.ndarray, np.ndarray, float | None]:
    """Fit on train; return the model, both probability vectors and its own validation threshold.

    The threshold is None when no threshold reaches the precision floor: it is never invented.
    """
    model = build().fit(train, train[TARGET])
    p_train = model.predict_proba(train)[:, 1]
    p_val = model.predict_proba(val)[:, 1]
    return model, p_train, p_val, choose_threshold(val[TARGET], p_val, precision_floor)


def log_validation_runs(
    train: pd.DataFrame,
    val: pd.DataFrame,
    data_version: str,
    precision_floor: float = PRECISION_FLOOR,
) -> dict[str, str | None]:
    """Log one run per model. Returns run ids (None for a model whose threshold is unreachable)."""
    mlflow.set_experiment(EXPERIMENT)
    run_ids: dict[str, str | None] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (build, hyperparameters) in MODELS.items():
            model, p_train, p_val, threshold = fit_and_choose(build, train, val, precision_floor)
            if threshold is None:
                run_ids[name] = None
                continue
            package = save_package(model[:-1], model[-1], threshold, name, Path(tmp) / name)
            run_ids[name] = log_run(
                run_name=RUN_NAMES[name],
                params={**hyperparameters, "model": name, "precision_floor": precision_floor},
                y_train=train[TARGET],
                p_train=p_train,
                y_val=val[TARGET],
                p_val=p_val,
                threshold=threshold,
                seed=SEED,
                data_version=data_version,
                package_dir=package,
            )
    return run_ids


def validation_table(
    train: pd.DataFrame, val: pd.DataFrame, precision_floor: float = PRECISION_FLOOR
) -> pd.DataFrame:
    """Validation metrics of each model at its own threshold (empty row if unreachable)."""
    rows = {}
    for name, (build, _) in MODELS.items():
        _, _, p_val, threshold = fit_and_choose(build, train, val, precision_floor)
        metrics = {} if threshold is None else compute_metrics(val[TARGET], p_val, threshold)
        rows[name] = {"threshold": threshold, **metrics}
    return pd.DataFrame.from_dict(rows, orient="index")


def run(split_dir: Path = SPLIT_DIR, log: bool = False) -> None:
    if log:
        require_tracking_server()
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    print(f"Validation metrics at each model's own threshold (precision floor {PRECISION_FLOOR}):")
    print(validation_table(train, val).round(3).to_string())

    if log:
        print("\nLogged MLflow runs:")
        for name, run_id in log_validation_runs(train, val, data_version_of(split_dir)).items():
            print(f"  {name}: {run_id or 'not logged: no threshold reaches the precision floor'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log the LR and RF validation runs (T19).")
    parser.add_argument("--log", action="store_true", help="log the runs to MLflow")
    run(log=parser.parse_args().log)
