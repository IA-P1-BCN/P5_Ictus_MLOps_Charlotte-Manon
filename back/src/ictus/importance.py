"""T24: which variables weigh most in the final model, measured on the validation split.

Run `uv run python -m ictus.importance` from `back/` with `MLFLOW_TRACKING_URI` set. The model is
the winner of the written selection rule, loaded from the package logged on its run (the artefact
the app serves). Only train and validation are read: the test split is never touched.

Permutation importance works on the **raw patient fields**, so the one-hot columns of a category
and the `bmi_missing` flag move together with the field they come from. A field is shuffled among
the validation patients and the score is measured again: the drop is what the model lost without
the information in that field. It shows what the model *uses*, not what causes a stroke.
"""

from collections.abc import Callable
from pathlib import Path

import mlflow
import mlflow.pyfunc
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, recall_score

from ictus.config import FIGURES_DIR, REPO_ROOT
from ictus.evaluate import save_importance_figure
from ictus.models import selection
from ictus.preprocessing import RAW_FIELDS
from ictus.split import SEED, TARGET, load_part
from ictus.tracking import require_tracking_server

N_REPEATS = 30
FIGURE_PATH = FIGURES_DIR / "feature_importance.png"
REPORT_PATH = REPO_ROOT / "reports" / "feature_importance.md"
READING_TITLE = "## Reading"  # written by hand under the generated tables, kept on a re-run

Predict = Callable[[pd.DataFrame], pd.DataFrame]  # raw patients -> probability and label


def permutation_importance(
    predict: Predict, patients: pd.DataFrame, n_repeats: int = N_REPEATS, seed: int = SEED
) -> pd.DataFrame:
    """Score lost when one raw field is shuffled, mean and std over `n_repeats`, best first.

    Two scores: AUC-PR (threshold free, the ranking) and recall at the model's own threshold.
    """
    y_true = patients[TARGET]
    patients = patients[RAW_FIELDS]  # what the app sends: no id, no target
    baseline = _scores(predict(patients), y_true)
    rng = np.random.default_rng(seed)
    rows = {}
    for field in RAW_FIELDS:
        drops = []
        for _ in range(n_repeats):
            shuffled = patients.copy()
            shuffled[field] = rng.permutation(patients[field].to_numpy())
            scores = _scores(predict(shuffled), y_true)
            drops.append({name: baseline[name] - scores[name] for name in baseline})
        drops = pd.DataFrame(drops)
        rows[field] = {
            **{f"{name}_drop": drops[name].mean() for name in baseline},
            **{f"{name}_drop_std": drops[name].std() for name in baseline},
        }
    return pd.DataFrame.from_dict(rows, orient="index").sort_values("auc_pr_drop", ascending=False)


def _scores(prediction: pd.DataFrame, y_true: pd.Series) -> dict[str, float]:
    return {
        "auc_pr": float(average_precision_score(y_true, prediction["probability"])),
        "recall": float(recall_score(y_true, prediction["label"], zero_division=0)),
    }


def logistic_coefficients(preprocessor, model) -> pd.Series | None:
    """Coefficient of each encoded column, or None when the model has none (forest, Keras).

    Numbers are standardised and flags are 0/1, so the sizes are comparable; the sign gives the
    direction of the association in the model.
    """
    if not hasattr(model, "coef_"):
        return None
    names = preprocessor.get_feature_names_out()
    return pd.Series(model.coef_.ravel(), index=names).sort_values(key=np.abs, ascending=False)


def render_report(
    run_id: str, permutation: pd.DataFrame, coefficients: pd.Series | None, reading: str
) -> str:
    """The markdown file: generated tables, then the hand-written reading."""
    ranking = _markdown_table(permutation.round(3).rename_axis("field").reset_index())
    text = f"""# Feature importance (T24)

Computed on the **validation** split, on run `{run_id}`. The test split was not used.
Each field is shuffled {N_REPEATS} times; the table gives the score lost (mean and std).

{ranking}

![Feature importance](figures/{FIGURE_PATH.name})
"""
    if coefficients is not None:
        table = coefficients.round(3).rename_axis("column").rename("coefficient").reset_index()
        text += "\nLogistic regression coefficients (standardised inputs):\n\n"
        text += f"{_markdown_table(table)}\n"
    return f"{text}\n{reading}"


def _markdown_table(table: pd.DataFrame) -> str:
    rows = [table.columns, ["---"] * len(table.columns), *table.astype(str).to_numpy()]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def kept_reading(path: Path) -> str:
    """The hand-written part of an earlier report, so a re-run does not erase it."""
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if READING_TITLE in text:
            return text[text.index(READING_TITLE) :]
    return f"{READING_TITLE}\n\n(to write)\n"


def run() -> None:
    require_tracking_server()
    winner = selection.select_final(selection.load_candidates())
    loaded = mlflow.pyfunc.load_model(f"runs:/{winner.name}/model_package")
    package = loaded.unwrap_python_model()
    validation = load_part("val")
    permutation = permutation_importance(loaded.predict, validation)
    coefficients = logistic_coefficients(package.preprocessor, package.model)
    save_importance_figure(permutation, coefficients, FIGURE_PATH)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        render_report(winner.name, permutation, coefficients, kept_reading(REPORT_PATH)),
        encoding="utf-8",
    )
    print(permutation.round(3).to_string())


if __name__ == "__main__":
    run()
