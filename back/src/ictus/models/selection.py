"""T21: apply the written selection rule to the validation runs and name the winner.

Run `uv run python -m ictus.models.selection` from `back/` with `MLFLOW_TRACKING_URI` set.
Only `val_*` metrics are read, so the test split cannot influence the choice.

Rule (README, "Choosing the final model"): among the candidates whose validation precision is at
least `PRECISION_FLOOR`, the highest validation recall wins; a tie is broken by validation AUC-PR.
A flagged train-validation gap does not exclude a model, it is reported next to the winner.
"""

import mlflow
import pandas as pd

from ictus.models.bmi_comparison import EXPERIMENT
from ictus.models.comparison import RUN_ORDER
from ictus.threshold import PRECISION_FLOOR
from ictus.tracking import require_tracking_server

# The five base runs plus the best tuned run: the parent `keras-optuna`, not its child trials.
# The name is repeated from `ictus.tune.PARENT_RUN_NAME` because that module needs Optuna, which
# lives in the `train` dependency group and is not installed in CI.
TUNED_RUN_NAME = "keras-optuna"
CANDIDATES = (*RUN_ORDER, TUNED_RUN_NAME)
GAP_ALARM = 0.05
COLUMNS = ("val_recall", "val_precision", "val_auc_pr", "train_val_gap")


class NoEligibleRunError(RuntimeError):
    """No candidate reaches the precision floor: discuss the floor, do not lower it silently."""


def load_candidates(experiment_name: str = EXPERIMENT) -> pd.DataFrame:
    """Validation metrics of the latest finished run of each candidate, indexed by run id."""
    found = mlflow.search_runs(
        experiment_names=[experiment_name],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["attributes.start_time DESC"],
        output_format="list",
    )
    latest = {}
    for run in found:
        latest.setdefault(run.info.run_name, run)
    missing = [name for name in CANDIDATES if name not in latest]
    if missing:
        raise LookupError(f"Not logged in experiment '{experiment_name}': {', '.join(missing)}.")
    rows = {
        latest[name].info.run_id: {
            "model": name,
            **{column: latest[name].data.metrics[column] for column in COLUMNS},
        }
        for name in CANDIDATES
    }
    return pd.DataFrame.from_dict(rows, orient="index")


def select_final(table: pd.DataFrame, precision_floor: float = PRECISION_FLOOR) -> pd.Series:
    """The winning row (its index is the MLflow run id), by the written rule."""
    eligible = table[table["val_precision"] >= precision_floor]
    if eligible.empty:
        raise NoEligibleRunError(
            f"No candidate reaches a validation precision of {precision_floor}."
        )
    ranked = eligible.sort_values(["val_recall", "val_auc_pr"], ascending=False)
    return ranked.iloc[0].rename(ranked.index[0])


def run() -> None:
    require_tracking_server()
    table = load_candidates()
    winner = select_final(table)
    print(table.sort_values("val_recall", ascending=False).round(4).to_string())
    print(f"\nPrecision floor: {PRECISION_FLOOR}")
    print(f"Final model: {winner['model']} (run id {winner.name})")
    if winner["train_val_gap"] > GAP_ALARM:
        print(f"Alarm: train-validation gap {winner['train_val_gap']:.3f} is over {GAP_ALARM}.")


if __name__ == "__main__":
    run()
