"""FastAPI app: serves the MLflow model package named in MLFLOW_MODEL_URI (docs/tech.md section 3).

The package is loaded once at startup. If it cannot be loaded the API still starts: /health says
`model_loaded: false` and /predict and /model-info answer 503, never a made-up prediction.
"""

import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Annotated

import mlflow
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from api.db.models import Prediction
from api.db.settings import database_url
from api.schemas import HealthResponse, ModelInfo, PatientInput, PredictionResponse

log = logging.getLogger(__name__)
NUMERIC_FIELDS = ("age", "avg_glucose_level", "bmi")  # the package refuses integers for these


class Settings(BaseSettings):
    cors_origins: str = "http://localhost:8501"  # comma-separated, from CORS_ORIGINS in .env
    mlflow_model_uri: str = ""  # from MLFLOW_MODEL_URI, e.g. models:/ictus/1


def registry_run_id(uri: str, package) -> str:
    """Run id of the registered version (the package does not store it). Empty if unknown."""
    try:
        if uri.startswith("models:/"):
            name, version = uri.removeprefix("models:/").split("/")[:2]
            return mlflow.MlflowClient().get_model_version(name, version).run_id
    except Exception:
        log.exception("Could not read the run id of %s from the registry", uri)
        return ""
    return package.metadata.run_id or ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = None
    app.state.run_id = ""
    uri = Settings().mlflow_model_uri
    if uri:
        try:
            app.state.model = mlflow.pyfunc.load_model(uri)
            app.state.run_id = registry_run_id(uri, app.state.model)
        except Exception:
            log.exception("Could not load the model package %s", uri)
    else:
        log.warning("MLFLOW_MODEL_URI is not set: no model loaded")
    yield


app = FastAPI(
    title="Ictus API",
    description="Stroke classification prototype. Classification of a profile, not a proven future "
    "risk. Never send real patient data.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in Settings().cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


def loaded_model(request: Request):
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Model not available")
    return model


Model = Annotated[mlflow.pyfunc.PyFuncModel, Depends(loaded_model)]


@lru_cache
def get_engine():
    # The audit trail must never hide the prediction: fail fast on a stalled database, and test a
    # pooled connection before use so the first save after a Postgres restart does not fail.
    return create_engine(database_url(), pool_pre_ping=True, connect_args={"connect_timeout": 3})


def session_factory() -> Callable[[], Session]:
    """Lazy on purpose: a missing or broken database must fail inside the save, not the request."""
    return lambda: Session(get_engine())


NewSession = Annotated[Callable[[], Session], Depends(session_factory)]


@app.get("/health", summary="Liveness and model availability")
def health(request: Request) -> HealthResponse:
    return HealthResponse(
        status="ok", model_loaded=getattr(request.app.state, "model", None) is not None
    )


@app.get("/model-info", summary="Model version, run id, decision threshold and input fields")
def model_info(request: Request, model: Model) -> ModelInfo:
    return ModelInfo(
        version=model.metadata.metadata["model_version"],
        run_id=request.app.state.run_id,
        threshold=model.metadata.metadata["threshold"],
        fields=list(PatientInput.model_fields),
    )


@app.post("/predict", summary="Classify one patient profile")
def predict(patient: PatientInput, model: Model, new_session: NewSession) -> PredictionResponse:
    row = patient.model_dump()
    for field in NUMERIC_FIELDS:
        row[field] = float("nan") if row[field] is None else float(row[field])
    try:
        result = model.predict(pd.DataFrame([row])).iloc[0]
    except Exception:
        log.exception("The model package failed on a valid request")
        raise HTTPException(status_code=500, detail="Prediction failed") from None
    response = PredictionResponse(
        probability=float(result["probability"]),
        label=int(result["label"]),
        threshold=float(result["threshold"]),
        model_version=model.metadata.metadata["model_version"],
    )
    try:  # the audit trail must never hide the prediction
        with new_session() as session:
            session.add(Prediction(**patient.model_dump(), **response.model_dump()))
            session.commit()
    except Exception:
        log.exception("Could not store the prediction")
    return response
