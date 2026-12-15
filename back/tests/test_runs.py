"""T19: the logistic regression and Random Forest validation runs."""

import mlflow
import pytest

from ictus.models.runs import MODELS, fit_and_choose, log_validation_runs, run
from ictus.tracking import METRIC_NAMES, TEST_METRIC_NAMES
from tests.conftest import imbalanced_patients

REACHABLE_FLOOR = 0.05  # below the stroke rate of the synthetic table: some threshold reaches it
UNREACHABLE_FLOOR = 1.01  # precision cannot exceed 1


@pytest.fixture
def tracking(tmp_path):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment("ictus", artifact_location=(tmp_path / "art").as_uri())


@pytest.fixture(scope="module")
def train():
    return imbalanced_patients(1)


@pytest.fixture(scope="module")
def val():
    return imbalanced_patients(2)


def test_there_are_two_models_named_after_the_run_naming_scheme():
    assert list(MODELS) == ["logreg", "rf"]


def test_every_model_logs_a_run_with_the_same_metric_names(tracking, train, val):
    run_ids = log_validation_runs(train, val, "test", REACHABLE_FLOOR)

    assert list(run_ids) == list(MODELS)
    names = {name: set(mlflow.get_run(run_id).data.metrics) for name, run_id in run_ids.items()}
    assert names["logreg"] == names["rf"] == set(METRIC_NAMES)
    assert mlflow.get_run(run_ids["rf"]).info.run_name == "random-forest-balanced"


def test_each_run_uses_the_threshold_chosen_on_validation_for_its_own_model(tracking, train, val):
    run_ids = log_validation_runs(train, val, "test", REACHABLE_FLOOR)

    for name, (build, _) in MODELS.items():
        *_, expected = fit_and_choose(build, train, val, REACHABLE_FLOOR)
        logged = mlflow.get_run(run_ids[name]).data.params
        assert float(logged["threshold"]) == expected


def test_the_package_carries_the_runs_own_threshold(tracking, train, val):
    run_ids = log_validation_runs(train, val, "test", REACHABLE_FLOOR)

    for name, run_id in run_ids.items():
        logged = float(mlflow.get_run(run_id).data.params["threshold"])
        package = mlflow.pyfunc.load_model(f"runs:/{run_id}/model_package")
        prediction = package.predict(val.drop(columns="stroke").head(3))
        assert prediction["threshold"].eq(logged).all(), name
        assert prediction["probability"].between(0, 1).all()


def test_no_test_metric_is_logged(tracking, train, val):
    run_ids = log_validation_runs(train, val, "test", REACHABLE_FLOOR)

    for run_id in run_ids.values():
        assert not set(TEST_METRIC_NAMES) & set(mlflow.get_run(run_id).data.metrics)


def test_a_model_without_a_reachable_threshold_logs_no_run(tracking, train, val):
    run_ids = log_validation_runs(train, val, "test", UNREACHABLE_FLOOR)

    assert run_ids == {"logreg": None, "rf": None}
    assert mlflow.search_runs(experiment_names=["ictus"]).empty


def test_log_without_a_tracking_server_is_refused_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    with pytest.raises(SystemExit, match="MLFLOW_TRACKING_URI"):
        run(split_dir=tmp_path, log=True)  # no split there: it must stop before reading
