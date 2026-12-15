"""Request and response schemas. Field names are the dataset columns (docs/DECISIONS.md §4, §4b)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PatientInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",  # `bmi_missing` and `high_glucose` are computed by the server, not sent
        json_schema_extra={
            "examples": [
                {
                    "gender": "Female",
                    "age": 67,
                    "hypertension": 0,
                    "heart_disease": 1,
                    "ever_married": "Yes",
                    "work_type": "Private",
                    "Residence_type": "Urban",
                    "avg_glucose_level": 228.69,
                    "bmi": 36.6,
                    "smoking_status": "formerly smoked",
                }
            ]
        },
    )

    # "non-binary" is scored from the other variables only (DECISIONS §4b #5).
    gender: Literal["Male", "Female", "non-binary"]
    age: float = Field(ge=0, le=120)
    hypertension: Literal[0, 1]
    heart_disease: Literal[0, 1]
    ever_married: Literal["Yes", "No"]
    work_type: Literal["Private", "Self-employed", "Govt_job", "children", "Never_worked"]
    Residence_type: Literal["Urban", "Rural"]
    avg_glucose_level: float = Field(gt=0, le=500)  # mg/dL, sanity limit against typos
    # Null when unknown (DECISIONS §4b #1)
    bmi: float | None = Field(default=None, gt=0, le=100)
    smoking_status: Literal["formerly smoked", "never smoked", "smokes", "Unknown"]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool


class ModelInfo(BaseModel):
    version: str
    run_id: str  # MLflow run of the registered package; empty when it cannot be read
    threshold: float
    fields: list[str]


class PredictionResponse(BaseModel):
    probability: float = Field(ge=0, le=1)
    label: Literal[0, 1]
    threshold: float
    model_version: str
