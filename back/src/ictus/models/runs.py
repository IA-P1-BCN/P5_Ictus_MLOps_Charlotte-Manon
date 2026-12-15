"""T19: the logistic regression and Random Forest runs, logged to MLflow with their packages.

Run `uv run python -m ictus.models.runs --log` from `back/`. Each model is fitted once on train, its
own threshold is chosen on validation (never the other model's), and the run is logged through
`log_run` with the shared metric names. The test split is never read. Without `--log` it only
prints the validation table; with it the script stops if `MLFLOW_TRACKING_URI` is not set.
A model whose run name already exists in the experiment is not logged again.
"""

import argparse
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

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

LOGGED = "logged"
ALREADY_LOGGED = "already logged (skipped)"
NO_THRESHOLD = "not logged: no threshold reaches the precision floor"


class Fitted(NamedTuple):
    """A model fitted on train, its probabilities, and its own validation threshold."""

    model: Pipeline
    p_train: np.ndarray
    p_val: np.ndarray
    threshold: float | None  # None when no threshold reaches the precision floor


class LoggedRun(NamedTuple):
    run_id: str | None  # None when nothing was logged and no run exists under that name
    status: str  # LOGGED, ALREADY_LOGGED or NO_THRESHOLD


def fit_and_choose(
    build: Callable[[], Pipeline],
    train: pd.DataFrame,
    val: pd.DataFrame,
    precision_floor: float = PRECISION_FLOOR,
) -> Fitted:
    """Fit on train and choose the model's own validation threshold (None if unreachable)."""
    model = build().fit(train, train[TARGET])
    p_val = model.predict_proba(val)[:, 1]
    return Fitted(
        model,
        model.predict_proba(train)[:, 1],
        p_val,
        choose_threshold(val[TARGET], p_val, precision_floor),
    )


def fit_all(
    train: pd.DataFrame, val: pd.DataFrame, precision_floor: float = PRECISION_FLOOR
) -> dict[str, Fitted]:
    """Fit every model once; the table and the logged runs are built from this one fit."""
    return {
        name: fit_and_choose(build, train, val, precision_floor)
        for name, (build, _) in MODELS.items()
    }


def existing_run_id(run_name: str) -> str | None:
    """Id of a run already logged under this name in the experiment, if any."""
    found = mlflow.search_runs(
        experiment_names=[EXPERIMENT],
        filter_string=f"attributes.run_name = '{run_name}'",
        max_results=1,
        output_format="list",
    )
    return found[0].info.run_id if found else None


def log_validation_runs(
    fitted: dict[str, Fitted],
    train: pd.DataFrame,
    val: pd.DataFrame,
    data_version: str,
    precision_floor: float = PRECISION_FLOOR,
) -> dict[str, LoggedRun]:
    """Log one run per fitted model, unless it has no threshold or its run name already exists."""
    mlflow.set_experiment(EXPERIMENT)
    outcomes: dict[str, LoggedRun] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (_, hyperparameters) in MODELS.items():
            result = fitted[name]
            if result.threshold is None:
                outcomes[name] = LoggedRun(None, NO_THRESHOLD)
                continue
            if previous := existing_run_id(RUN_NAMES[name]):
                outcomes[name] = LoggedRun(previous, ALREADY_LOGGED)
                continue
            package = save_package(
                result.model[:-1], result.model[-1], result.threshold, name, Path(tmp) / name
            )
            run_id = log_run(
                run_name=RUN_NAMES[name],
                params={**hyperparameters, "model": name, "precision_floor": precision_floor},
                y_train=train[TARGET],
                p_train=result.p_train,
                y_val=val[TARGET],
                p_val=result.p_val,
                threshold=result.threshold,
                seed=SEED,
                data_version=data_version,
                package_dir=package,
            )
            outcomes[name] = LoggedRun(run_id, LOGGED)
    return outcomes


def validation_table(fitted: dict[str, Fitted], val: pd.DataFrame) -> pd.DataFrame:
    """Validation metrics of each model at its own threshold (empty row if unreachable)."""
    rows = {}
    for name, result in fitted.items():
        metrics = (
            {}
            if result.threshold is None
            else compute_metrics(val[TARGET], result.p_val, result.threshold)
        )
        rows[name] = {"threshold": result.threshold, **metrics}
    return pd.DataFrame.from_dict(rows, orient="index")


def run(split_dir: Path = SPLIT_DIR, log: bool = False) -> None:
    if log:
        require_tracking_server()
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    fitted = fit_all(train, val)
    print(f"Validation metrics at each model's own threshold (precision floor {PRECISION_FLOOR}):")
    print(validation_table(fitted, val).round(3).to_string())

    if log:
        print("\nMLflow runs:")
        outcomes = log_validation_runs(fitted, train, val, data_version_of(split_dir))
        for name, outcome in outcomes.items():
            print(f"  {RUN_NAMES[name]}: {outcome.run_id or '-'} ({outcome.status})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log the LR and RF validation runs (T19).")
    parser.add_argument("--log", action="store_true", help="log the runs to MLflow")
    run(log=parser.parse_args().log)
