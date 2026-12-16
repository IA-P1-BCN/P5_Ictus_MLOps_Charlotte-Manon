import mlflow
import mlflow.pyfunc
import pandas as pd
import pytest

from ictus import final_test, tracking

Y_TRUE = [1, 1, 0, 0]
PROBA = [0.9, 0.2, 0.7, 0.1]  # threshold 0.5: one stroke found, one missed, one false alarm


class Echo(mlflow.pyfunc.PythonModel):
    """A stand-in package: the probability is read from the input."""

    def predict(self, context, model_input, params=None):
        return pd.DataFrame({"probability": model_input["p"]})


@pytest.fixture
def run_id(tmp_path):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment("t23", artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment("t23")
    mlflow.pyfunc.save_model(str(tmp_path / "pkg"), python_model=Echo())
    with mlflow.start_run() as run:
        mlflow.log_param("threshold", 0.5)
        mlflow.log_metrics({"val_recall": 0.8, "train_val_gap": 0.03})
        mlflow.log_artifacts(str(tmp_path / "pkg"), artifact_path="model_package")
    return run.info.run_id


def evaluate(run_id, tmp_path):
    test = pd.DataFrame({"p": PROBA, "stroke": Y_TRUE})
    return final_test.evaluate_once(run_id, test, tmp_path / "out")


def test_metrics_are_logged_on_the_run_and_written_with_the_matrix(run_id, tmp_path):
    metrics = evaluate(run_id, tmp_path)

    assert metrics["test_recall"] == 0.5
    assert metrics["train_test_gap"] == pytest.approx(0.33)
    logged = mlflow.get_run(run_id).data.metrics
    assert {name: logged[name] for name in tracking.FINAL_METRIC_NAMES} == metrics
    report = (tmp_path / "out" / "final_test.md").read_text()
    assert run_id in report
    assert "| actual stroke | 1 | 1 |" in report
    assert "above 0.05" in report
    assert (tmp_path / "out" / "figures" / "test_confusion_matrix.png").is_file()


def test_a_second_evaluation_is_refused_before_anything_is_written(run_id, tmp_path):
    evaluate(run_id, tmp_path)
    (tmp_path / "out" / "final_test.md").write_text("first")

    with pytest.raises(RuntimeError, match="once"):
        evaluate(run_id, tmp_path)

    assert (tmp_path / "out" / "final_test.md").read_text() == "first"


def test_the_recall_interval_is_wide_on_few_positives():
    low, high = final_test.recall_interval(found=40, positives=50)

    assert (round(low, 2), round(high, 2)) == (0.67, 0.89)


def test_a_failed_report_leaves_the_run_open_for_a_retry(run_id, tmp_path):
    (tmp_path / "out" / "final_test.md").mkdir(parents=True)  # makes the write fail

    with pytest.raises(OSError):
        evaluate(run_id, tmp_path)

    assert not set(tracking.FINAL_METRIC_NAMES) & set(mlflow.get_run(run_id).data.metrics)
