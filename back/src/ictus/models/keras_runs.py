"""T19: the three Keras runs (base, class weight, Dropout + L2), logged to MLflow with packages.

Run `uv run python -m ictus.models.keras_runs --log` from `back/`. Same rules as the LR and RF runs
(`ictus.models.runs`): each variant is fitted once on train, its own threshold is chosen on
validation, the run is logged through `log_run` with the shared metric names, a variant whose run
name already exists is not logged again, and the test split is never read.
One change at a time between the variants, to know what moves the metrics.
"""

import argparse
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import NamedTuple

import mlflow
import numpy as np
import pandas as pd
from sklearn.base import TransformerMixin

from ictus.config import FIGURES_DIR, SPLIT_DIR
from ictus.evaluate import save_training_curves
from ictus.models.bmi_comparison import EXPERIMENT, data_version_of
from ictus.models.keras_nn import KerasConfig, fit_keras
from ictus.models.runs import (
    ALREADY_LOGGED,
    LOGGED,
    NO_THRESHOLD,
    LoggedRun,
    validation_table,
)
from ictus.packaging import save_package
from ictus.preprocessing import build_preprocessor
from ictus.split import SEED, TARGET, load_part
from ictus.threshold import PRECISION_FLOOR, choose_threshold
from ictus.tracking import existing_run_id, log_run, require_tracking_server

FIGURE_PATH = FIGURES_DIR / "keras_training_curves.png"

# run name -> network settings. `KerasConfig()` is dropout 0.3 + L2 1e-3, without class weight.
VARIANTS: dict[str, KerasConfig] = {
    "keras-base": KerasConfig(dropout=0.0, l2=0.0),
    "keras-class-weight": KerasConfig(dropout=0.0, l2=0.0, class_weight=True),
    "keras-dropout-l2": KerasConfig(),
}


class KerasFitted(NamedTuple):
    """A Keras variant fitted on train, its probabilities and its own validation threshold."""

    config: KerasConfig
    preprocessor: TransformerMixin
    model: object  # keras.Sequential
    p_train: np.ndarray
    p_val: np.ndarray
    threshold: float | None  # None when no threshold reaches the precision floor
    history: dict[str, list[float]]  # per-epoch loss and AUC-PR, train and validation


def fit_variant(
    config: KerasConfig,
    train: pd.DataFrame,
    val: pd.DataFrame,
    precision_floor: float = PRECISION_FLOOR,
) -> KerasFitted:
    """Fit the preprocessor and the network on train; choose the threshold on validation."""
    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(train).astype("float32")  # fit on train only
    X_val = preprocessor.transform(val).astype("float32")
    y_train, y_val = train[TARGET].to_numpy(), val[TARGET].to_numpy()
    model, history = fit_keras(X_train, y_train, X_val, y_val, config)
    p_train = model.predict(X_train, verbose=0).ravel()
    p_val = model.predict(X_val, verbose=0).ravel()
    threshold = choose_threshold(val[TARGET], p_val, precision_floor)
    return KerasFitted(config, preprocessor, model, p_train, p_val, threshold, history.history)


def fit_all(
    train: pd.DataFrame,
    val: pd.DataFrame,
    precision_floor: float = PRECISION_FLOOR,
    variants: dict[str, KerasConfig] = VARIANTS,
) -> dict[str, KerasFitted]:
    """Fit every variant once; the table and the logged runs are built from this one fit."""
    return {
        name: fit_variant(config, train, val, precision_floor) for name, config in variants.items()
    }


def log_variants(
    fitted: dict[str, KerasFitted],
    train: pd.DataFrame,
    val: pd.DataFrame,
    data_version: str,
    precision_floor: float = PRECISION_FLOOR,
) -> dict[str, LoggedRun]:
    """Log one run per variant, unless it has no threshold or its run name already exists."""
    mlflow.set_experiment(EXPERIMENT)
    outcomes: dict[str, LoggedRun] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, result in fitted.items():
            if result.threshold is None:
                outcomes[name] = LoggedRun(None, NO_THRESHOLD)
                continue
            if previous := existing_run_id(EXPERIMENT, name):
                outcomes[name] = LoggedRun(previous, ALREADY_LOGGED)
                continue
            package = save_package(
                result.preprocessor, result.model, result.threshold, name, Path(tmp) / name
            )
            run_id = log_run(
                run_name=name,
                params={
                    **asdict(result.config),
                    "model": "keras",
                    "precision_floor": precision_floor,
                },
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


def run(split_dir: Path = SPLIT_DIR, log: bool = False, figure_path: Path = FIGURE_PATH) -> None:
    if log:
        require_tracking_server()
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    fitted = fit_all(train, val)
    print(
        f"Validation metrics at each variant's own threshold (precision floor {PRECISION_FLOOR}):"
    )
    print(validation_table(fitted, val).round(3).to_string())
    if figure_path:  # opt-in: the PNG is tracked, a run on another machine must not rewrite it
        save_training_curves({name: r.history for name, r in fitted.items()}, figure_path)
        print(f"Training curves saved in {figure_path}")

    if log:
        print("\nMLflow runs:")
        outcomes = log_variants(fitted, train, val, data_version_of(split_dir))
        for name, outcome in outcomes.items():
            print(f"  {name}: {outcome.run_id or '-'} ({outcome.status})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log the three Keras validation runs (T19).")
    parser.add_argument("--log", action="store_true", help="log the runs to MLflow")
    parser.add_argument("--figure", action="store_true", help=f"write {FIGURE_PATH.name}")
    args = parser.parse_args()
    run(log=args.log, figure_path=FIGURE_PATH if args.figure else None)
