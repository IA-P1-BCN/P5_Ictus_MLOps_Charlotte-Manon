"""T14: the decision threshold is chosen on validation probabilities, under a precision floor."""

import json

import numpy as np
import pytest

from ictus.threshold import (
    PRECISION_FLOOR,
    THRESHOLDS,
    choose_threshold,
    save_threshold,
    scan_thresholds,
)

Y_TRUE = np.array([0, 0, 0, 0, 1, 1])
PROBA = np.array([0.1, 0.2, 0.3, 0.6, 0.5, 0.9])


def test_scan_covers_0_01_to_0_99():
    scan = scan_thresholds(Y_TRUE, PROBA)

    assert list(scan.columns) == ["threshold", "recall", "precision"]
    assert scan["threshold"].iloc[0] == 0.01
    assert scan["threshold"].iloc[-1] == 0.99
    assert len(scan) == len(THRESHOLDS) == 99


def test_scan_gives_the_recall_and_precision_of_each_threshold():
    scan = scan_thresholds(Y_TRUE, PROBA).set_index("threshold")

    # at 0.5 the model flags 0.6, 0.5 and 0.9: both strokes, plus one healthy patient
    assert scan.loc[0.5, "recall"] == 1.0
    assert scan.loc[0.5, "precision"] == pytest.approx(2 / 3)
    # at 0.95 it flags nobody: no recall, and precision falls back to 0 (not a division error)
    assert scan.loc[0.95, "recall"] == 0.0
    assert scan.loc[0.95, "precision"] == 0.0


def test_chooses_the_highest_recall_then_the_highest_precision():
    # recall is 1 for every threshold up to 0.5; precision is best (2/3) from 0.46 to 0.5
    assert choose_threshold(Y_TRUE, PROBA) == 0.5


def test_the_precision_floor_limits_the_choice():
    # a floor of 0.9 only lets through the thresholds that flag the 0.9 patient alone
    assert choose_threshold(Y_TRUE, PROBA, precision_floor=0.9) == 0.9


def test_returns_none_instead_of_lowering_the_floor():
    y_true, proba = np.array([1, 0]), np.array([0.1, 0.9])  # the model ranks the stroke last

    assert choose_threshold(y_true, proba, precision_floor=0.6) is None


def test_default_floor_is_the_provisional_015():
    assert PRECISION_FLOOR == 0.15


def test_save_threshold_writes_the_value_with_its_context(tmp_path):
    path = save_threshold(0.37, PRECISION_FLOOR, "logreg_balanced", tmp_path / "models" / "t.json")

    assert json.loads(path.read_text()) == {
        "threshold": 0.37,
        "precision_floor": 0.15,
        "selected_on": "validation",
        "model": "logreg_balanced",
    }


def test_save_threshold_stores_a_plain_float(tmp_path):
    path = save_threshold(np.float64(0.5), PRECISION_FLOOR, "m", tmp_path / "t.json")

    assert json.loads(path.read_text())["threshold"] == 0.5
