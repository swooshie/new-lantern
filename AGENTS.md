# Project Instructions

## Scope

This repository is for the `relevant-priors-v1` take-home challenge:

- Build an HTTP `POST` endpoint that accepts batched radiology cases.
- Return one boolean relevance prediction for every prior study.
- Prepare three submission artifacts:
  - reachable endpoint URL
  - zip of the full codebase
  - markdown experiments write-up

## API Contract

The request body contains:

- `challenge_id`
- `schema_version`
- `generated_at`
- `cases`

Each item in `cases` contains:

- `case_id`
- `patient_id`
- `patient_name`
- `current_study`
- `prior_studies`

`current_study` contains:

- `study_id`
- `study_description`
- `study_date`

Each item in `prior_studies` contains:

- `study_id`
- `study_description`
- `study_date`

The response body must be:

- `predictions`: array of objects with
  - `case_id`
  - `study_id`
  - `predicted_is_relevant`

Response rules:

- Return exactly one prediction per prior study from the input.
- Use the input case's `case_id` and the prior study's `study_id`.
- `predicted_is_relevant` must always be a boolean.
- Input cases may be batched; do not assume one case per request.

## Local Evaluation Data

The repository currently includes:

- `relevant_priors_public.json` at the repo root

Observed dataset facts from that file:

- top-level keys: `challenge_id`, `schema_version`, `split`, `case_count`, `cases`, `truth_count`, `truth`
- `challenge_id`: `relevant-priors-v1`
- `schema_version`: `1`
- `split`: `public`
- `case_count`: `996`
- `truth_count`: `27,614`
- request-style payload is under `cases`
- labels are provided separately under `truth`
- each truth row contains `case_id`, `study_id`, and `is_relevant_to_current`
- positive labels: `6,567`
- negative labels: `21,047`
- positive rate: about `23.78%`
- `generated_at` is not present at the top level of this local eval file; do not over-constrain validation around it for local tooling

Implementation implications:

- local evaluation should join predictions to `truth` by `case_id + study_id`
- contract tests should verify one prediction for every prior study in `cases`
- a naive always-false baseline would likely reach about `76.22%` on this public split
- app startup should not eagerly parse the full public file unless needed for evaluation scripts

## Accuracy And Evaluation Notes

Scoring rule:

- `accuracy = correct_predictions / (correct_predictions + incorrect_predictions)`
- skipped previous examinations count as incorrect

Evaluation setup:

- public local eval uses the labeled public split for iteration and debugging
- public local eval size is `996` cases and `27,614` labeled previous exams
- the browser quick check uses only `10` public cases
- the browser quick check is only a contract/smoke test, not the final score
- the final leaderboard and grading use a separate hidden private split

Engineering implications:

- prediction coverage is part of accuracy, not just schema correctness
- local scripts should report both missing predictions and final accuracy
- passing the 10-case browser check does not validate model quality on the real evaluation

## Primary Goal

Optimize for correctness first, then evaluator reliability:

- never skip a prior study in the response
- keep end-to-end latency well below the 360 second evaluator timeout
- support batched requests with many cases and many priors
- log enough request metadata to debug evaluator calls quickly

## Working Rules

- Prefer a simple, deterministic baseline before adding model complexity.
- Treat `case_id + study_id` prediction coverage as mandatory.
- Keep inference batched at the case level, not one network/model call per prior.
- Cache repeated computations for current/prior study pairs.
- Make the service easy to run locally and easy to deploy publicly.

## Expected Project Shape

Unless later requirements force a different stack, prefer:

- `app/` for API and prediction code
- `tests/` for schema and scoring tests
- `data/` for local public-eval inputs or small fixtures
- `artifacts/` for generated write-up drafts or packaging helpers

## Implementation Priorities

1. Define the request/response schema and validation.
2. Implement a fast baseline relevance heuristic.
3. Add local evaluation tooling against the public JSON split.
4. Add logging, caching, and timeout-safe batching.
5. Package for deployment and final submission.

## Definition Of Done

The project is not done until all of the following exist:

- API endpoint implementation
- local tests for response contract and prediction coverage
- local evaluation script
- deployment-ready entrypoint/config
- `experiments.md`
- reproducible code archive generation

## Agent Notes

- If the user asks to improve accuracy, preserve the contract and latency budget.
- If the user asks to host/deploy, prefer the least-friction option that yields a public HTTPS URL.
- Do not introduce external services that create one-call-per-prior latency amplification.
