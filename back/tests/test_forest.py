"""T11: the Random Forest, compared with the logistic regression on validation only."""

import pandas as pd
import pytest

from ictus.models.forest import build_forest, compare_with_baseline, run
from ictus.preprocessing import build_preprocessor
from ictus.split import Split, save_split
from ictus.tracking import METRIC_NAMES
from tests.conftest import imbalanced_patients


@pytest.fixture(scope="module")
def results() -> pd.DataFrame:
    return compare_with_baseline(imbalanced_patients(1), imbalanced_patients(2))


def test_the_models_are_compared_row_by_row_on_the_shared_metrics(results):
    assert list(results.index) == ["logreg_balanced", "forest_full_depth", "forest_balanced"]
    assert list(results.columns) == list(METRIC_NAMES)


def test_the_full_depth_forest_shows_its_overfitting(results):
    assert results.loc["forest_full_depth", "train_val_gap"] > 0.05


def test_the_forest_uses_the_shared_preprocessor_and_class_weight():
    model = build_forest()

    assert repr(model[0]) == repr(build_preprocessor())
    assert model[-1].class_weight == "balanced"


def test_the_same_seed_gives_the_same_metrics(results):
    again = compare_with_baseline(imbalanced_patients(1), imbalanced_patients(2))

    pd.testing.assert_frame_equal(again, results)


def test_run_needs_no_test_split_and_saves_the_confusion_matrix(tmp_path):
    splits = tmp_path / "splits"
    empty = imbalanced_patients(0).head(0)
    save_split(Split(imbalanced_patients(1), imbalanced_patients(2), empty, empty), splits)
    (splits / "test.csv").unlink()
    figure = tmp_path / "figures" / "confusion.png"

    run(split_dir=splits, figure_path=figure)

    assert figure.stat().st_size > 0
