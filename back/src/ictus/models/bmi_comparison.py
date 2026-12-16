"""T39: four ways of handling a blank `bmi`, compared on the logistic regression baseline.

Run `uv run python -m ictus.models.bmi_comparison` from `back/`. Only the train split is read.
With `--log` the four runs, each with its model package, also go to the MLflow server named by
`MLFLOW_TRACKING_URI`; the script stops if it is not set (`.env` is not read).
The decision rule was confirmed before the first run (design.md of change 73): the folds are the
same for every variant, so two variants are compared fold by fold, and the more complex option
wins only if its mean AUC-PR gain is larger than the standard deviation of the gains.
"""

import argparse
import hashlib
import tempfile
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd

from ictus.config import SPLIT_DIR
from ictus.models.baseline import build_baseline
from ictus.packaging import save_package
from ictus.split import SEED, TARGET, load_part
from ictus.tracking import (
    CV_THRESHOLD,
    cross_validate,
    log_cv_run,
    require_tracking_server,
)

EXPERIMENT = "ictus"  # the validation runs that are ranked; every other module imports this one
# The T39 runs answered one question (how to handle a missing BMI) and use cross-validation
# metrics (`cv_*`), so they live apart from the ranked runs, which all share the `val_*` names.
BMI_EXPERIMENT = "ictus-bmi-t39"
VARIANTS = {
    "A": ("median", True),
    "B": ("knn", True),
    "C": ("knn", False),
    "D": ("median", False),
}


def compare(train: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, list[float]]]:
    """Cross-validate the four variants. Returns the summary table and the AUC-PR of each fold."""
    rows, folds = {}, {}
    for name, (imputer, flag) in VARIANTS.items():
        model = build_baseline(bmi_imputer=imputer, bmi_flag=flag)
        metrics, folds[name] = cross_validate(model, train, train[TARGET], SEED)
        rows[name] = {"imputer": imputer, "bmi_flag": flag, **metrics}
    return pd.DataFrame.from_dict(rows, orient="index"), folds


def paired_gain(variant_folds, reference_folds) -> tuple[float, float]:
    """Mean and standard deviation of the fold by fold differences (variant minus reference)."""
    gains = np.asarray(variant_folds) - np.asarray(reference_folds)
    return float(gains.mean()), float(gains.std())


def is_clear_gain(variant_folds, reference_folds) -> bool:
    mean, std = paired_gain(variant_folds, reference_folds)
    return mean > std


def choose(folds: dict) -> tuple[str, bool]:
    """Apply the rule: first the filling method (both flagged), then the flag with the winner."""
    if is_clear_gain(folds["B"], folds["A"]):
        return "knn", is_clear_gain(folds["B"], folds["C"])
    return "median", is_clear_gain(folds["A"], folds["D"])


def log_variants(train: pd.DataFrame, data_version: str) -> dict[str, str]:
    """Log one CV run per variant, with its package refitted on all of train. Returns run ids."""
    mlflow.set_experiment(BMI_EXPERIMENT)
    run_ids = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (imputer, flag) in VARIANTS.items():
            model = build_baseline(bmi_imputer=imputer, bmi_flag=flag)
            fitted = build_baseline(bmi_imputer=imputer, bmi_flag=flag).fit(train, train[TARGET])
            package = save_package(
                fitted[:-1], fitted[-1], CV_THRESHOLD, f"logreg-bmi-{name}", Path(tmp) / name
            )
            run_ids[name] = log_cv_run(
                run_name=f"t39-{name}-{imputer}-{'flag' if flag else 'noflag'}",
                params={"model": "logreg", "class_weight": "balanced"},
                estimator=model,
                X_train=train,
                y_train=train[TARGET],
                seed=SEED,
                data_version=data_version,
                package_dir=package,
                tags={"imputer": imputer, "bmi_flag": "yes" if flag else "no"},
            )
    return run_ids


def data_version_of(split_dir: Path) -> str:
    """Short hash of the train file: two runs with the same value saw the same rows."""
    content = (Path(split_dir) / "train.csv").read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(content).hexdigest()[:12]


def run(split_dir: Path = SPLIT_DIR, log: bool = False) -> None:
    if log:
        require_tracking_server()
    train = load_part("train", split_dir)
    table, folds = compare(train)
    shown = ["imputer", "bmi_flag", "cv_auc_pr", "cv_auc_pr_std", "cv_recall_at_p015"]
    print("5-fold cross-validation on train:")
    print(table[shown].round(4).to_string())

    print("\nPaired AUC-PR gains (mean, standard deviation):")
    comparisons = [("KNN over median", "B", "A"), ("flag, median", "A", "D")]
    comparisons.append(("flag, KNN", "B", "C"))
    for label, variant, reference in comparisons:
        mean, std = paired_gain(folds[variant], folds[reference])
        print(f"  {label:16s} {variant} - {reference}: {mean:+.4f}, {std:.4f}")

    print("\nAUC-PR of each fold:")
    print(pd.DataFrame(folds).round(4).to_string())

    imputer, flag = choose(folds)
    print(f"\nChosen: imputer={imputer}, bmi_flag={'yes' if flag else 'no'}")

    if log:
        print("\nLogged MLflow runs:")
        for name, run_id in log_variants(train, data_version_of(split_dir)).items():
            print(f"  {name}: {run_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare the blank BMI handlings (T39).")
    parser.add_argument("--log", action="store_true", help="log the four runs to MLflow")
    run(log=parser.parse_args().log)
