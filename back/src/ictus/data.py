"""Loading of the raw Kaggle stroke table."""

from pathlib import Path

import pandas as pd

from ictus.config import KAGGLE_URL, RAW_CSV


def load_raw(path: Path = RAW_CSV) -> pd.DataFrame:
    """Read the raw CSV with every row kept; the `N/A` text of `bmi` becomes a missing value."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Download it from {KAGGLE_URL} and put the CSV there "
            "(see the README, section Data)."
        )
    return pd.read_csv(path, na_values=["N/A"])
