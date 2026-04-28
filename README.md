# Relevant Priors API

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API endpoint is `POST /predict`.

## Test

```bash
pytest
```

## Evaluate On Public Split

```bash
python3 scripts/evaluate_public.py
```

## Build Submission Zip

```bash
python3 scripts/build_submission_zip.py
```
