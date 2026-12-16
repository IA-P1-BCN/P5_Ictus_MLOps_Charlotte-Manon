"""T26 + T27: the API follows docs/tech.md section 3 and serves the package of MLFLOW_MODEL_URI.

The tests build a small package in a temporary folder: no registry and no chosen model needed.
"""

import logging

import mlflow
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from api.db.models import Base, Prediction
from api.main import app, get_engine, session_factory
from api.schemas import PatientInput
from ictus.models.baseline import build_baseline
from ictus.packaging import save_package
from ictus.preprocessing import RAW_FIELDS
from tests.conftest import imbalanced_patients

VALID_PATIENT = PatientInput.model_config["json_schema_extra"]["examples"][0]
THRESHOLD = 0.3


@pytest.fixture(scope="module")
def package_dir(tmp_path_factory):
    train = imbalanced_patients(seed=0)
    pipeline = build_baseline().fit(train, train["stroke"])
    return save_package(
        pipeline[:-1], pipeline[-1], THRESHOLD, "logreg-test", tmp_path_factory.mktemp("pkg") / "p"
    )


@pytest.fixture
def client(monkeypatch, package_dir):
    monkeypatch.setenv("MLFLOW_MODEL_URI", str(package_dir))
    with TestClient(app) as c:  # the `with` runs the startup that loads the model
        yield c


@pytest.fixture
def client_without_model(monkeypatch):
    monkeypatch.delenv("MLFLOW_MODEL_URI", raising=False)
    with TestClient(app) as c:
        yield c


def error_locations(response):
    return [error["loc"] for error in response.json()["detail"]]


# --- health, model-info -------------------------------------------------------------------------


def test_health_says_the_model_is_loaded(client):
    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}


def test_health_stays_200_when_there_is_no_model(client_without_model):
    r = client_without_model.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "model_loaded": False}


def test_model_info_reports_version_threshold_fields_and_run_id(client):
    body = client.get("/model-info").json()

    assert body["version"] == "logreg-test"
    assert body["threshold"] == THRESHOLD
    assert set(body["fields"]) == set(RAW_FIELDS)
    assert isinstance(body["run_id"], str)


def test_model_info_run_id_comes_from_the_registry(monkeypatch, tmp_path, package_dir):
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.create_experiment("ictus", artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment("ictus")
    with mlflow.start_run() as run:
        mlflow.log_artifacts(str(package_dir), artifact_path="model_package")
    mlflow.register_model(f"runs:/{run.info.run_id}/model_package", "ictus")
    monkeypatch.setenv("MLFLOW_MODEL_URI", "models:/ictus/1")

    with TestClient(app) as c:
        assert c.get("/model-info").json()["run_id"] == run.info.run_id


# --- /predict, valid requests ---------------------------------------------------------------------


def test_predict_returns_probability_label_threshold_and_version(client):
    r = client.post("/predict", json=VALID_PATIENT)

    assert r.status_code == 200
    body = r.json()
    assert 0 <= body["probability"] <= 1
    assert body["label"] == int(body["probability"] >= THRESHOLD)
    assert body["threshold"] == THRESHOLD
    assert body["model_version"] == "logreg-test"


def test_predict_gives_the_same_probability_as_the_package_called_directly(client, package_dir):
    direct = mlflow.pyfunc.load_model(str(package_dir)).predict(
        pd.DataFrame([{**VALID_PATIENT, "age": 67.0, "avg_glucose_level": 228.69}])
    )

    body = client.post("/predict", json=VALID_PATIENT).json()

    assert body["probability"] == pytest.approx(direct["probability"].iloc[0])


def test_predict_accepts_integers_for_the_numeric_fields(client):
    patient = {**VALID_PATIENT, "age": 67, "avg_glucose_level": 100, "bmi": 30}
    assert client.post("/predict", json=patient).status_code == 200


@pytest.mark.parametrize("change", [{"bmi": None}, {"bmi": "omit"}])
def test_predict_accepts_a_null_or_absent_bmi(client, change):
    patient = {**VALID_PATIENT, **change}
    patient = {k: v for k, v in patient.items() if v != "omit"}
    assert client.post("/predict", json=patient).status_code == 200


def test_predict_accepts_non_binary_gender(client):
    r = client.post("/predict", json={**VALID_PATIENT, "gender": "non-binary"})
    assert r.status_code == 200
    assert 0 <= r.json()["probability"] <= 1


# --- /predict, invalid requests -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"age": -1}, "age"),
        ({"age": 250}, "age"),
        ({"avg_glucose_level": 0}, "avg_glucose_level"),
        ({"avg_glucose_level": 501}, "avg_glucose_level"),
        ({"bmi": 0}, "bmi"),
        ({"bmi": 101}, "bmi"),
        ({"hypertension": 2}, "hypertension"),
        ({"gender": "Robot"}, "gender"),
        ({"work_type": "Pirate"}, "work_type"),
    ],
)
def test_predict_rejects_invalid_values_naming_the_field(client, change, field):
    r = client.post("/predict", json={**VALID_PATIENT, **change})

    assert r.status_code == 422
    assert ["body", field] in error_locations(r)


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"age": "old"}, "age"),
        ({"avg_glucose_level": "high"}, "avg_glucose_level"),
        ({"bmi": "heavy"}, "bmi"),
        ({"hypertension": "yes"}, "hypertension"),
        ({"heart_disease": 0.5}, "heart_disease"),
        ({"gender": 1}, "gender"),
        ({"age": [40]}, "age"),
    ],
)
def test_predict_rejects_a_value_of_the_wrong_type_naming_the_field(client, change, field):
    r = client.post("/predict", json={**VALID_PATIENT, **change})

    assert r.status_code == 422
    assert ["body", field] in error_locations(r)


@pytest.mark.parametrize("body", [{}, [], "text"])
def test_predict_rejects_a_body_that_is_not_a_patient_object(client, body):
    assert client.post("/predict", json=body).status_code == 422


def test_predict_rejects_an_unknown_category_listing_the_allowed_values(client):
    r = client.post("/predict", json={**VALID_PATIENT, "work_type": "Pirate"})

    message = r.json()["detail"][0]["msg"]
    assert "Private" in message and "Never_worked" in message


@pytest.mark.parametrize("computed_field", ["bmi_missing", "high_glucose"])
def test_predict_rejects_the_fields_the_server_computes(client, computed_field):
    r = client.post("/predict", json={**VALID_PATIENT, computed_field: 1})

    assert r.status_code == 422
    assert ["body", computed_field] in error_locations(r)
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


def test_predict_rejects_a_missing_field(client):
    patient = {k: v for k, v in VALID_PATIENT.items() if k != "age"}
    r = client.post("/predict", json=patient)
    assert r.status_code == 422
    assert ["body", "age"] in error_locations(r)


# --- no model, model failure ----------------------------------------------------------------------


def test_predict_and_model_info_say_503_when_no_model_is_loaded(client_without_model):
    for r in (
        client_without_model.post("/predict", json=VALID_PATIENT),
        client_without_model.get("/model-info"),
    ):
        assert r.status_code == 503
        assert r.json() == {"detail": "Model not available"}


def test_a_model_uri_that_cannot_be_loaded_does_not_crash_the_startup(monkeypatch, tmp_path):
    monkeypatch.setenv("MLFLOW_MODEL_URI", str(tmp_path / "nothing-here"))

    with TestClient(app) as c:
        assert c.get("/health").json()["model_loaded"] is False
        assert c.post("/predict", json=VALID_PATIENT).status_code == 503


def test_a_failing_package_gives_a_generic_500_and_no_prediction(client, caplog):
    def broken(*args, **kwargs):
        raise RuntimeError("secret internal detail")

    client.app.state.model.predict = broken

    r = client.post("/predict", json=VALID_PATIENT)

    assert r.status_code == 500
    assert r.json() == {"detail": "Prediction failed"}
    assert "secret internal detail" not in r.text
    assert "secret internal detail" in caplog.text  # the cause is logged, not returned


# --- routes, Swagger, CORS (from T26) -------------------------------------------------------------


def test_unknown_route_is_json_404(client):
    r = client.get("/nope")
    assert r.status_code == 404
    assert r.json() == {"detail": "Not Found"}


def test_wrong_method_is_json_405(client):
    r = client.get("/predict")
    assert r.status_code == 405
    assert r.json() == {"detail": "Method Not Allowed"}


def test_swagger_lists_every_endpoint_with_a_predict_example(client):
    spec = client.get("/openapi.json").json()
    assert {"/health", "/model-info", "/predict"} <= set(spec["paths"])
    assert spec["components"]["schemas"]["PatientInput"]["examples"]


def test_cors_allows_listed_origin_only(client):
    headers = {"Access-Control-Request-Method": "POST"}
    ok = client.options("/predict", headers={**headers, "Origin": "http://localhost:8501"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:8501"
    other = client.options("/predict", headers={**headers, "Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in other.headers


# --- T32: every valid /predict call is stored ---------------------------------------------------


@pytest.fixture
def db(tmp_path):
    """An empty SQLite file (not in memory: TestClient uses threads) in place of Postgres."""
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    app.dependency_overrides[session_factory] = lambda: lambda: Session(engine)
    yield engine
    app.dependency_overrides.pop(session_factory)


def stored_rows(engine):
    with Session(engine) as session:
        return session.scalars(select(Prediction)).all()


def test_a_valid_call_stores_the_patient_and_the_answer(client, db):
    answer = client.post("/predict", json=VALID_PATIENT).json()

    (row,) = stored_rows(db)
    assert row.age == VALID_PATIENT["age"]
    assert row.smoking_status == VALID_PATIENT["smoking_status"]
    assert row.probability == answer["probability"]
    assert row.label == answer["label"]
    assert row.threshold == answer["threshold"]
    assert row.model_version == answer["model_version"]


def test_an_unknown_bmi_is_stored_as_null(client, db):
    client.post("/predict", json={**VALID_PATIENT, "bmi": None})

    assert stored_rows(db)[0].bmi is None


def test_an_invalid_call_stores_nothing(client, db):
    assert client.post("/predict", json={**VALID_PATIENT, "age": -1}).status_code == 422

    assert stored_rows(db) == []


def test_no_model_stores_nothing(client_without_model, db):
    assert client_without_model.post("/predict", json=VALID_PATIENT).status_code == 503

    assert stored_rows(db) == []


def test_a_database_failure_is_logged_and_the_prediction_is_still_returned(
    client, tmp_path, caplog
):
    empty = create_engine(f"sqlite:///{tmp_path / 'no_table.db'}")  # the table does not exist
    app.dependency_overrides[session_factory] = lambda: lambda: Session(empty)
    try:
        with caplog.at_level(logging.ERROR):
            r = client.post("/predict", json=VALID_PATIENT)
    finally:
        app.dependency_overrides.pop(session_factory)

    assert r.status_code == 200
    assert "probability" in r.json()
    assert "Could not store the prediction" in caplog.text


def test_a_missing_database_url_is_logged_and_the_prediction_is_still_returned(
    client, monkeypatch, caplog
):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    get_engine.cache_clear()  # cached: an engine built by an earlier test would hide this path

    with caplog.at_level(logging.ERROR):
        r = client.post("/predict", json=VALID_PATIENT)

    get_engine.cache_clear()
    assert r.status_code == 200
    assert "Could not store the prediction" in caplog.text


def test_the_engine_has_a_connect_timeout_and_checks_pooled_connections(monkeypatch):
    """A stalled or restarted Postgres must not hang /predict nor fail the first save after it."""
    seen = {}
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@db/x")
    monkeypatch.setattr(
        "api.main.create_engine", lambda url, **kwargs: seen.update(kwargs) or object()
    )
    get_engine.cache_clear()

    get_engine()
    get_engine.cache_clear()

    assert seen["pool_pre_ping"] is True
    assert seen["connect_args"]["connect_timeout"] <= 5
