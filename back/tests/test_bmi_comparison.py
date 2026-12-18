"""T39: the four ways of handling a blank BMI, and the rule that picks one."""

import mlflow
import numpy as np
import pytest

from ictus.models.bmi_comparison import (
    BMI_EXPERIMENT,
    VARIANTS,
    choose,
    compare,
    log_variants,
    paired_gain,
    run,
)
from ictus.split import Split, save_split
from tests.conftest import imbalanced_patients

CONSISTENT = [0.03, 0.02, 0.04, 0.02, 0.03]
UP_AND_DOWN = [0.06, -0.04, 0.05, -0.03, 0.01]
NO_GAIN = [0.0] * 5


def folds(knn_gain=NO_GAIN, flag_gain=NO_GAIN):
    """Per-fold AUC-PR of the four variants, built from the two effects under test."""
    base = np.array([0.20, 0.25, 0.18, 0.22, 0.24])  # D: median, no flag
    knn, flag = np.array(knn_gain), np.array(flag_gain)
    return {"A": base + flag, "B": base + knn + flag, "C": base + knn, "D": base}


def test_the_four_variants_cross_both_filling_methods_with_the_flag():
    assert VARIANTS == {
        "A": ("median", True),
        "B": ("knn", True),
        "C": ("knn", False),
        "D": ("median", False),
    }


def test_paired_gain_is_taken_fold_by_fold():
    mean, std = paired_gain([0.3, 0.2], [0.2, 0.2])

    assert (mean, std) == (pytest.approx(0.05), pytest.approx(0.05))


@pytest.mark.parametrize(
    "knn_gain, imputer", [(CONSISTENT, "knn"), (UP_AND_DOWN, "median"), (NO_GAIN, "median")]
)
def test_knn_replaces_the_median_only_with_a_consistent_gain(knn_gain, imputer):
    assert choose(folds(knn_gain=knn_gain)) == (imputer, False)


@pytest.mark.parametrize(
    "flag_gain, kept", [(CONSISTENT, True), (UP_AND_DOWN, False), (NO_GAIN, False)]
)
def test_the_flag_is_kept_only_with_a_consistent_gain(flag_gain, kept):
    assert choose(folds(flag_gain=flag_gain)) == ("median", kept)


def test_the_flag_is_judged_with_the_filling_method_that_won():
    # the flag helps with KNN only: A - D is zero, B - C is a steady gain
    scores = folds(knn_gain=CONSISTENT)
    scores["B"] = scores["B"] + np.array(CONSISTENT)

    assert choose(scores) == ("knn", True)


def test_compare_scores_every_variant_on_the_same_five_folds():
    table, fold_scores = compare(imbalanced_patients(1))

    assert list(table.index) == list(VARIANTS)
    assert {"cv_auc_pr", "cv_auc_pr_std", "cv_recall_at_p015"} <= set(table.columns)
    for name in VARIANTS:
        assert len(fold_scores[name]) == 5
        assert np.mean(fold_scores[name]) == pytest.approx(table.loc[name, "cv_auc_pr"])


def test_run_reads_the_train_split_only(tmp_path, capsys):
    empty = imbalanced_patients(0).head(0)
    save_split(Split(imbalanced_patients(1), empty, empty, empty), tmp_path)
    (tmp_path / "val.csv").unlink()
    (tmp_path / "test.csv").unlink()

    run(split_dir=tmp_path)

    assert "Chosen:" in capsys.readouterr().out


def test_log_without_a_tracking_server_is_refused_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    with pytest.raises(SystemExit, match="MLFLOW_TRACKING_URI"):
        run(split_dir=tmp_path, log=True)  # no train.csv there: it must stop before reading


def test_each_variant_is_logged_with_its_tags_and_a_loadable_package(tmp_path):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    experiment = mlflow.create_experiment(
        BMI_EXPERIMENT, artifact_location=(tmp_path / "art").as_uri()
    )
    train = imbalanced_patients(1)

    run_ids = log_variants(train, data_version="test")

    assert list(run_ids) == list(VARIANTS)
    for name, run_id in run_ids.items():
        logged = mlflow.get_run(run_id)
        imputer, flag = VARIANTS[name]
        assert logged.info.experiment_id == experiment
        assert logged.data.tags["imputer"] == imputer
        assert logged.data.tags["bmi_flag"] == ("yes" if flag else "no")
        assert logged.data.tags["evaluation"] == "cv_train"
        assert "cv_auc_pr" in logged.data.metrics

        package = mlflow.pyfunc.load_model(f"runs:/{run_id}/model_package")
        blank_bmi = train[train["bmi"].isna()].head(3)
        assert package.predict(blank_bmi)["probability"].between(0, 1).all()
