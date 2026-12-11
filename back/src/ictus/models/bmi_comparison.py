"""T39: four ways of handling a blank `bmi`, compared on the logistic regression baseline.

Run `uv run python -m ictus.models.bmi_comparison` from `back/`. Only the train split is read.
The decision rule was confirmed before the first run (design.md of change 73): the folds are the
same for every variant, so two variants are compared fold by fold, and the more complex option
wins only if its mean AUC-PR gain is larger than the standard deviation of the gains.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from ictus.config import SPLIT_DIR
from ictus.models.baseline import build_baseline
from ictus.split import SEED, TARGET, load_part
from ictus.tracking import cross_validate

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


def run(split_dir: Path = SPLIT_DIR) -> None:
    table, folds = compare(load_part("train", split_dir))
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


if __name__ == "__main__":
    run()
