"""T20: the model package takes raw patient fields and returns probability and label."""

import json
import subprocess
import sys

import mlflow.pyfunc
import numpy as np
import pandas as pd
import pytest
from mlflow.exceptions import MlflowException

from api.schemas import PatientInput
from ictus import tracking
from ictus.models.baseline import build_baseline
from ictus.models.keras_nn import KerasConfig, fit_keras
from ictus.packaging import save_package
from ictus.preprocessing import RAW_FIELDS, build_preprocessor
from tests.conftest import imbalanced_patients, make_patients


@pytest.fixture(scope="module")
def fitted():
    """The baseline fitted on train: the preprocessor and the model, as two separate parts."""
    train = imbalanced_patients(seed=0)
    pipeline = build_baseline().fit(train, train["stroke"])
    return pipeline[:-1], pipeline[-1]


def raw_patients(n: int):
    """Raw fields only, as the app will send them: no `id`, no `stroke`."""
    return make_patients(n + 1, seed=1).drop(columns=["id", "stroke"]).iloc[1:]  # row 0 has no bmi


def test_raw_fields_in_probability_and_label_out(fitted, tmp_path):
    preprocessor, model = fitted
    save_package(
        preprocessor, model, threshold=0.5, model_version="logreg-1", path=tmp_path / "pkg"
    )

    package = mlflow.pyfunc.load_model(str(tmp_path / "pkg"))
    out = package.predict(raw_patients(3))

    assert list(out.columns) == ["probability", "label", "threshold"]
    assert len(out) == 3
    assert out["probability"].between(0, 1).all()
    assert set(out["label"]) <= {0, 1}
    assert (out["threshold"] == 0.5).all()  # the threshold of the package, on every row


def test_package_contains_model_preprocessor_and_config(fitted, tmp_path):
    preprocessor, model = fitted
    path = save_package(
        preprocessor, model, threshold=0.3, model_version="logreg-1", path=tmp_path / "pkg"
    )

    files = {f.name for f in (path / "artifacts").iterdir()}
    assert files == {"preprocessor.joblib", "model.joblib", "config.json"}

    config = json.loads((path / "artifacts" / "config.json").read_text())
    assert config["threshold"] == 0.3
    assert config["columns"] == RAW_FIELDS
    assert config["model_version"] == "logreg-1"
    assert config["model_kind"] == "sklearn"  # lets the model be swapped (Keras, ONNX) later


@pytest.fixture(scope="module")
def package(fitted, tmp_path_factory):
    preprocessor, model = fitted
    path = save_package(
        preprocessor,
        model,
        threshold=0.5,
        model_version="logreg-1",
        path=tmp_path_factory.mktemp("sig"),
    )
    return mlflow.pyfunc.load_model(str(path))


def test_a_missing_field_raises_an_error_naming_it(package):
    with pytest.raises(MlflowException, match="age"):
        package.predict(raw_patients(2).drop(columns=["age"]))


def test_a_wrong_type_raises_an_error_naming_the_field(package):
    with pytest.raises(MlflowException, match="age"):
        package.predict(raw_patients(2).assign(age="old"))


@pytest.mark.parametrize("bmi", [30, None])
def test_integers_sent_to_the_api_reach_the_package_as_floats(package, bmi):
    # MLflow refuses a `long` age before `predict` runs: the schema is what makes it a float.
    payload = PatientInput.model_config["json_schema_extra"]["examples"][0]
    patient = PatientInput(**{**payload, "age": 67, "avg_glucose_level": 100, "bmi": bmi})

    out = package.predict(pd.DataFrame([patient.model_dump()]))

    assert out["probability"].between(0, 1).all()


def test_a_package_of_an_unsupported_model_kind_is_refused_at_load(fitted, tmp_path):
    path = save_package(*fitted, 0.5, "onnx-1", tmp_path / "pkg")
    config_file = path / "artifacts" / "config.json"
    config = json.loads(config_file.read_text()) | {"model_kind": "onnx"}
    config_file.write_text(json.dumps(config))

    with pytest.raises(ValueError, match="model_kind"):
        mlflow.pyfunc.load_model(str(path))


def test_a_keras_model_goes_through_the_package(tmp_path):
    train = imbalanced_patients(seed=0)
    preprocessor = build_preprocessor()
    X = preprocessor.fit_transform(train).astype("float32")
    y = train["stroke"].to_numpy()
    model, _ = fit_keras(X, y, X, y, KerasConfig(epochs=2))

    path = save_package(preprocessor, model, 0.5, "keras-1", tmp_path / "pkg")

    files = {f.name for f in (path / "artifacts").iterdir()}
    assert files == {"preprocessor.joblib", "model.keras", "config.json"}
    config = json.loads((path / "artifacts" / "config.json").read_text())
    assert config["model_kind"] == "keras"

    raw = raw_patients(3)
    out = mlflow.pyfunc.load_model(str(path)).predict(raw)
    direct = model.predict(preprocessor.transform(raw).astype("float32"), verbose=0).ravel()

    assert list(out.columns) == ["probability", "label", "threshold"]
    np.testing.assert_allclose(out["probability"], direct, rtol=1e-5)


def test_a_folder_with_content_is_refused(fitted, tmp_path):
    (tmp_path / "old.txt").write_text("already here")

    with pytest.raises(FileExistsError, match="not empty"):
        save_package(*fitted, 0.5, "logreg-1", tmp_path)


def test_an_extra_column_is_ignored(package):
    patients = raw_patients(3)

    expected = package.predict(patients)
    with_extra = package.predict(patients.assign(unexpected=1))

    pd.testing.assert_frame_equal(with_extra, expected)


@pytest.mark.parametrize("blank", [np.nan, None])
def test_a_null_bmi_still_gives_a_prediction(package, blank):
    out = package.predict(raw_patients(2).assign(bmi=blank))

    assert out["probability"].between(0, 1).all()


def test_version_and_threshold_are_in_the_metadata(fitted, tmp_path):
    preprocessor, model = fitted
    save_package(preprocessor, model, 0.3, "logreg-1", tmp_path / "pkg")

    package = mlflow.pyfunc.load_model(str(tmp_path / "pkg"))

    assert package.metadata.metadata == {"model_version": "logreg-1", "threshold": 0.3}


@pytest.mark.parametrize("threshold", [-0.1, 1.1, float("nan")])
def test_a_threshold_outside_zero_one_is_refused_and_nothing_is_written(
    fitted, tmp_path, threshold
):
    with pytest.raises(ValueError, match="threshold"):
        save_package(*fitted, threshold, "logreg-1", tmp_path / "pkg")
    assert not (tmp_path / "pkg").exists()


def test_the_threshold_decides_the_label(fitted, tmp_path):
    preprocessor, model = fitted
    patient = raw_patients(1)
    probability = model.predict_proba(preprocessor.transform(patient))[0, 1]

    labels = []
    for name, threshold in [("below", probability / 2), ("above", (probability + 1) / 2)]:
        path = save_package(preprocessor, model, threshold, "logreg-1", tmp_path / name)
        labels.append(mlflow.pyfunc.load_model(str(path)).predict(patient)["label"][0])

    assert labels == [1, 0]  # the same probability, a different threshold


FRESH_PROCESS = """
import sys
import mlflow
import pandas as pd

mlflow.set_tracking_uri(sys.argv[1])
package = mlflow.pyfunc.load_model(sys.argv[2])
package.predict(pd.read_pickle(sys.argv[3])).to_pickle(sys.argv[4])
"""


def test_the_package_logged_in_mlflow_loads_by_run_id_in_a_fresh_process(fitted, tmp_path):
    preprocessor, model = fitted
    store = f"sqlite:///{tmp_path / 'mlflow.db'}"
    mlflow.set_tracking_uri(store)
    experiment = mlflow.create_experiment("t20", artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment(experiment_id=experiment)

    train, val = imbalanced_patients(seed=0), imbalanced_patients(seed=1)
    probabilities = lambda patients: model.predict_proba(preprocessor.transform(patients))[:, 1]  # noqa: E731
    package_dir = save_package(preprocessor, model, 0.5, "logreg-1", tmp_path / "pkg")
    run_id = tracking.log_run(
        run_name="t20",
        params={},
        y_train=train["stroke"],
        p_train=probabilities(train),
        y_val=val["stroke"],
        p_val=probabilities(val),
        threshold=0.5,
        seed=42,
        data_version="test",
        package_dir=package_dir,
    )

    patients = raw_patients(5)
    patients.to_pickle(tmp_path / "in.pkl")
    expected = mlflow.pyfunc.load_model(str(package_dir)).predict(patients)
    subprocess.run(
        [sys.executable, "-c", FRESH_PROCESS, store, f"runs:/{run_id}/model_package"]
        + [str(tmp_path / "in.pkl"), str(tmp_path / "out.pkl")],
        check=True,
    )

    pd.testing.assert_frame_equal(pd.read_pickle(tmp_path / "out.pkl"), expected)
