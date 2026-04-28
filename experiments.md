# Experiments

## Baseline v0

- Approach: deterministic text heuristic using modality, anatomy keywords, token overlap, and study recency.
- Goal: establish a fast, schema-safe baseline before any heavier modeling.
- Public eval result: `23,562 / 27,614` correct, `0.853263` accuracy.
- Coverage result: `27,614 / 27,614` predictions returned, with `0` missing predictions.
- Notes: this baseline already clears the naive always-false baseline by a meaningful margin while staying fully deterministic and fast.

## Baseline v1

- Change: tightened cross-modality `CT`/`MR` matching so same-region but weak textual overlap is less likely to be marked relevant.
- Motivation: align better with the challenge example where `MRI BRAIN ...` and `CT HEAD ...` should return `false`.
- Example result: sample case now returns `true` for the identical prior and `false` for `CT HEAD WITHOUT CNTRST`.
- Public eval result: `23,489 / 27,614` correct, `0.850619` accuracy.
- Takeaway: this fix improves the example behavior but slightly hurts aggregate public accuracy, so it should be kept only if we value stricter example alignment over the current leaderboard proxy.

## Baseline v2

- Change: expanded modality and anatomy parsing for mammography, breast ultrasound, echo, ribs/chest, kidneys/renal, and common abbreviation variants; also made same-modality anatomy mismatches more costly.
- Public eval result: `25,135 / 27,614` correct, `0.910227` accuracy.
- Takeaway: better parsing mattered more than threshold tweaking. The main gain came from recognizing high-frequency study families that were previously falling into `None` buckets.

## Baseline v3

- Change: trimmed overly broad neuro/cardiac generalization, made unilateral side mismatches much stricter, and added targeted rules for opposite-side breast studies plus mismatched spine segments.
- Public eval result: `25,477 / 27,614` correct, `0.922612` accuracy.
- Coverage result: `27,614 / 27,614` predictions returned, with `0` missing predictions.
- Takeaway: targeted structural rules on laterality and anatomy subregions improved precision without giving up the recall gains from v2.

## Next Improvements

- inspect the public-split error distribution by modality and anatomy family
- expand study-description normalization for abbreviations and misspellings
- tune thresholds with held-out public folds instead of a single manual cutoff
- test lightweight retrieval or pairwise classification only if latency remains safe
