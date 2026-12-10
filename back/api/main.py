"""FastAPI app. Uses a DUMMY model until the MLflow package exists (T27 replaces it)."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings

from api.schemas import HealthResponse, ModelInfo, PatientInput, PredictionResponse

DUMMY_VERSION = "dummy-0 (not a real model)"
DUMMY_THRESHOLD = 0.5
DUMMY_PROBABILITY = 0.05  # roughly the dataset base rate; carries no information about the patient


class Settings(BaseSettings):
    cors_origins: str = "http://localhost:8501"  # comma-separated, from CORS_ORIGINS in .env


app = FastAPI(
    title="Ictus API",
    description="Stroke classification prototype. Classification of a profile, not a proven future "
    "risk. Never send real patient data.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in Settings().cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", summary="Liveness and model availability")
def health() -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=False)


@app.get("/model-info", summary="Model version, decision threshold and input fields")
def model_info() -> ModelInfo:
    return ModelInfo(
        version=DUMMY_VERSION,
        threshold=DUMMY_THRESHOLD,
        fields=list(PatientInput.model_fields),
    )


@app.post("/predict", summary="Classify one patient profile (dummy until T27)")
def predict(patient: PatientInput) -> PredictionResponse:
    return PredictionResponse(
        probability=DUMMY_PROBABILITY,
        label=int(DUMMY_PROBABILITY >= DUMMY_THRESHOLD),
        threshold=DUMMY_THRESHOLD,
        model_version=DUMMY_VERSION,
    )
