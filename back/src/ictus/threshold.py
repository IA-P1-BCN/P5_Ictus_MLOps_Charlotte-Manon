"""Choose the decision threshold on validation probabilities (T14).

Rule (docs/DECISIONS.md section 5): the highest recall among the thresholds whose precision is at
least the floor. Only validation data goes in here; the test split is never read.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

PRECISION_FLOOR = 0.15  # a team choice, confirmed on the first results (docs/DECISIONS.md, T21)
THRESHOLDS = np.round(np.arange(0.01, 1.00, 0.01), 2)  # 0.01 ... 0.99


def scan_thresholds(y_true, y_proba) -> pd.DataFrame:
    """Recall and precision of every threshold (precision is 0 when nobody is flagged)."""
    actual = np.asarray(y_true).astype(bool)
    flagged = np.asarray(y_proba)[:, None] >= THRESHOLDS  # patients x thresholds
    true_positives = (flagged & actual[:, None]).sum(axis=0)
    flagged_count = flagged.sum(axis=0)
    precision = np.zeros(len(THRESHOLDS))
    np.divide(true_positives, flagged_count, out=precision, where=flagged_count > 0)
    return pd.DataFrame(
        {
            "threshold": THRESHOLDS,
            "recall": true_positives / actual.sum(),
            "precision": precision,
        }
    )


def choose_threshold(y_true, y_proba, precision_floor: float = PRECISION_FLOOR) -> float | None:
    """Highest recall with precision >= the floor; ties go to higher precision, then threshold.

    Returns None when no threshold reaches the floor: the floor is never lowered silently.
    """
    scan = scan_thresholds(y_true, y_proba)
    allowed = scan[scan["precision"] >= precision_floor]
    if allowed.empty:
        return None
    best = allowed.sort_values(["recall", "precision", "threshold"]).iloc[-1]
    return float(best["threshold"])


def save_threshold(threshold: float, precision_floor: float, model_name: str, path: Path) -> Path:
    """Write the chosen threshold with its context; the model package copies it to config.json."""
    record = {
        "threshold": float(threshold),
        "precision_floor": float(precision_floor),
        "selected_on": "validation",
        "model": model_name,
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n")
    return path
