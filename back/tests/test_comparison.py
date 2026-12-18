import mlflow
import pytest

from ictus.models import comparison
from ictus.tracking import METRIC_NAMES, TEST_METRIC_NAMES

EXPERIMENT = "t16"


@pytest.fixture
def store(tmp_path):
    """A throw-away MLflow store, so tests never touch ./mlruns or the Docker server."""
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment(EXPERIMENT, artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment(EXPERIMENT)


def log(name, recall=0.7, gap=0.04, threshold=0.3, **extra):
    metrics = dict.fromkeys(METRIC_NAMES, 0.5)
    metrics.update(val_recall=recall, train_val_gap=gap, **extra)
    with mlflow.start_run(run_name=name):
        mlflow.log_param("threshold", threshold)
        mlflow.log_metrics(metrics)


def log_all(**recalls):
    for name in comparison.RUN_ORDER:
        log(name, recall=recalls.get(name, 0.5))


def load():
    return comparison.load_comparison(EXPERIMENT)


def test_one_row_per_model_in_reading_order(store):
    log_all()
    assert list(load().index) == [
        "logistic-regression-balanced",
        "random-forest-balanced",
        "keras-base",
        "keras-class-weight",
        "keras-dropout-l2",
    ]


def test_every_row_has_the_same_validation_columns_and_no_test_metric(store):
    log_all()
    table = load()
    assert tuple(table.columns) == ("threshold", *METRIC_NAMES)
    assert not set(TEST_METRIC_NAMES) & set(table.columns)
    assert not table.isna().any().any()


def test_a_name_logged_twice_uses_the_latest_run(store):
    log("keras-base", recall=0.1)
    log_all(**{"keras-base": 0.9})
    assert load().loc["keras-base", "val_recall"] == pytest.approx(0.9)


def test_a_missing_run_is_named_in_the_error(store):
    log("logistic-regression-balanced")
    with pytest.raises(comparison.MissingRunsError, match="keras-base"):
        load()


def test_the_best_value_of_each_column_is_the_highest_except_for_the_gap(store):
    log_all(**{"keras-dropout-l2": 0.95})
    log("logistic-regression-balanced", recall=0.1, gap=0.001)
    best = comparison.best_per_column(load())
    assert best["val_recall"] == "keras-dropout-l2"
    assert best["train_val_gap"] == "logistic-regression-balanced"


def test_markdown_bolds_the_best_recall_only_once(store):
    log_all(**{"keras-base": 0.95})
    lines = comparison.to_markdown(load()).splitlines()
    assert lines[0].startswith("| Model | Threshold | Recall |")
    assert "**0.950**" in next(line for line in lines if line.startswith("| keras-base"))
    assert sum("**0.950**" in line for line in lines) == 1
