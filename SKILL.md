---
name: relevant-priors-api
description: Use this skill when working on the relevant-priors radiology challenge in this repository. It covers how to build, evaluate, package, and improve a batched HTTP API that predicts whether prior imaging studies should be shown for a current study.
---

# Relevant Priors API Skill

Use this skill for any work in this repository tied to the `relevant-priors-v1` challenge.

## Objective

Build a public HTTP `POST` endpoint that:

- accepts the provided batched JSON format
- returns exactly one prediction for every prior study
- stays reliable under evaluator retries and larger hidden batches

Also produce:

- a code zip for submission
- an `experiments.md` write-up

## Non-Negotiables

- Request top-level fields are `challenge_id`, `schema_version`, `generated_at`, and `cases`.
- Each case contains `case_id`, `patient_id`, `patient_name`, `current_study`, and `prior_studies`.
- `current_study` and each prior both contain `study_id`, `study_description`, and `study_date`.
- Never omit a prior study from `predictions`.
- Each prediction must include the input `case_id` and prior `study_id`.
- Output field name must be `predicted_is_relevant` and its value must be `true` or `false`.
- Design for bulk inference across many cases in one request.
- Keep total request time comfortably below 360 seconds.

## Response Mapping Rule

For every `case` in `cases`:

- iterate every item in `prior_studies`
- emit one response object in `predictions`
- copy `case.case_id` to `prediction.case_id`
- copy `prior.study_id` to `prediction.study_id`
- compute a boolean for `prediction.predicted_is_relevant`

If a request contains `N` total prior studies across all cases, the response must contain exactly `N` predictions.

## Recommended Build Order

1. Create a schema-safe API contract.
2. Implement a deterministic baseline scorer.
3. Add unit tests for contract and coverage.
4. Add a local evaluation script for the public split.
5. Improve ranking logic only after the baseline is measurable.
6. Add deployment packaging and submission artifacts.

## Baseline Heuristic Guidance

Start with a transparent, fast heuristic. Good first-pass signals:

- exact or near-exact modality/body-part match between current and prior descriptions
- same study family with different contrast wording
- recency window
- de-prioritize clearly unrelated anatomy or modality pairs

Prefer normalized text features and rules before introducing heavier models.

## Reliability Guidance

- Log request id if present, plus case count and prior count.
- Cache normalized study-description parsing and pairwise relevance decisions.
- Process priors in-memory in batches.
- Fail closed only if necessary; contract completeness is more important than abstention.

## Evaluation Workflow

- Use the public labeled JSON for local iteration.
- Track:
  - exact contract validity
  - prediction coverage
  - accuracy on labeled priors
  - latency by request size
- Record every experiment and result in `experiments.md`.

## Packaging Workflow

Before submission, ensure the repo contains:

- runnable API server
- dependency manifest
- deployment instructions or config
- `experiments.md`
- zip-ready source tree without unnecessary large files

## When Extending This Skill

If the project grows, add references rather than bloating this file:

- `references/request-schema.md`
- `references/eval-plan.md`
- `references/deployment-notes.md`

Keep this skill focused on workflow and invariants.
