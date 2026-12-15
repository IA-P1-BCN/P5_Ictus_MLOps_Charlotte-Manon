"""T12: 5-fold stratified cross-validation of the two baselines."""

import mlflow
import pytest

from ictus.models import cross_validation as cv
from ictus.models.cross_validation import (
    MODELS,
    RUN_PREFIX,
    CvResult,
    cross_validate_models,
    log_cv_runs,
    noisy_models,
    run,
)
from ictus.models.forest import build_forest
from ictus.split import Split, save_split
from ictus.tracking import CV_METRIC_NAMES, StaleRunError
from tests.conftest import imbalanced_patients


@pytest.fixture(autouse=True)
def _light_forest(monkeypatch):
    """Twenty trees instead of 500: the tests check the plumbing, not the forest."""

    def small_forest():
        return build_forest().set_params(model__n_estimators=20)

    models = {
        **MODELS,
        "random-forest-balanced": (small_forest, MODELS["random-forest-balanced"][1]),
    }
    monkeypatch.setattr(cv, "MODELS", models)


@pytest.fixture
def tracking(tmp_path):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment("ictus", artifact_location=(tmp_path / "art").as_uri())


@pytest.fixture(scope="module")
def train():
    return imbalanced_patients(1)


def test_both_baselines_are_cross_validated():
    assert list(MODELS) == ["logistic-regression-balanced", "random-forest-balanced"]


def test_each_model_reports_the_mean_and_the_standard_deviation_over_the_folds(train):
    results = cross_validate_models(train)

    for result in results.values():
        assert set(result.metrics) == set(CV_METRIC_NAMES)
        assert result.run_id is None
        assert result.metrics["cv_recall_std"] >= 0
        assert result.metrics["cv_auc_pr_std"] >= 0


def test_run_reads_the_train_split_only(tmp_path, capsys, train):
    empty = train.head(0)
    save_split(Split(train, empty, empty, empty), tmp_path)
    (tmp_path / "val.csv").unlink()
    (tmp_path / "test.csv").unlink()

    run(split_dir=tmp_path)

    out = capsys.readouterr().out
    assert "cv_recall_std" in out
    assert "logistic-regression-balanced" in out


def test_each_model_is_logged_as_a_cv_run_with_a_loadable_package(tracking, train):
    results = log_cv_runs(train, data_version="test")

    assert list(results) == list(MODELS)
    for name, result in results.items():
        logged = mlflow.get_run(result.run_id)
        assert logged.info.run_name == RUN_PREFIX + name
        assert logged.data.tags["evaluation"] == "cv_train"
        assert set(CV_METRIC_NAMES) <= set(logged.data.metrics)
        assert not result.reused
        package = mlflow.pyfunc.load_model(f"runs:/{result.run_id}/model_package")
        assert package.predict(train.head(3))["probability"].between(0, 1).all()


def test_logging_twice_does_not_duplicate_the_runs(tracking, train):
    first = log_cv_runs(train, data_version="test")

    second = log_cv_runs(train, data_version="test")

    assert all(r.reused for r in second.values())
    assert {n: r.run_id for n, r in second.items()} == {n: r.run_id for n, r in first.items()}
    assert second["random-forest-balanced"].metrics == first["random-forest-balanced"].metrics
    assert len(mlflow.search_runs(experiment_names=["ictus"])) == len(MODELS)


def test_a_run_logged_with_another_data_version_is_not_read_back_as_current(tracking, train):
    log_cv_runs(train, data_version="old-split")

    with pytest.raises(StaleRunError, match="data_version: logged old-split, now new-split"):
        log_cv_runs(train, data_version="new-split")

    assert len(mlflow.search_runs(experiment_names=["ictus"])) == len(MODELS)  # nothing added


def test_a_run_logged_with_other_hyperparameters_is_refused(tracking, train, monkeypatch):
    log_cv_runs(train, data_version="test")
    name = "logistic-regression-balanced"
    build, hyperparameters = MODELS[name]
    monkeypatch.setitem(cv.MODELS, name, (build, {**hyperparameters, "class_weight": None}))

    with pytest.raises(StaleRunError, match="class_weight: logged balanced, now None"):
        log_cv_runs(train, data_version="test")


def test_a_stale_run_stops_the_script_with_the_message_before_anything_is_logged(
    tracking, train, tmp_path, monkeypatch
):
    log_cv_runs(train, data_version="old-split")
    monkeypatch.setattr(cv, "data_version_of", lambda split_dir: "new-split")
    save_split(Split(train, train.head(0), train.head(0), train.head(0)), tmp_path)
    monkeypatch.setenv("MLFLOW_TRACKING_URI", mlflow.get_tracking_uri())

    with pytest.raises(SystemExit, match="already exists but was logged with other data"):
        run(split_dir=tmp_path, log=True)


def _result(recall_std: float) -> CvResult:
    return CvResult({"cv_recall_std": recall_std}, None, False)


def test_a_model_with_a_large_recall_spread_is_flagged_as_noisy():
    results = {"stable": _result(0.02), "noisy": _result(0.09), "edge": _result(0.05)}

    assert noisy_models(results) == ["noisy"]  # exactly the tolerance is not flagged


def test_log_without_a_tracking_server_is_refused_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    with pytest.raises(SystemExit, match="MLFLOW_TRACKING_URI"):
        run(split_dir=tmp_path, log=True)  # no split there: it must stop before reading
