"""T16: one validation table of the baselines and the Keras variants, read back from MLflow.

Run `uv run python -m ictus.models.comparison` from `back/` with `MLFLOW_TRACKING_URI` set. The
numbers are never typed by hand: they are the metrics the T19 runs logged (same names, same
validation split, each model at its own validation threshold). Only `val_*` metrics are read, so
no test number can appear. The cross-validated runs are another family and are not ranked here.
"""

import argparse
from pathlib import Path

import mlflow
import pandas as pd

from ictus.config import FIGURES_DIR
from ictus.models.bmi_comparison import EXPERIMENT
from ictus.models.keras_runs import VARIANTS
from ictus.models.runs import RUN_NAMES
from ictus.tracking import METRIC_NAMES, require_tracking_server

# Rows in reading order: the bar (LR), the comparison point (RF), then each Keras variant.
RUN_ORDER = (*RUN_NAMES.values(), *VARIANTS)
COLUMNS = ("threshold", *METRIC_NAMES)
LOWER_IS_BETTER = "train_val_gap"  # the closer to 0 the better (> 0.05 is the flagged alarm)
REPORT_PATH = FIGURES_DIR.parent / "model_comparison.md"

HEADERS = {
    "threshold": "Threshold",
    "val_recall": "Recall",
    "val_precision": "Precision",
    "val_f1": "F1",
    "val_auc_roc": "AUC-ROC",
    "val_auc_pr": "AUC-PR",
    "train_val_gap": "Train - validation recall",
}


class MissingRunsError(RuntimeError):
    """A run of the comparison is not in the experiment yet."""


def load_comparison(experiment_name: str = EXPERIMENT) -> pd.DataFrame:
    """The validation metrics of every run in RUN_ORDER, one row per run, from MLflow.

    When a run name was logged twice, the latest one is used.
    """
    found = mlflow.search_runs(
        experiment_names=[experiment_name],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["attributes.start_time DESC"],
        output_format="list",
    )
    latest = {}
    for run in found:
        latest.setdefault(run.info.run_name, run)

    missing = [name for name in RUN_ORDER if name not in latest]
    if missing:
        raise MissingRunsError(
            f"Not logged in experiment '{experiment_name}': {', '.join(missing)}. "
            "Log them with the T19 commands (ictus.models.runs and ictus.models.keras_runs, --log)."
        )
    rows = {}
    for name in RUN_ORDER:
        data = latest[name].data
        rows[name] = {
            "threshold": float(data.params["threshold"]),
            **{metric: data.metrics[metric] for metric in METRIC_NAMES},
        }
    return pd.DataFrame.from_dict(rows, orient="index", columns=list(COLUMNS))


def best_per_column(table: pd.DataFrame) -> dict[str, str]:
    """Row name of the best value in each metric column (the threshold is a choice, not a score)."""
    best = {}
    for column in METRIC_NAMES:
        values = table[column].abs() if column == LOWER_IS_BETTER else -table[column]
        best[column] = values.idxmin()
    return best


def to_markdown(table: pd.DataFrame) -> str:
    """A markdown table with the best value of each metric in bold."""
    best = best_per_column(table)
    lines = [
        "| Model | " + " | ".join(HEADERS[c] for c in COLUMNS) + " |",
        "|---|" + "---|" * len(COLUMNS),
    ]
    for name, row in table.iterrows():
        cells = []
        for column in COLUMNS:
            text = f"{row[column]:.2f}" if column == "threshold" else f"{row[column]:.3f}"
            cells.append(f"**{text}**" if best.get(column) == name else text)
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def run(write: bool = False, report_path: Path = REPORT_PATH) -> None:
    require_tracking_server()
    markdown = to_markdown(load_comparison())
    print(markdown)
    if write:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(markdown + "\n", encoding="utf-8")
        print(f"\nWritten to {report_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validation table: baselines vs Keras (T16).")
    parser.add_argument(
        "--write", action="store_true", help="also write reports/model_comparison.md"
    )
    run(write=parser.parse_args().write)
