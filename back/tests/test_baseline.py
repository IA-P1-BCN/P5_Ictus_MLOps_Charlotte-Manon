"""T10: the logistic regression baseline, scored on validation only."""

import numpy as np
import pandas as pd
import pytest

from ictus.models.baseline import build_baseline, evaluate_baselines, run
from ictus.split import Split, save_split
from tests.conftest import make_patients

SHARED_METRICS = [
    "val_recall",
    "val_precision",
    "val_f1",
    "val_auc_roc",
    "val_auc_pr",
    "train_val_gap",
]


def imbalanced_patients(seed: int) -> pd.DataFrame:
    """About 8 % strokes, more likely with age, so that there is something to learn."""
    patients = make_patients(n=1_000, seed=seed)
    risk = 0.25 * (patients["age"] / patients["age"].max()) ** 3
    patients["stroke"] = (np.random.default_rng(seed).random(len(patients)) < risk).astype(int)
    return patients


@pytest.fixture(scope="module")
def results() -> pd.DataFrame:
    return evaluate_baselines(imbalanced_patients(1), imbalanced_patients(2))


def test_reports_the_shared_metrics_for_the_three_models(results):
    assert list(results.index) == ["always_no", "logreg_unweighted", "logreg_balanced"]
    assert list(results.columns) == SHARED_METRICS


def test_baseline_catches_strokes_that_always_no_misses(results):
    assert results.loc["always_no", "val_recall"] == 0
    assert results.loc["logreg_balanced", "val_recall"] > 0.4


def test_class_weight_raises_recall(results):
    balanced, unweighted = results.loc["logreg_balanced"], results.loc["logreg_unweighted"]
    assert balanced["val_recall"] > unweighted["val_recall"]


def test_default_baseline_is_class_weighted():
    assert build_baseline()[-1].class_weight == "balanced"


def test_run_needs_no_test_split_and_saves_the_confusion_matrix(tmp_path):
    splits = tmp_path / "splits"
    empty = imbalanced_patients(0).head(0)
    save_split(Split(imbalanced_patients(1), imbalanced_patients(2), empty, empty), splits)
    (splits / "test.csv").unlink()
    figure = tmp_path / "figures" / "confusion.png"

    run(split_dir=splits, figure_path=figure)

    assert figure.stat().st_size > 0


@pytest.mark.parametrize("bmi_imputer, bmi_flag", [("knn", True), ("median", False)])
def test_baseline_takes_the_preprocessor_options(bmi_imputer, bmi_flag):
    patients = imbalanced_patients(1)

    model = build_baseline(bmi_imputer=bmi_imputer, bmi_flag=bmi_flag)
    model.fit(patients, patients["stroke"])

    preprocessor = model[0]
    assert preprocessor.named_steps["impute"].strategy == bmi_imputer
    assert ("bmi_missing" in preprocessor.get_feature_names_out()) is bmi_flag
