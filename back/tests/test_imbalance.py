"""T14: no handling vs class_weight vs class_weight + tuned threshold, on validation only."""

import json

import pytest

from ictus.models.baseline import build_baseline
from ictus.models.imbalance import compare_handling, run
from ictus.packaging import save_package
from ictus.split import Split, save_split
from ictus.threshold import PRECISION_FLOOR
from tests.conftest import imbalanced_patients


@pytest.fixture(scope="module")
def comparison():
    return compare_handling(imbalanced_patients(1), imbalanced_patients(2))


def test_table_has_one_row_per_handling_and_the_shared_metrics(comparison):
    assert list(comparison.table.index) == [
        "no_handling",
        "class_weight",
        "class_weight_tuned",
        "no_handling_tuned",
    ]
    assert list(comparison.table.columns) == [
        "threshold",
        "val_recall",
        "val_precision",
        "val_f1",
        "val_auc_pr",
    ]


def test_class_weight_raises_recall_at_the_default_threshold(comparison):
    table = comparison.table
    assert table.loc["class_weight", "val_recall"] > table.loc["no_handling", "val_recall"]
    assert table.loc["no_handling", "threshold"] == table.loc["class_weight", "threshold"] == 0.5


def test_the_tuned_threshold_respects_the_precision_floor(comparison):
    tuned = comparison.table.loc["class_weight_tuned"]

    assert tuned["threshold"] == comparison.threshold
    assert 0 < comparison.threshold < 1
    assert tuned["val_precision"] >= PRECISION_FLOOR


def test_the_scan_is_the_class_weighted_models(comparison):
    row = comparison.scan.set_index("threshold").loc[comparison.threshold]

    assert row["recall"] == pytest.approx(comparison.table.loc["class_weight_tuned", "val_recall"])


def test_an_unreachable_floor_leaves_the_tuned_rows_empty():
    result = compare_handling(imbalanced_patients(1), imbalanced_patients(2), precision_floor=1.1)

    assert result.threshold is None
    assert result.table.loc["class_weight_tuned"].isna().all()
    assert not result.table.loc["class_weight"].isna().any()


def _splits_without_test(tmp_path):
    splits = tmp_path / "splits"
    empty = imbalanced_patients(0).head(0)
    save_split(Split(imbalanced_patients(1), imbalanced_patients(2), empty, empty), splits)
    (splits / "test.csv").unlink()  # run() must work without the test split existing
    return splits


def test_run_saves_the_threshold_and_the_curve_without_reading_test(tmp_path):
    figure, saved = tmp_path / "figures" / "curve.png", tmp_path / "models" / "threshold.json"

    run(_splits_without_test(tmp_path), figure, saved)

    record = json.loads(saved.read_text())
    assert record["selected_on"] == "validation"
    assert record["model"] == "logreg_balanced"
    assert 0 < record["threshold"] < 1
    assert figure.stat().st_size > 0


def test_run_saves_no_threshold_when_the_floor_is_unreachable(tmp_path, capsys):
    saved = tmp_path / "models" / "threshold.json"

    run(_splits_without_test(tmp_path), tmp_path / "curve.png", saved, precision_floor=1.1)

    assert not saved.exists()
    assert "nothing saved" in capsys.readouterr().out


def test_the_saved_threshold_reaches_the_package_config(tmp_path):
    saved = tmp_path / "threshold.json"
    run(_splits_without_test(tmp_path), tmp_path / "curve.png", saved)
    threshold = json.loads(saved.read_text())["threshold"]
    train = imbalanced_patients(1)
    pipeline = build_baseline("balanced").fit(train, train["stroke"])

    package = save_package(pipeline[:-1], pipeline[-1], threshold, "logreg-1", tmp_path / "pkg")

    config = json.loads((package / "artifacts" / "config.json").read_text())
    assert config["threshold"] == threshold
