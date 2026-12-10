"""T26: FastAPI skeleton (/health, /model-info, dummy /predict, CORS, Swagger)."""

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.schemas import PatientInput

client = TestClient(app)

VALID_PATIENT = PatientInput.model_config["json_schema_extra"]["examples"][0]


def test_health_is_ok_and_reports_model_unavailable():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "model_loaded": False}


def test_model_info_says_dummy_and_lists_fields():
    body = client.get("/model-info").json()
    assert "dummy" in body["version"]
    assert 0 < body["threshold"] < 1
    assert set(body["fields"]) == set(PatientInput.model_fields)


def test_predict_dummy_accepts_valid_patient_and_null_bmi():
    for patient in (VALID_PATIENT, {**VALID_PATIENT, "bmi": None}):
        r = client.post("/predict", json=patient)
        assert r.status_code == 200
        body = r.json()
        assert body["label"] in (0, 1)
        assert "dummy" in body["model_version"]


@pytest.mark.parametrize(
    "change",
    [{"age": -1}, {"age": 200}, {"gender": "Robot"}, {"hypertension": 2}, {"avg_glucose_level": 0}],
)
def test_predict_rejects_invalid_input(change):
    assert client.post("/predict", json={**VALID_PATIENT, **change}).status_code == 422


def test_unknown_route_is_json_404():
    r = client.get("/nope")
    assert r.status_code == 404
    assert r.json() == {"detail": "Not Found"}


def test_swagger_lists_every_endpoint_with_a_predict_example():
    spec = client.get("/openapi.json").json()
    assert {"/health", "/model-info", "/predict"} <= set(spec["paths"])
    assert spec["components"]["schemas"]["PatientInput"]["examples"]


def test_cors_allows_listed_origin_only():
    headers = {"Access-Control-Request-Method": "POST"}
    ok = client.options("/predict", headers={**headers, "Origin": "http://localhost:8501"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:8501"
    other = client.options("/predict", headers={**headers, "Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in other.headers
