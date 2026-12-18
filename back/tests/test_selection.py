import mlflow
import pytest

from ictus.models import selection
from ictus.tracking import METRIC_NAMES

EXPERIMENT = "t21"


@pytest.fixture
def store(tmp_path):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment(EXPERIMENT, artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment(EXPERIMENT)


def log(name, recall=0.7, precision=0.2, auc_pr=0.2, gap=0.04):
    metrics = dict.fromkeys(METRIC_NAMES, 0.5)
    metrics.update(val_recall=recall, val_precision=precision, val_auc_pr=auc_pr, train_val_gap=gap)
    with mlflow.start_run(run_name=name) as run:
        mlflow.log_metrics(metrics)
    return run.info.run_id


def log_all(**overrides):
    return {name: log(name, **overrides.get(name, {})) for name in selection.CANDIDATES}


def winner():
    return selection.select_final(selection.load_candidates(EXPERIMENT))


def test_candidates_are_the_five_base_runs_and_the_tuned_one():
    assert len(selection.CANDIDATES) == 6
    assert "keras-optuna" in selection.CANDIDATES


def test_highest_recall_wins_and_the_run_id_is_returned(store):
    ids = log_all(**{"keras-base": {"recall": 0.9}})
    assert winner().name == ids["keras-base"]


def test_a_run_under_the_precision_floor_cannot_win(store):
    ids = log_all(**{"keras-base": {"recall": 0.99, "precision": 0.10}})
    assert winner().name != ids["keras-base"]


def test_a_recall_tie_goes_to_the_higher_auc_pr(store):
    ids = log_all(
        **{
            "keras-base": {"recall": 0.9, "auc_pr": 0.3},
            "keras-optuna": {"recall": 0.9, "auc_pr": 0.4},
        }
    )
    assert winner().name == ids["keras-optuna"]


def test_a_flagged_gap_does_not_exclude_a_model(store):
    ids = log_all(**{"random-forest-balanced": {"recall": 0.9, "gap": 0.3}})
    assert winner().name == ids["random-forest-balanced"]


def test_nobody_meeting_the_floor_is_an_error(store):
    log_all(**{name: {"precision": 0.05} for name in selection.CANDIDATES})
    with pytest.raises(selection.NoEligibleRunError):
        winner()


def test_a_missing_candidate_is_named(store):
    log("keras-base")
    with pytest.raises(LookupError, match="random-forest-balanced"):
        selection.load_candidates(EXPERIMENT)
