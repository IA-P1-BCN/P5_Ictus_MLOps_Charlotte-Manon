"""T23: score the chosen model on the test split, one single time.

Run `python -m ictus.final_test` (MLFLOW_TRACKING_URI set). The model is the winner of the written
selection rule, loaded from the package logged on its run: the same artefact the app loads.
The threshold comes from the run. A run that already has test metrics is refused.
Writes `reports/final_test.md` and `reports/figures/test_confusion_matrix.png`.
"""

from pathlib import Path

import mlflow
import mlflow.pyfunc
import pandas as pd
from scipy.stats import binomtest

from ictus.config import REPO_ROOT, SPLIT_DIR
from ictus.evaluate import save_confusion_matrix
from ictus.models import selection
from ictus.split import TARGET, load_part
from ictus.tracking import FINAL_METRIC_NAMES, log_final_test_metrics, require_tracking_server

REPORTS_DIR = REPO_ROOT / "reports"
GAP_ALARM = selection.GAP_ALARM


def recall_interval(found: int, positives: int) -> tuple[float, float]:
    """95 % Wilson interval of the recall: the test has only about 50 strokes."""
    interval = binomtest(found, positives).proportion_ci(method="wilson")
    return float(interval.low), float(interval.high)


def evaluate_once(run_id: str, test: pd.DataFrame, out_dir: Path = REPORTS_DIR) -> dict[str, float]:
    """Predict the test rows with the run's package, save the matrix, the report and the metrics."""
    # Imported only to fail on a missing matplotlib before the test is scored, not after.
    import matplotlib  # noqa: F401

    run = mlflow.get_run(run_id)
    if any(name in run.data.metrics for name in FINAL_METRIC_NAMES):
        raise RuntimeError(f"Run {run_id} already has test metrics: test is looked at once.")
    threshold = float(run.data.params["threshold"])
    model = mlflow.pyfunc.load_model(f"runs:/{run_id}/model_package")
    (out_dir / "figures").mkdir(parents=True, exist_ok=True)

    y_true = test[TARGET]
    probability = model.predict(test)["probability"]
    matrix = save_confusion_matrix(
        y_true,
        (probability >= threshold).astype(int),
        out_dir / "figures" / "test_confusion_matrix.png",
        "Test set",
    )

    def write_report(metrics):
        (out_dir / "final_test.md").write_text(_report(run_id, threshold, metrics, matrix))

    return log_final_test_metrics(run_id, y_true, probability, before_log=write_report)


def _report(run_id, threshold, metrics, matrix) -> str:
    (tn, fp), (fn, tp) = matrix.tolist()
    low, high = recall_interval(tp, tp + fn)
    gap = metrics["train_test_gap"]
    verdict = "above" if gap > GAP_ALARM else "within"
    rows = "\n".join(f"| {name} | {metrics[name]:.3f} |" for name in FINAL_METRIC_NAMES)
    return f"""# Final test evaluation (T23)

The test split was scored once, on run `{run_id}`, threshold {threshold:.2f}.
No model or threshold choice depends on these numbers.

| Metric | Value |
|---|---|
{rows}

| | predicted no stroke | predicted stroke |
|---|---|---|
| actual no stroke | {tn} | {fp} |
| actual stroke | {fn} | {tp} |

![Confusion matrix](figures/test_confusion_matrix.png)

Recall 95 % interval (Wilson): {low:.2f} to {high:.2f}, on {tp + fn} strokes: it is wide.

Train-test recall gap: {gap:.3f}, {verdict} {GAP_ALARM}.

This is a classification of who had a stroke in this dataset, not a proven future risk.
"""


def run(split_dir: Path = SPLIT_DIR) -> None:
    require_tracking_server()
    winner = selection.select_final(selection.load_candidates())
    metrics = evaluate_once(winner.name, load_part("test", split_dir))
    for name, value in metrics.items():
        print(f"{name}: {value:.3f}")


if __name__ == "__main__":
    run()
