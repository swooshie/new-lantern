from __future__ import annotations

import json
from pathlib import Path
import sys

from starlette.requests import Request


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PATH = ROOT / "relevant_priors_public.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import predict
from app.models import PredictRequest


def fake_request() -> Request:
    scope = {
        "type": "http",
        "headers": [],
        "method": "POST",
        "path": "/predict",
    }
    return Request(scope)


def main() -> None:
    payload = json.loads(PUBLIC_PATH.read_text())
    request_payload = {
        "challenge_id": payload["challenge_id"],
        "schema_version": payload["schema_version"],
        "generated_at": payload.get("generated_at"),
        "cases": payload["cases"],
    }
    parsed = PredictRequest.model_validate(request_payload)
    response = predict(parsed, fake_request())

    truth_map = {
        (item["case_id"], item["study_id"]): item["is_relevant_to_current"]
        for item in payload["truth"]
    }
    prediction_map = {
        (item.case_id, item.study_id): item.predicted_is_relevant
        for item in response.predictions
    }

    missing = len(truth_map.keys() - prediction_map.keys())
    extra = len(prediction_map.keys() - truth_map.keys())
    correct = sum(
        1
        for key, expected in truth_map.items()
        if prediction_map.get(key) == expected
    )
    incorrect = len(truth_map) - correct + extra
    accuracy = correct / (correct + incorrect)

    print(f"cases={len(payload['cases'])}")
    print(f"truth_count={len(truth_map)}")
    print(f"predictions={len(prediction_map)}")
    print(f"missing_predictions={missing}")
    print(f"extra_predictions={extra}")
    print(f"correct={correct}")
    print(f"incorrect={incorrect}")
    print(f"accuracy={accuracy:.6f}")


if __name__ == "__main__":
    main()
