"""T22: Optuna tuning of the Keras network, one nested MLflow run per trial."""

import json

import mlflow
import numpy as np
import pytest

optuna = pytest.importorskip("optuna")  # `train` dependency group, not installed in every image

from ictus.models.keras_nn import KerasConfig  # noqa: E402
from ictus.models.runs import ALREADY_LOGGED, LOGGED  # noqa: E402
from ictus.tracking import METRIC_NAMES, TEST_METRIC_NAMES  # noqa: E402
from ictus.tune import (  # noqa: E402
    NO_BEST_TRIAL,
    PARENT_RUN_NAME,
    PruneOnAucPr,
    compare_with_untuned,
    suggest_config,
    tune,
)
from tests.conftest import imbalanced_patients  # noqa: E402

REACHABLE_FLOOR = 0.05  # below the stroke rate of the synthetic table
FAST = KerasConfig(epochs=3, patience=1)  # fixed part of every trial: short, so tests stay fast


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


def children_of(parent_run_id):
    return mlflow.search_runs(
        experiment_names=["ictus"],
        filter_string=f"tags.mlflow.parentRunId = '{parent_run_id}'",
        output_format="list",
    )


def run_tune(train, val, **overrides):
    kwargs = dict(
        data_version="test", n_trials=3, timeout=600, precision_floor=REACHABLE_FLOOR, base=FAST
    )
    return tune(train, val, **{**kwargs, **overrides})


def test_search_space_stays_inside_the_documented_ranges():
    configs = []

    def objective(trial):
        configs.append(suggest_config(trial, FAST))
        return 0.0

    optuna.create_study().optimize(objective, n_trials=40)

    assert {c.units for c in configs} <= {(32, 16), (64, 32), (128, 64)}
    assert all(0.0 <= c.dropout <= 0.5 for c in configs)
    assert all(1e-5 <= c.l2 <= 1e-2 for c in configs)
    assert all(1e-4 <= c.learning_rate <= 1e-2 for c in configs)
    assert {c.class_weight for c in configs} == {True, False}
    assert {c.batch_size for c in configs} == {64}  # fixed, not searched
    assert {c.epochs for c in configs} == {FAST.epochs}  # the fixed part comes from `base`


class StubTrial:
    def __init__(self, prune_at):
        self.prune_at, self.reports = prune_at, []

    def report(self, value, step):
        self.reports.append((step, value))

    def should_prune(self):
        return len(self.reports) > self.prune_at


def test_pruning_callback_reports_validation_auc_pr_at_each_epoch():
    class Model:
        def predict(self, X, verbose=0):
            return np.array([[0.9], [0.8], [0.1], [0.2]])

    trial = StubTrial(prune_at=99)
    callback = PruneOnAucPr(trial, np.zeros((4, 2)), np.array([1, 1, 0, 0]))
    callback.set_model(Model())

    callback.on_epoch_end(0)
    callback.on_epoch_end(1)

    assert trial.reports == [(0, 1.0), (1, 1.0)]  # perfect ranking, one report per epoch


def test_pruning_callback_stops_the_trial_when_optuna_says_so():
    class Model:
        def predict(self, X, verbose=0):
            return np.array([[0.5], [0.5]])

    callback = PruneOnAucPr(StubTrial(prune_at=0), np.zeros((2, 2)), np.array([1, 0]))
    callback.set_model(Model())

    with pytest.raises(optuna.TrialPruned):
        callback.on_epoch_end(0)
    assert callback.pruned_at_epoch == 0


@pytest.fixture(scope="module")
def tuned(train, val, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("tune")
    mlflow.set_tracking_uri(f"sqlite:///{tmp / 'mlflow.db'}")
    mlflow.create_experiment("ictus", artifact_location=(tmp / "art").as_uri())
    outcome = run_tune(train, val)
    return outcome, mlflow.get_run(outcome.run_id), children_of(outcome.run_id)


def test_one_parent_run_with_the_shared_metrics_and_a_package(tuned):
    outcome, parent, _ = tuned
    assert outcome.status == LOGGED
    assert parent.info.run_name == PARENT_RUN_NAME == "keras-optuna"
    assert set(parent.data.metrics) == set(METRIC_NAMES)  # includes train_val_gap
    paths = [f.path for f in mlflow.MlflowClient().list_artifacts(parent.info.run_id)]
    assert "model_package" in paths


def test_every_trial_is_a_nested_run(tuned):
    _, _, children = tuned
    assert len(children) == 3
    for child in children:
        assert child.data.params["units"]  # the trial's own settings
        assert child.data.tags["optuna_state"] in {"complete", "pruned", "no_threshold"}


def test_finished_trials_carry_the_same_metrics_as_every_run(tuned):
    _, _, children = tuned
    done = [c for c in children if c.data.tags["optuna_state"] == "complete"]
    assert done
    for child in done:
        assert set(child.data.metrics) == set(METRIC_NAMES)
        assert not set(TEST_METRIC_NAMES) & set(child.data.metrics)


def test_the_parent_carries_the_best_trial_by_validation_auc_pr(tuned):
    _, parent, children = tuned
    done = [c for c in children if c.data.tags["optuna_state"] == "complete"]
    best = max(done, key=lambda c: c.data.metrics["val_auc_pr"])
    assert parent.data.metrics == best.data.metrics
    assert parent.data.params["units"] == best.data.params["units"]
    assert parent.data.params["threshold"] == best.data.params["threshold"]


def test_search_space_trial_count_and_time_are_recorded(tuned):
    _, parent, _ = tuned
    params = parent.data.params
    assert params["n_trials_requested"] == "3"
    assert int(params["n_trials_complete"]) + int(params["n_trials_pruned"]) <= 3
    assert float(params["elapsed_seconds"]) > 0
    assert params["timeout_seconds"] == "600"
    assert params["objective"] == "val_auc_pr"
    assert params["sampler"] == "TPESampler(seed=42)"
    space = json.loads(params["search_space"])
    assert set(space) == {"units", "dropout", "l2", "learning_rate", "class_weight", "batch_size"}
    csv = mlflow.artifacts.load_text(f"runs:/{parent.info.run_id}/trials.csv")
    assert csv.splitlines()[0].startswith("number,")
    assert len(csv.splitlines()) == 1 + 3


def test_the_threshold_of_each_trial_is_chosen_on_validation(tracking, train, val):
    outcome = run_tune(train, val, n_trials=1)
    (child,) = children_of(outcome.run_id)
    assert child.data.params["precision_floor"] == str(REACHABLE_FLOOR)
    assert 0.01 <= float(child.data.params["threshold"]) <= 0.99


def test_a_pruned_trial_is_logged_as_pruned_without_ranking_metrics(tracking, train, val):
    always_prune = optuna.pruners.ThresholdPruner(lower=2.0)  # AUC-PR is never above 1
    outcome = run_tune(train, val, n_trials=2, pruner=always_prune)

    assert outcome.status == NO_BEST_TRIAL
    parent_id = mlflow.search_runs(
        experiment_names=["ictus"],
        filter_string=f"attributes.run_name = '{PARENT_RUN_NAME}'",
        output_format="list",
    )[0].info.run_id
    children = children_of(parent_id)
    assert {c.data.tags["optuna_state"] for c in children} == {"pruned"}
    for child in children:
        assert "val_auc_pr" not in child.data.metrics  # T21 must not rank an unfinished trial
        assert "pruned_at_epoch" in child.data.metrics


def test_a_study_already_logged_is_not_run_again(tracking, train, val):
    first = run_tune(train, val, n_trials=1)
    second = run_tune(train, val, n_trials=1)
    assert second.status == ALREADY_LOGGED
    assert second.run_id == first.run_id


def test_a_crashed_study_does_not_block_the_next_launch(monkeypatch, tracking, train, val):
    import ictus.tune as tune_module

    real_fit = tune_module.fit_keras
    monkeypatch.setattr(
        tune_module, "fit_keras", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("crash"))
    )
    with pytest.raises(RuntimeError, match="crash"):
        run_tune(train, val, n_trials=1)
    monkeypatch.setattr(tune_module, "fit_keras", real_fit)

    second = run_tune(train, val, n_trials=1)

    assert second.status == LOGGED
    assert "val_auc_pr" in mlflow.get_run(second.run_id).data.metrics


def test_a_study_without_best_trial_does_not_block_the_next_launch(tracking, train, val):
    always_prune = optuna.pruners.ThresholdPruner(lower=2.0)
    first = run_tune(train, val, n_trials=2, pruner=always_prune)
    assert first.status == NO_BEST_TRIAL

    second = run_tune(train, val, n_trials=1)

    assert second.status == LOGGED
    assert second.run_id != first.run_id


def test_best_trial_is_compared_with_the_untuned_model_on_validation_metrics(tracking, train, val):
    untuned = {name: 0.5 for name in METRIC_NAMES}
    mlflow.set_experiment("ictus")
    with mlflow.start_run(run_name="keras-dropout-l2"):
        mlflow.log_metrics(untuned)
    outcome = run_tune(train, val, n_trials=1)

    table = compare_with_untuned(outcome.run_id)

    assert list(table.columns) == ["keras-dropout-l2", "keras-optuna", "difference"]
    assert list(table.index) == list(METRIC_NAMES)
    assert table.loc["val_recall", "difference"] == pytest.approx(
        table.loc["val_recall", "keras-optuna"] - 0.5
    )


def test_the_search_reads_train_and_validation_only_never_the_test_split(monkeypatch, train, val):
    import ictus.tune as tune_module

    parts_read = []

    def fake_load_part(name, directory=None):
        parts_read.append(name)
        return {"train": train, "val": val}[name]  # any other name raises KeyError

    monkeypatch.setattr(tune_module, "require_tracking_server", lambda: None)
    monkeypatch.setattr(tune_module, "load_part", fake_load_part)
    monkeypatch.setattr(tune_module, "data_version_of", lambda directory: "test")
    monkeypatch.setattr(
        tune_module, "tune", lambda *args, **kwargs: tune_module.LoggedRun("id", "not logged")
    )

    tune_module.run(n_trials=1, timeout=1)

    assert sorted(parts_read) == ["train", "val"]
