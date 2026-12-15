"""T14: imbalance handling on the logistic regression baseline, and the validation threshold.

Run `uv run python -m ictus.models.imbalance` from `back/`: it fits on train, compares the
handlings on validation, chooses the threshold on validation and saves it. The test split is never
read.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ictus.config import FIGURES_DIR, MODELS_DIR, SPLIT_DIR
from ictus.evaluate import save_threshold_curve
from ictus.models.baseline import THRESHOLD, build_baseline
from ictus.split import TARGET, load_part
from ictus.threshold import PRECISION_FLOOR, choose_threshold, save_threshold, scan_thresholds
from ictus.tracking import compute_metrics

CHOSEN_MODEL = "logreg_balanced"
TABLE_METRICS = ["val_recall", "val_precision", "val_f1", "val_auc_pr"]
FIGURE_PATH = FIGURES_DIR / "threshold_curve.png"
THRESHOLD_PATH = MODELS_DIR / "threshold.json"


@dataclass(frozen=True)
class Comparison:
    table: pd.DataFrame  # one row per handling, validation metrics at that row's threshold
    threshold: float | None  # chosen for the class-weighted model; None if the floor is unreachable
    scan: pd.DataFrame  # recall and precision of the class-weighted model for every threshold


def compare_handling(
    train: pd.DataFrame, val: pd.DataFrame, precision_floor: float = PRECISION_FLOOR
) -> Comparison:
    """Fit with and without class_weight on train; score and tune the threshold on validation."""
    y_val = val[TARGET]
    plain = _validation_probabilities(None, train, val)
    weighted = _validation_probabilities("balanced", train, val)
    plain_threshold = choose_threshold(y_val, plain, precision_floor)
    weighted_threshold = choose_threshold(y_val, weighted, precision_floor)
    rows = {
        "no_handling": _row(y_val, plain, THRESHOLD),
        "class_weight": _row(y_val, weighted, THRESHOLD),
        "class_weight_tuned": _row(y_val, weighted, weighted_threshold),
        "no_handling_tuned": _row(y_val, plain, plain_threshold),  # reference: threshold alone
    }
    return Comparison(
        table=pd.DataFrame.from_dict(rows, orient="index"),
        threshold=weighted_threshold,
        scan=scan_thresholds(y_val, weighted),
    )


def _validation_probabilities(class_weight: str | None, train, val) -> np.ndarray:
    model = build_baseline(class_weight).fit(train, train[TARGET])
    return model.predict_proba(val)[:, 1]


def _row(y_val, probabilities, threshold: float | None) -> dict[str, float]:
    if threshold is None:  # no threshold reaches the floor: leave the row empty, never invent one
        return {"threshold": np.nan, **dict.fromkeys(TABLE_METRICS, np.nan)}
    metrics = compute_metrics(y_val, probabilities, threshold)
    return {"threshold": threshold, **{name: metrics[name] for name in TABLE_METRICS}}


def run(
    split_dir: Path = SPLIT_DIR,
    figure_path: Path = FIGURE_PATH,
    threshold_path: Path = THRESHOLD_PATH,
    precision_floor: float = PRECISION_FLOOR,
) -> None:
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    comparison = compare_handling(train, val, precision_floor)
    print(f"Validation metrics (precision floor {precision_floor}):")
    print(comparison.table.round(3).to_string())

    save_threshold_curve(comparison.scan, comparison.threshold, figure_path, "Logistic regression")
    print(f"\nThreshold curve saved in {figure_path}")
    if comparison.threshold is None:
        print(f"No threshold reaches a precision of {precision_floor}: nothing saved.")
        return
    save_threshold(comparison.threshold, precision_floor, CHOSEN_MODEL, threshold_path)
    print(f"Threshold {comparison.threshold} saved in {threshold_path}")


if __name__ == "__main__":
    run()
