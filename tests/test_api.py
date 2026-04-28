from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_returns_one_prediction_per_prior() -> None:
    payload = {
        "challenge_id": "relevant-priors-v1",
        "schema_version": 1,
        "generated_at": "2026-04-16T12:00:00.000Z",
        "cases": [
            {
                "case_id": "1001016",
                "patient_id": "606707",
                "patient_name": "Andrews, Micheal",
                "current_study": {
                    "study_id": "3100042",
                    "study_description": "MRI BRAIN STROKE LIMITED WITHOUT CONTRAST",
                    "study_date": "2026-03-08",
                },
                "prior_studies": [
                    {
                        "study_id": "2453245",
                        "study_description": "MRI BRAIN STROKE LIMITED WITHOUT CONTRAST",
                        "study_date": "2020-03-08",
                    },
                    {
                        "study_id": "992654",
                        "study_description": "CT HEAD WITHOUT CNTRST",
                        "study_date": "2021-03-08",
                    },
                ],
            }
        ],
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert len(body["predictions"]) == 2
    assert {item["study_id"] for item in body["predictions"]} == {"2453245", "992654"}
    assert all(item["case_id"] == "1001016" for item in body["predictions"])
    assert all(isinstance(item["predicted_is_relevant"], bool) for item in body["predictions"])


def test_predict_rejects_wrong_challenge_id() -> None:
    payload = {
        "challenge_id": "wrong",
        "schema_version": 1,
        "generated_at": None,
        "cases": [],
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
