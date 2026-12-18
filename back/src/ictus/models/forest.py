"""Random Forest (T11), the non-linear comparison point of the logistic regression baseline.

Run `uv run python -m ictus.models.forest` from `back/`: it fits on train, prints both models side
by side on validation and saves the forest's confusion matrix. The test split is never read.
The threshold stays at 0.5, as in T10. No tuning here: that is T22.
"""

from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from ictus.config import FIGURES_DIR, SPLIT_DIR
from ictus.evaluate import save_confusion_matrix
from ictus.models.baseline import THRESHOLD, build_baseline, score
from ictus.preprocessing import build_preprocessor
from ictus.split import SEED, TARGET, load_part

N_TREES = 500
MIN_SAMPLES_LEAF = 20  # fixed before the first run, not searched: stops one-patient leaves
FIGURE_PATH = FIGURES_DIR / "forest_confusion_matrix.png"


def build_forest(min_samples_leaf: int = MIN_SAMPLES_LEAF) -> Pipeline:
    """Unfitted preprocessor + class-weighted Random Forest, on the raw patient fields."""
    model = RandomForestClassifier(
        n_estimators=N_TREES,
        min_samples_leaf=min_samples_leaf,
        class_weight="balanced",
        random_state=SEED,
    )
    return Pipeline([("preprocess", build_preprocessor()), ("model", model)])


def compare_with_baseline(train: pd.DataFrame, val: pd.DataFrame) -> pd.DataFrame:
    """Validation metrics of the logistic regression and of the forest, one row each.

    `forest_full_depth` is scikit-learn's default leaf size, kept to show how it memorises train.
    """
    models = {
        "logreg_balanced": build_baseline(),
        "forest_full_depth": build_forest(min_samples_leaf=1),
        "forest_balanced": build_forest(),
    }
    rows = {
        name: score(model.fit(train, train[TARGET]), train, val) for name, model in models.items()
    }
    return pd.DataFrame.from_dict(rows, orient="index")


def run(split_dir: Path = SPLIT_DIR, figure_path: Path = FIGURE_PATH) -> None:
    train, val = load_part("train", split_dir), load_part("val", split_dir)
    print(f"Validation metrics at threshold {THRESHOLD}:")
    print(compare_with_baseline(train, val).round(3).to_string())

    model = build_forest().fit(train, train[TARGET])
    predicted = model.predict_proba(val)[:, 1] >= THRESHOLD
    matrix = save_confusion_matrix(
        val[TARGET], predicted, figure_path, title="Random Forest, validation"
    )
    print(f"\nConfusion matrix (rows: actual, columns: predicted):\n{matrix}")
    print(f"Saved in {figure_path}")


if __name__ == "__main__":
    run()
