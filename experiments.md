# Experiments

## Objective

Build a deterministic HTTP API for `relevant-priors-v1` that returns exactly one boolean prediction for every prior study in the request while staying comfortably inside the evaluator timeout budget.

## Final Approach

The final model is a rule-based scorer over normalized study descriptions plus study dates. It does not use external services or per-prior remote calls.

The scorer performs:

- modality detection from study-description tokens
- anatomy-family detection from study-description tokens
- laterality detection for unilateral versus bilateral studies
- token-overlap scoring after removing low-value words
- age-based recency adjustment
- targeted bonuses and penalties for a few high-value clinical workflow patterns

The final heuristic especially tries to handle:

- cross-modality neuro comparisons
- mammography and breast ultrasound families
- laterality mismatches such as right-breast current study versus left-breast prior
- spine subregion mismatches such as cervical versus lumbar studies
- cardiac/chest relationships without over-broadly marking all chest-adjacent exams as relevant

## Final Scoring Parameters

These values are now explicit in [app/config.py](/Users/swooshie/Desktop/User/Aditya/Personal/Learn/new-lantern/app/config.py):

- same modality bonus: `2.0`
- CT/MR cross-modality bonus: `0.25`
- anatomy overlap bonus: `2.5`
- anatomy mismatch penalty: `3.0`
- token-overlap multiplier: `3.0`
- weak CT/MR same-family penalty: `1.0`
- same-contrast bonus: `0.25`
- unilateral laterality mismatch penalty: `4.0`
- bilateral bonus: `0.5`
- recency bonus within 1 year: `1.0`
- recency bonus within 3 years: `0.5`
- staleness penalty after 8 years: `0.25`
- NM unrelated cross-modality penalty: `2.0`
- low-overlap cross-modality penalty: `1.0`
- spine subregion mismatch penalty: `2.0`
- breast cross-modality bonus: `1.0`
- cardiac/chest bonus: `1.25`
- default threshold: `3.0`
- stricter threshold for CT/MR same-family cross-modality pairs: `3.5`

These values were selected by iterating on the public split and checking whether targeted rule changes improved aggregate accuracy without breaking coverage or the sample contract behavior.

## Public-Split Results

Public dataset facts:

- `996` cases
- `27,614` labeled prior studies
- positive rate about `23.78%`

Measured results during iteration:

- baseline v0: `0.853263`
- stricter cross-modality v1: `0.850619`
- parser and anatomy improvements v2: `0.910227`
- final tuned heuristic v3: `0.922612`

Final public-split coverage:

- predictions returned: `27,614 / 27,614`
- missing predictions: `0`

## What Improved The Score

The biggest improvement did not come from threshold tuning. It came from parsing the study descriptions more accurately.

High-value changes:

- recognizing mammography-related tokens such as `MAM`, `MAMMOGRAPHY`, and `TOMO`
- recognizing echo studies as ultrasound/cardiac rather than leaving them unclassified
- mapping breast ultrasound descriptions into the breast family even when the token `BREAST` was inconsistent
- identifying ribs as chest-related
- identifying renal and kidney studies as abdomen-related
- treating opposite-side unilateral breast comparisons as non-relevant by default
- penalizing cervical-versus-lumbar spine comparisons despite both being in the broader spine family

## Workflow-Aware Error Analysis

Two error types matter differently for radiologist workflow.

False positives:

- likely cost is wasted reading time and visual clutter
- examples include unrelated same-modality CT studies such as chest versus abdomen/pelvis, opposite-side breast priors, and mismatched spine subregions
- these are annoying but usually safer than hiding a useful prior

False negatives:

- likely cost is hiding a clinically useful comparison study
- examples include breast cross-modality priors, chest/cardiac relationships, and renal/abdomen follow-up chains
- these are more concerning because they can remove useful historical context from the reading workflow

During tuning, I biased the rules to reduce high-volume false positives where the anatomy was clearly different, while preserving recall for clinically plausible follow-up families like breast and renal workups.

## Tests And Reproducibility

The repository now includes scorer-level regression tests in [tests/test_scorer.py](/Users/swooshie/Desktop/User/Aditya/Personal/Learn/new-lantern/tests/test_scorer.py) for:

- exact identical-prior matches
- the sample cross-modality neuro example
- opposite-side breast priors
- breast cross-modality relevance
- spine subregion mismatches
- cardiac-to-chest negative cases

This makes the final heuristic more auditable than relying only on aggregate public accuracy.

## Next Improvements

If I were continuing beyond this baseline, I would do the following:

- build a small offline evaluation report broken down by modality pair, anatomy family, and laterality
- split the public data into tuning and holdout folds instead of iterating on one aggregate public score
- add more structured parsing for anatomy subregions and vascular studies
- consider a lightweight learned reranker only after preserving the current latency and full-coverage guarantees
