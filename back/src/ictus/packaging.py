"""The model package (T20): one MLflow pyfunc that goes from raw patient fields to a label.

The preprocessor, the model and the threshold travel together, so the app cannot rebuild the
preprocessing differently from training (the train/serve skew).
"""

import json
import tempfile
from pathlib import Path

import joblib
import mlflow.pyfunc
import pandas as pd
from mlflow.models import ModelSignature
from mlflow.types import ColSpec, Schema

from ictus.preprocessing import BINARY, NUMERIC, RAW_FIELDS

# docs/tech.md section 2: MLflow does not convert `long` to `double`, so callers send floats.
_TYPES = {**dict.fromkeys(NUMERIC, "double"), **dict.fromkeys(BINARY, "long")}
SIGNATURE = ModelSignature(
    inputs=Schema([ColSpec(_TYPES.get(field, "string"), field) for field in RAW_FIELDS])
)


class StrokePackage(mlflow.pyfunc.PythonModel):
    """Raw patient fields in, probability and label out."""

    def load_context(self, context):
        self.preprocessor = joblib.load(context.artifacts["preprocessor"])
        self.model = joblib.load(context.artifacts["model"])
        self.config = json.loads(Path(context.artifacts["config"]).read_text())
        if self.config["model_kind"] != "sklearn":  # `predict` calls predict_proba
            raise ValueError(f"unsupported model_kind: {self.config['model_kind']}")

    def predict(self, context, model_input, params=None) -> pd.DataFrame:
        probability = self.model.predict_proba(self.preprocessor.transform(model_input))[:, 1]
        label = (probability >= self.config["threshold"]).astype(int)
        return pd.DataFrame(
            {"probability": probability, "label": label, "threshold": self.config["threshold"]}
        )


def save_package(preprocessor, model, threshold: float, model_version: str, path: Path) -> Path:
    """Write the package in `path` (a folder with an `MLmodel` file) and return it."""
    threshold = float(threshold)  # a numpy float cannot be written in the MLmodel yaml
    if not 0 <= threshold <= 1:  # also false for nan
        raise ValueError(f"threshold must be between 0 and 1, got {threshold}")
    path = Path(path)
    if path.is_dir() and any(path.iterdir()):
        raise FileExistsError(f"package folder is not empty: {path}")
    with tempfile.TemporaryDirectory() as tmp:
        parts = {
            "preprocessor": Path(tmp) / "preprocessor.joblib",
            "model": Path(tmp) / "model.joblib",
            "config": Path(tmp) / "config.json",
        }
        joblib.dump(preprocessor, parts["preprocessor"])
        joblib.dump(model, parts["model"])
        config = {
            "threshold": threshold,
            "model_version": model_version,
            "columns": RAW_FIELDS,
            "model_kind": "sklearn",
        }
        parts["config"].write_text(json.dumps(config))
        mlflow.pyfunc.save_model(
            path=str(path),
            python_model=StrokePackage(),
            signature=SIGNATURE,
            metadata={"model_version": model_version, "threshold": threshold},
            artifacts={name: str(file) for name, file in parts.items()},
        )
    return path
