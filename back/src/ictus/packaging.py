"""The model package (T20): one MLflow pyfunc that goes from raw patient fields to a label.

The preprocessor, the model and the threshold travel together, so the app cannot rebuild the
preprocessing differently from training (the train/serve skew).
"""

import json
import tempfile
from pathlib import Path

import joblib
import mlflow.pyfunc
import numpy as np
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
        self.config = json.loads(Path(context.artifacts["config"]).read_text())
        kind = self.config["model_kind"]
        if kind == "sklearn":
            self.model = joblib.load(context.artifacts["model"])
        elif kind == "keras":  # never pickled: the native .keras format
            import keras  # only here: the deployed image has no TensorFlow

            self.model = keras.saving.load_model(context.artifacts["model"])
        else:
            raise ValueError(f"unsupported model_kind: {kind}")

    def _probability(self, features) -> np.ndarray:
        if self.config["model_kind"] == "keras":
            return self.model.predict(np.asarray(features, dtype="float32"), verbose=0).ravel()
        return self.model.predict_proba(features)[:, 1]

    def predict(self, context, model_input, params=None) -> pd.DataFrame:
        probability = self._probability(self.preprocessor.transform(model_input))
        label = (probability >= self.config["threshold"]).astype(int)
        return pd.DataFrame(
            {"probability": probability, "label": label, "threshold": self.config["threshold"]}
        )


def save_package(preprocessor, model, threshold: float, model_version: str, path: Path) -> Path:
    """Write the package in `path` (a folder with an `MLmodel` file) and return it."""
    import keras

    threshold = float(threshold)  # a numpy float cannot be written in the MLmodel yaml
    if not 0 <= threshold <= 1:  # also false for nan
        raise ValueError(f"threshold must be between 0 and 1, got {threshold}")
    path = Path(path)
    if path.is_dir() and any(path.iterdir()):
        raise FileExistsError(f"package folder is not empty: {path}")
    with tempfile.TemporaryDirectory() as tmp:
        is_keras = isinstance(model, keras.Model)
        parts = {
            "preprocessor": Path(tmp) / "preprocessor.joblib",
            "model": Path(tmp) / ("model.keras" if is_keras else "model.joblib"),
            "config": Path(tmp) / "config.json",
        }
        joblib.dump(preprocessor, parts["preprocessor"])
        if is_keras:
            model.save(parts["model"])
        else:
            joblib.dump(model, parts["model"])
        config = {
            "threshold": threshold,
            "model_version": model_version,
            "columns": RAW_FIELDS,
            "model_kind": "keras" if is_keras else "sklearn",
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
