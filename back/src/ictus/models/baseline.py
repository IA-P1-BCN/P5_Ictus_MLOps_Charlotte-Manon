"""Logistic regression baseline (T10), the bar the neural network must beat.

Run `uv run python -m ictus.models.baseline` from `back/`: it fits on train, scores on
validation and saves the confusion matrix. The test split is never read.
The threshold stays at 0.5 here; it is tuned on validation in T14.
"""

from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score
from sklearn.pipeline import Pipeline

from ictus.config import FIGURES_DIR, SPLIT_DIR
from ictus.evaluate import save_confusion_matrix
from ictus.preprocessing import build_preprocessor
from ictus.split import SEED, TARGET, load_part
from ictus.tracking import compute_metrics

THRESHOLD = 0.5
MAX_ITER = 1_000
FIGURE_PATH = FIGURES_DIR / "baseline_confusion_matrix.png"


def build_baseline(
    class_weight: str | None = "balanced",
    bmi_imputer: Literal["median", "knn"] = "median",
    bmi_flag: bool = True,
) -> Pipeline:
    """Unfitted preprocessor + logistic regression, on the raw patient fields."""
    model = LogisticRegression(class_weight=class_weight, max_iter=MAX_ITER, random_state=SEED)
    return Pipeline([("preprocess", build_preprocessor(bmi_imputer, bmi_flag)), ("model", model)])


def evaluate_baselines(train: pd.DataFrame, val: pd.DataFrame) -> pd.DataFrame:
    """Validation metrics of the baseline, next to the two references it is read against."""
    rows = {"always_no": _metrics(train, val, np.zeros(len(train)), np.zeros(len(val)))}
    for name, class_weight in [("logreg_unweighted", None), ("logreg_balanced", "balanced")]:
        model = build_baseline(class_weight).fit(train, train[TARGET])
        rows[name] = score(model, train, val)
    return pd.DataFrame.from_dict(rows, orient="index")


def score(model: Pipeline, train: pd.DataFrame, val: pd.DataFrame) -> dict[str, float]:
    """Shared metrics of a fitted model on validation, at the default threshold."""
    return _metrics(train, val, _probabilities(model, train), _probabilities(model, val))


def _probabilities(model: Pipeline, patients: pd.DataFrame) -> np.ndarray:
    return model.predict_proba(patients)[:, 1]


def _metrics(train, val, p_train, p_val) -> dict[str, float]:
    metrics = compute_metrics(val[TARGET], p_val, THRESHOLD)
    train_recall = recall_score(train[TARGET], p_train >= THRESHOLD, zero_division=0)
    metrics["train_val_gap"] = float(train_recall - metrics["val_recall"])
    return metrics


def run(split_dir: Path = SPLIT_DIR, figure_path: Path = FIGURE_PATH) -> None:
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    print(f"Validation metrics at threshold {THRESHOLD}:")
    print(evaluate_baselines(train, val).round(3).to_string())

    model = build_baseline().fit(train, train[TARGET])
    predicted = _probabilities(model, val) >= THRESHOLD
    matrix = save_confusion_matrix(
        val[TARGET], predicted, figure_path, title="Logistic regression, validation"
    )
    print(f"\nConfusion matrix (rows: actual, columns: predicted):\n{matrix}")
    print(f"Saved in {figure_path}")


if __name__ == "__main__":
    run()
