from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class Study(BaseModel):
    study_id: str
    study_description: str
    study_date: date


class Case(BaseModel):
    case_id: str
    patient_id: str
    patient_name: str
    current_study: Study
    prior_studies: list[Study]


class PredictRequest(BaseModel):
    challenge_id: str = Field(..., pattern=r"^relevant-priors-v1$")
    schema_version: int = Field(..., ge=1)
    generated_at: datetime | None = None
    cases: list[Case]


class Prediction(BaseModel):
    case_id: str
    study_id: str
    predicted_is_relevant: bool


class PredictResponse(BaseModel):
    predictions: list[Prediction]
