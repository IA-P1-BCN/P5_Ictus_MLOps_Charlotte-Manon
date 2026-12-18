"""T22: tune the Keras network with Optuna; one parent MLflow run, one nested run per trial.

Run `uv run --group train python -m ictus.tune` from `back/` with `MLFLOW_TRACKING_URI` set.

- Objective: validation AUC-PR (threshold-free), to maximise. Each trial still gets its own
  threshold, chosen on validation like every other run (`choose_threshold`).
- Only train and validation are read; the test split is never loaded.
- The parent run `keras-optuna` carries the best trial's metrics (the shared `METRIC_NAMES`), its
  model package and the search settings, so the comparison can rank it like the other runs.
  Each trial is a child run (tag `optuna_state`): complete trials carry the same metrics and a
  package; pruned trials and trials without a reachable threshold carry no `val_*` metric, so
  they can never be ranked.
"""

import argparse
import json
import tempfile
import time
from dataclasses import asdict, replace
from pathlib import Path

import keras
import mlflow
import numpy as np
import optuna
import pandas as pd
from sklearn.metrics import average_precision_score

from ictus.config import SPLIT_DIR
from ictus.models.bmi_comparison import EXPERIMENT, data_version_of
from ictus.models.keras_nn import KerasConfig, fit_keras
from ictus.models.keras_runs import KerasFitted
from ictus.models.runs import ALREADY_LOGGED, LOGGED, LoggedRun
from ictus.packaging import save_package
from ictus.preprocessing import build_preprocessor
from ictus.split import SEED, TARGET, load_part
from ictus.threshold import PRECISION_FLOOR, choose_threshold
from ictus.tracking import (
    METRIC_NAMES,
    existing_run_id,
    log_run,
    log_to_active_run,
    require_tracking_server,
)

PARENT_RUN_NAME = "keras-optuna"
UNTUNED_RUN_NAME = "keras-dropout-l2"  # the untuned Keras run the best trial must beat
N_TRIALS = 30
TIMEOUT_SECONDS = 30 * 60
NO_BEST_TRIAL = "not logged: every trial was pruned or had no reachable threshold"

# Written to MLflow (param `search_space`) and to docs/DECISIONS.md: keep the three in step.
UNITS = {"32-16": (32, 16), "64-32": (64, 32), "128-64": (128, 64)}
SEARCH_SPACE = {
    "units": list(UNITS),
    "dropout": [0.0, 0.5],
    "l2": [1e-5, 1e-2, "log"],
    "learning_rate": [1e-4, 1e-2, "log"],
    "class_weight": [False, True],
    "batch_size": 64,  # fixed
}


def suggest_config(trial: optuna.Trial, base: KerasConfig) -> KerasConfig:
    """The settings of one trial; what is not searched (epochs, batch size...) stays in `base`."""
    return replace(
        base,
        units=UNITS[trial.suggest_categorical("units", list(UNITS))],
        dropout=trial.suggest_float("dropout", 0.0, 0.5),
        l2=trial.suggest_float("l2", 1e-5, 1e-2, log=True),
        learning_rate=trial.suggest_float("learning_rate", 1e-4, 1e-2, log=True),
        class_weight=trial.suggest_categorical("class_weight", [False, True]),
    )


class PruneOnAucPr(keras.callbacks.Callback):
    """At each epoch end, report the validation AUC-PR to Optuna and stop a clearly worse trial."""

    def __init__(self, trial: optuna.Trial, X_val: np.ndarray, y_val: np.ndarray):
        super().__init__()
        self.trial, self.X_val, self.y_val = trial, X_val, y_val
        self.last_auc_pr: float | None = None
        self.pruned_at_epoch: int | None = None

    def on_epoch_end(self, epoch, logs=None):
        p_val = self.model.predict(self.X_val, verbose=0).ravel()
        self.last_auc_pr = float(average_precision_score(self.y_val, p_val))
        self.trial.report(self.last_auc_pr, step=epoch)
        if self.trial.should_prune():
            self.pruned_at_epoch = epoch
            raise optuna.TrialPruned()


class _Best:
    """The best finished trial so far, kept in memory so it is packaged without a re-fit."""

    def __init__(self):
        self.value, self.number, self.fitted = -np.inf, None, None

    def offer(self, value: float, number: int, fitted: KerasFitted) -> None:
        if value > self.value:
            self.value, self.number, self.fitted = value, number, fitted


def _log_unfinished_trial(number: int, config: KerasConfig, state: str, metrics: dict) -> None:
    """Child run of a trial that gave no usable model: params, state and its own metric names."""
    with mlflow.start_run(run_name=f"trial-{number:02d}", nested=True):
        mlflow.log_params({**asdict(config), "model": "keras", "trial_number": number})
        mlflow.set_tag("optuna_state", state)
        mlflow.log_metrics(metrics)


def finished_parent_run_id() -> str | None:
    """Id of the latest `keras-optuna` run that finished and carries the best trial's metrics.

    A study that crashed, was interrupted or ended without a best trial leaves a parent run that is
    not FINISHED or has no `val_auc_pr`: it must not block the next launch.
    """
    found = mlflow.search_runs(
        experiment_names=[EXPERIMENT],
        filter_string=(
            f"attributes.run_name = '{PARENT_RUN_NAME}' and attributes.status = 'FINISHED'"
        ),
        order_by=["attributes.start_time DESC"],
        output_format="list",
    )
    return next((run.info.run_id for run in found if "val_auc_pr" in run.data.metrics), None)


def tune(
    train: pd.DataFrame,
    val: pd.DataFrame,
    data_version: str,
    *,
    n_trials: int = N_TRIALS,
    timeout: float = TIMEOUT_SECONDS,
    precision_floor: float = PRECISION_FLOOR,
    base: KerasConfig | None = None,
    pruner: optuna.pruners.BasePruner | None = None,
) -> LoggedRun:
    """Search on validation AUC-PR and log the parent run and one child run per trial."""
    base = base or KerasConfig()
    mlflow.set_experiment(EXPERIMENT)
    if previous := finished_parent_run_id():
        return LoggedRun(previous, ALREADY_LOGGED)  # do not spend the budget again

    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(train).astype("float32")  # fit on train only
    X_val = preprocessor.transform(val).astype("float32")
    y_train, y_val = train[TARGET].to_numpy(), val[TARGET].to_numpy()
    best = _Best()

    def objective(trial: optuna.Trial) -> float:
        config = suggest_config(trial, base)
        pruning = PruneOnAucPr(trial, X_val, y_val)
        try:
            model, history = fit_keras(X_train, y_train, X_val, y_val, config, callbacks=[pruning])
        except optuna.TrialPruned:
            _log_unfinished_trial(
                trial.number,
                config,
                "pruned",
                {"pruned_at_epoch": pruning.pruned_at_epoch, "last_auc_pr": pruning.last_auc_pr},
            )
            raise
        finally:
            keras.backend.clear_session()  # 30 networks in one process: free the graphs
        p_train = model.predict(X_train, verbose=0).ravel()
        p_val = model.predict(X_val, verbose=0).ravel()
        auc_pr = float(average_precision_score(y_val, p_val))
        threshold = choose_threshold(y_val, p_val, precision_floor)
        if threshold is None:
            _log_unfinished_trial(trial.number, config, "no_threshold", {"last_auc_pr": auc_pr})
            return auc_pr  # counts for the search, but there is no model to rank
        fitted = KerasFitted(
            config, preprocessor, model, p_train, p_val, threshold, history.history
        )
        with tempfile.TemporaryDirectory() as tmp:
            package = save_package(
                preprocessor, model, threshold, f"trial-{trial.number}", Path(tmp) / "pkg"
            )
            run_id = log_run(
                run_name=f"trial-{trial.number:02d}",
                nested=True,
                params={
                    **asdict(config),
                    "model": "keras",
                    "precision_floor": precision_floor,
                    "trial_number": trial.number,
                },
                y_train=y_train,
                p_train=p_train,
                y_val=y_val,
                p_val=p_val,
                threshold=threshold,
                seed=SEED,
                data_version=data_version,
                package_dir=package,
            )
        mlflow.MlflowClient().set_tag(run_id, "optuna_state", "complete")
        best.offer(auc_pr, trial.number, fitted)
        return auc_pr

    study = optuna.create_study(
        direction="maximize",
        sampler=optuna.samplers.TPESampler(seed=SEED),
        pruner=pruner or optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=5),
    )
    with mlflow.start_run(run_name=PARENT_RUN_NAME) as parent:
        started = time.monotonic()
        study.optimize(objective, n_trials=n_trials, timeout=timeout)
        elapsed = time.monotonic() - started

        trials = study.trials_dataframe(attrs=("number", "state", "value", "params", "duration"))
        mlflow.log_text(trials.to_csv(index=False), "trials.csv")
        mlflow.set_tag("search", "optuna")
        if best.fitted is None:
            mlflow.set_tag("optuna_state", "no_best_trial")
            return LoggedRun(parent.info.run_id, NO_BEST_TRIAL)

        states = trials["state"].value_counts()
        with tempfile.TemporaryDirectory() as tmp:
            package = save_package(
                best.fitted.preprocessor,
                best.fitted.model,
                best.fitted.threshold,
                PARENT_RUN_NAME,
                Path(tmp) / "pkg",
            )
            log_to_active_run(
                params={
                    **asdict(best.fitted.config),
                    "model": "keras",
                    "precision_floor": precision_floor,
                    "objective": "val_auc_pr",
                    "sampler": f"TPESampler(seed={SEED})",
                    "pruner": type(study.pruner).__name__,
                    "search_space": json.dumps(SEARCH_SPACE),
                    "n_trials_requested": n_trials,
                    "n_trials_complete": int(states.get("COMPLETE", 0)),
                    "n_trials_pruned": int(states.get("PRUNED", 0)),
                    "timeout_seconds": int(timeout),
                    "elapsed_seconds": round(elapsed, 1),
                    "best_trial": best.number,
                },
                y_train=y_train,
                p_train=best.fitted.p_train,
                y_val=y_val,
                p_val=best.fitted.p_val,
                threshold=best.fitted.threshold,
                seed=SEED,
                data_version=data_version,
                package_dir=package,
            )
    return LoggedRun(parent.info.run_id, LOGGED)


def compare_with_untuned(tuned_run_id: str) -> pd.DataFrame:
    """Validation metrics of the untuned Keras run and of the tuned parent, side by side."""
    untuned_id = existing_run_id(EXPERIMENT, UNTUNED_RUN_NAME)
    if untuned_id is None:
        raise LookupError(f"No run named {UNTUNED_RUN_NAME} in experiment {EXPERIMENT}")
    metrics = {
        UNTUNED_RUN_NAME: mlflow.get_run(untuned_id).data.metrics,
        PARENT_RUN_NAME: mlflow.get_run(tuned_run_id).data.metrics,
    }
    table = pd.DataFrame(metrics).loc[list(METRIC_NAMES)]
    table["difference"] = table[PARENT_RUN_NAME] - table[UNTUNED_RUN_NAME]
    return table


def run(split_dir: Path = SPLIT_DIR, n_trials: int = N_TRIALS, timeout: float = TIMEOUT_SECONDS):
    require_tracking_server()
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    outcome = tune(train, val, data_version_of(split_dir), n_trials=n_trials, timeout=timeout)
    print(f"{PARENT_RUN_NAME}: {outcome.run_id} ({outcome.status})")
    if outcome.status in (LOGGED, ALREADY_LOGGED):
        print(compare_with_untuned(outcome.run_id).round(3).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tune the Keras network with Optuna (T22).")
    parser.add_argument("--trials", type=int, default=N_TRIALS)
    parser.add_argument("--timeout", type=float, default=TIMEOUT_SECONDS, help="seconds")
    args = parser.parse_args()
    run(n_trials=args.trials, timeout=args.timeout)
