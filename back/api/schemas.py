"""Request and response schemas. Field names are the dataset columns (docs/DECISIONS.md §4, §4b)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PatientInput(BaseModel):
    model_config = ConfigDict(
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
        }
    )

    # "Other" is accepted: the model scores it from the other variables only (DECISIONS §4b #5).
    gender: Literal["Male", "Female", "Other"]
    age: float = Field(ge=0, le=120)
    hypertension: Literal[0, 1]
    heart_disease: Literal[0, 1]
    ever_married: Literal["Yes", "No"]
    work_type: Literal["Private", "Self-employed", "Govt_job", "children", "Never_worked"]
    Residence_type: Literal["Urban", "Rural"]
    avg_glucose_level: float = Field(gt=0)
    # Null when unknown (DECISIONS §4b #1)
    bmi: float | None = Field(default=None, gt=0)
    smoking_status: Literal["formerly smoked", "never smoked", "smokes", "Unknown"]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool


class ModelInfo(BaseModel):
    version: str
    threshold: float
    fields: list[str]


class PredictionResponse(BaseModel):
    probability: float = Field(ge=0, le=1)
    label: Literal[0, 1]
    threshold: float
    model_version: str
