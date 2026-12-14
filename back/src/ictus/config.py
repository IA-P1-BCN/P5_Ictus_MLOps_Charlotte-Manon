"""Project paths. Set `ICTUS_DATA_DIR` to use a data folder other than `<repo>/data`."""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.environ.get("ICTUS_DATA_DIR", REPO_ROOT / "data"))

CSV_NAME = "healthcare-dataset-stroke-data.csv"
RAW_CSV = DATA_DIR / CSV_NAME
SPLIT_DIR = DATA_DIR / "splits"

KAGGLE_URL = "https://www.kaggle.com/datasets/fedesoriano/stroke-prediction-dataset"

FIGURES_DIR = REPO_ROOT / "reports" / "figures"
MODELS_DIR = REPO_ROOT / "back" / "models"  # git-ignored: trained artefacts
