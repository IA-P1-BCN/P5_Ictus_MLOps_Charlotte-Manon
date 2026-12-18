"""T19: the three Keras validation runs (base, class weight, Dropout + L2)."""

import mlflow
import pytest

from ictus.evaluate import save_training_curves
from ictus.models.keras_nn import KerasConfig
from ictus.models.keras_runs import VARIANTS, fit_all, log_variants, run
from ictus.models.runs import ALREADY_LOGGED, LOGGED, NO_THRESHOLD
from ictus.threshold import choose_threshold
from ictus.tracking import METRIC_NAMES, TEST_METRIC_NAMES
from tests.conftest import imbalanced_patients

REACHABLE_FLOOR = 0.05  # below the stroke rate of the synthetic table: some threshold reaches it
UNREACHABLE_FLOOR = 1.01  # precision cannot exceed 1
# Same variants as the real ones, but tiny and short so the tests stay fast.
TINY = {
    name: KerasConfig(**{**config.__dict__, "units": (8, 4), "epochs": 3})
    for name, config in VARIANTS.items()
}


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
    return fit_all(train, val, REACHABLE_FLOOR, TINY)


def test_the_three_variants_change_one_thing_at_a_time():
    assert list(VARIANTS) == ["keras-base", "keras-class-weight", "keras-dropout-l2"]
    base, weighted, regularised = VARIANTS.values()
    assert (base.dropout, base.l2, base.class_weight) == (0.0, 0.0, False)
    assert (weighted.dropout, weighted.l2, weighted.class_weight) == (0.0, 0.0, True)
    assert regularised.dropout > 0 and regularised.l2 > 0 and not regularised.class_weight


def test_every_variant_logs_a_run_with_the_same_metric_names_as_lr_and_rf(
    tracking, train, val, fitted
):
    outcomes = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    assert list(outcomes) == list(VARIANTS)
    assert {o.status for o in outcomes.values()} == {LOGGED}
    for name, outcome in outcomes.items():
        logged = mlflow.get_run(outcome.run_id)
        assert logged.info.run_name == name
        assert set(logged.data.metrics) == set(METRIC_NAMES)  # includes train_val_gap


def test_each_run_records_its_hyperparameters_seed_and_own_threshold(tracking, train, val, fitted):
    outcomes = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    for name, outcome in outcomes.items():
        params = mlflow.get_run(outcome.run_id).data.params
        expected = choose_threshold(val["stroke"], fitted[name].p_val, REACHABLE_FLOOR)
        assert float(params["threshold"]) == expected
        assert params["class_weight"] == str(VARIANTS[name].class_weight)
        assert params["dropout"] == str(VARIANTS[name].dropout)
        assert params["seed"] == "42"
        assert params["model"] == "keras"


def test_the_logged_package_is_a_keras_package_with_the_runs_threshold(
    tracking, train, val, fitted
):
    outcomes = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    for name, outcome in outcomes.items():
        logged = float(mlflow.get_run(outcome.run_id).data.params["threshold"])
        package = mlflow.pyfunc.load_model(f"runs:/{outcome.run_id}/model_package")
        prediction = package.predict(val.drop(columns="stroke").head(3))
        assert prediction["threshold"].eq(logged).all(), name
        assert prediction["probability"].between(0, 1).all()


def test_no_test_metric_is_logged(tracking, train, val, fitted):
    outcomes = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    for outcome in outcomes.values():
        assert not set(TEST_METRIC_NAMES) & set(mlflow.get_run(outcome.run_id).data.metrics)


def test_a_variant_without_a_reachable_threshold_logs_no_run(tracking, train, val):
    unreachable = fit_all(train, val, UNREACHABLE_FLOOR, TINY)

    outcomes = log_variants(unreachable, train, val, "test", UNREACHABLE_FLOOR)

    assert {o.status for o in outcomes.values()} == {NO_THRESHOLD}
    assert mlflow.search_runs(experiment_names=["ictus"]).empty


def test_logging_twice_does_not_duplicate_the_runs(tracking, train, val, fitted):
    first = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    second = log_variants(fitted, train, val, "test", REACHABLE_FLOOR)

    assert {o.status for o in second.values()} == {ALREADY_LOGGED}
    assert {n: o.run_id for n, o in second.items()} == {n: o.run_id for n, o in first.items()}
    assert len(mlflow.search_runs(experiment_names=["ictus"])) == len(VARIANTS)


def test_log_without_a_tracking_server_is_refused_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    with pytest.raises(SystemExit, match="MLFLOW_TRACKING_URI"):
        run(split_dir=tmp_path, log=True)  # no split there: it must stop before reading


def test_each_fitted_variant_keeps_its_training_history(fitted):
    for result in fitted.values():
        assert {"loss", "val_loss", "auc_pr", "val_auc_pr"} <= set(result.history)


def test_training_curves_figure_is_written(fitted, tmp_path):
    path = tmp_path / "figures" / "curves.png"

    save_training_curves({name: r.history for name, r in fitted.items()}, path)

    assert path.stat().st_size > 0
