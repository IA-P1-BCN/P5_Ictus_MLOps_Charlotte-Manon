"""Shared fixtures: a synthetic table with the same shape as the Kaggle stroke dataset."""

import os
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
from mlflow.tracking import fluent
from mlflow.tracking._tracking_service import utils as tracking_utils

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


def make_patients(n: int = 200, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    def pick(*values):
        return rng.choice(values, size=n)

    patients = pd.DataFrame(
        {
            "id": np.arange(n),
            "gender": pick("Female", "Male"),
            "age": rng.uniform(1, 82, n).round(1),
            "hypertension": pick(0, 1),
            "heart_disease": pick(0, 1),
            "ever_married": pick("Yes", "No"),
            "work_type": pick("Private", "Self-employed", "Govt_job", "children", "Never_worked"),
            "Residence_type": pick("Urban", "Rural"),
            "avg_glucose_level": rng.uniform(55, 270, n).round(2),
            "bmi": rng.normal(28, 7, n).round(1),
            "smoking_status": pick("formerly smoked", "never smoked", "smokes", "Unknown"),
            "stroke": pick(0, 1),
        }
    )
    patients.loc[patients.index % 10 == 0, "bmi"] = np.nan
    return patients


def imbalanced_patients(seed: int) -> pd.DataFrame:
    """About 8 % strokes, more likely with age, so that there is something to learn."""
    patients = make_patients(n=1_000, seed=seed)
    risk = 0.25 * (patients["age"] / patients["age"].max()) ** 3
    patients["stroke"] = (np.random.default_rng(seed).random(len(patients)) < risk).astype(int)
    return patients


@pytest.fixture(autouse=True)
def _isolated_mlflow(monkeypatch):
    """Undo the tracking store and experiment a test selects: MLflow keeps them process-wide."""
    monkeypatch.setattr(tracking_utils, "_tracking_uri", tracking_utils._tracking_uri)
    monkeypatch.setattr(fluent, "_active_experiment_id", fluent._active_experiment_id)
    with mock.patch.dict(os.environ):  # set_tracking_uri and set_experiment also write env vars
        yield
