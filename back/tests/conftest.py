"""Shared fixtures: a synthetic table with the same shape as the Kaggle stroke dataset."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

N_ROWS = 5_110
N_STROKES = 249
N_BMI_MISSING = 201


def make_stroke_table(seed: int = 0) -> pd.DataFrame:
    """5,110 patients, 249 strokes, 201 missing BMI, one `Other` gender (the real file counts)."""
    rng = np.random.default_rng(seed)
    gender = np.full(N_ROWS, "Female", dtype=object)
    gender[rng.random(N_ROWS) < 0.41] = "Male"
    gender[0] = "Other"
    stroke = np.zeros(N_ROWS, dtype=int)
    stroke[rng.choice(np.arange(1, N_ROWS), size=N_STROKES, replace=False)] = 1
    bmi = pd.Series(rng.normal(28, 7, N_ROWS).round(1), dtype=object)
    bmi.iloc[rng.choice(N_ROWS, size=N_BMI_MISSING, replace=False)] = "N/A"
    return pd.DataFrame(
        {
            "id": np.arange(1000, 1000 + N_ROWS),
            "gender": gender,
            "age": rng.uniform(0.1, 82, N_ROWS).round(1),
            "bmi": bmi,
            "stroke": stroke,
        }
    )


@pytest.fixture(scope="session")
def stroke_csv(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("raw") / "stroke.csv"
    make_stroke_table().to_csv(path, index=False)
    return path


@pytest.fixture(scope="session")
def raw(stroke_csv):
    from ictus.data import load_raw

    return load_raw(stroke_csv)
