"""T19: the logistic regression and Random Forest validation runs."""

import mlflow
import pytest

from ictus.models import runs as runs_module
from ictus.models.runs import (
    ALREADY_LOGGED,
    LOGGED,
    MODELS,
    NO_THRESHOLD,
    RUN_NAMES,
    fit_all,
    log_validation_runs,
    run,
)
from ictus.split import Split, save_split
from ictus.threshold import choose_threshold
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


@pytest.fixture(scope="module")
def fitted(train, val):
    return fit_all(train, val, REACHABLE_FLOOR)


def test_there_are_two_models_with_a_descriptive_run_name_each():
    assert list(MODELS) == ["logreg", "rf"]
    assert RUN_NAMES == {"logreg": "logistic-regression-balanced", "rf": "random-forest-balanced"}


def test_every_model_logs_a_run_with_the_same_metric_names(tracking, train, val, fitted):
    outcomes = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    assert list(outcomes) == list(MODELS)
    assert {o.status for o in outcomes.values()} == {LOGGED}
    logged = {name: mlflow.get_run(o.run_id) for name, o in outcomes.items()}
    names = {name: set(r.data.metrics) for name, r in logged.items()}
    assert names["logreg"] == names["rf"] == set(METRIC_NAMES)
    assert logged["rf"].info.run_name == "random-forest-balanced"


def test_each_run_uses_the_threshold_chosen_on_validation_for_its_own_model(
    tracking, train, val, fitted
):
    outcomes = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    for name, outcome in outcomes.items():
        expected = choose_threshold(val["stroke"], fitted[name].p_val, REACHABLE_FLOOR)
        assert float(mlflow.get_run(outcome.run_id).data.params["threshold"]) == expected


def test_the_package_carries_the_runs_own_threshold(tracking, train, val, fitted):
    outcomes = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    for name, outcome in outcomes.items():
        logged = float(mlflow.get_run(outcome.run_id).data.params["threshold"])
        package = mlflow.pyfunc.load_model(f"runs:/{outcome.run_id}/model_package")
        prediction = package.predict(val.drop(columns="stroke").head(3))
        assert prediction["threshold"].eq(logged).all(), name
        assert prediction["probability"].between(0, 1).all()


def test_no_test_metric_is_logged(tracking, train, val, fitted):
    outcomes = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    for outcome in outcomes.values():
        assert not set(TEST_METRIC_NAMES) & set(mlflow.get_run(outcome.run_id).data.metrics)


def test_a_model_without_a_reachable_threshold_logs_no_run(tracking, train, val):
    unreachable = fit_all(train, val, UNREACHABLE_FLOOR)

    outcomes = log_validation_runs(unreachable, train, val, "test", UNREACHABLE_FLOOR)

    assert {o.status for o in outcomes.values()} == {NO_THRESHOLD}
    assert {o.run_id for o in outcomes.values()} == {None}
    assert mlflow.search_runs(experiment_names=["ictus"]).empty


def test_logging_twice_does_not_duplicate_the_runs(tracking, train, val, fitted):
    first = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    second = log_validation_runs(fitted, train, val, "test", REACHABLE_FLOOR)

    assert {o.status for o in second.values()} == {ALREADY_LOGGED}
    assert {n: o.run_id for n, o in second.items()} == {n: o.run_id for n, o in first.items()}
    assert len(mlflow.search_runs(experiment_names=["ictus"])) == len(MODELS)


def test_each_model_is_fitted_once_even_when_logging(tracking, train, val, tmp_path, monkeypatch):
    empty = train.head(0)
    save_split(Split(train, val, empty, empty), tmp_path)
    calls = []
    original = runs_module.fit_and_choose
    monkeypatch.setattr(
        runs_module, "fit_and_choose", lambda *args, **kwargs: calls.append(1) or original(*args)
    )
    monkeypatch.chdir(tmp_path)  # nothing may be written next to the code

    run(split_dir=tmp_path, log=True)

    assert len(calls) == len(MODELS)


def test_log_without_a_tracking_server_is_refused_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    with pytest.raises(SystemExit, match="MLFLOW_TRACKING_URI"):
        run(split_dir=tmp_path, log=True)  # no split there: it must stop before reading
