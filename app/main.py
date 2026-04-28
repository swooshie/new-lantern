from __future__ import annotations

import logging

from fastapi import FastAPI, Request

from app.models import PredictRequest, PredictResponse, Prediction
from app.scorer import predict_relevance


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("relevant_priors_api")

app = FastAPI(title="Relevant Priors API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request) -> PredictResponse:
    request_id = request.headers.get("x-request-id", "-")
    case_count = len(payload.cases)
    prior_count = sum(len(case.prior_studies) for case in payload.cases)
    logger.info("predict request_id=%s cases=%s priors=%s", request_id, case_count, prior_count)

    predictions: list[Prediction] = []
    for case in payload.cases:
        current = case.current_study
        for prior in case.prior_studies:
            predictions.append(
                Prediction(
                    case_id=case.case_id,
                    study_id=prior.study_id,
                    predicted_is_relevant=predict_relevance(
                        current_description=current.study_description,
                        current_date=current.study_date,
                        prior_description=prior.study_description,
                        prior_date=prior.study_date,
                    ),
                )
            )

    return PredictResponse(predictions=predictions)
