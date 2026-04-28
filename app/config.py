from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScoringConfig:
    same_modality_bonus: float = 2.0
    ct_mr_cross_modality_bonus: float = 0.25
    anatomy_overlap_bonus: float = 2.5
    anatomy_mismatch_penalty: float = 3.0
    token_overlap_multiplier: float = 3.0
    weak_cross_modality_penalty: float = 1.0
    weak_cross_modality_overlap_threshold: float = 0.5
    same_contrast_bonus: float = 0.25
    unilateral_mismatch_penalty: float = 4.0
    bilateral_bonus: float = 0.5
    recency_1y_bonus: float = 1.0
    recency_3y_bonus: float = 0.5
    staleness_penalty: float = 0.25
    staleness_threshold_days: int = 8 * 365
    nm_cross_modality_penalty: float = 2.0
    low_overlap_cross_modality_penalty: float = 1.0
    low_overlap_threshold: float = 0.2
    spine_subregion_mismatch_penalty: float = 2.0
    breast_cross_modality_bonus: float = 1.0
    cardiac_chest_bonus: float = 1.25
    default_threshold: float = 3.0
    ct_mr_cross_modality_threshold: float = 3.5


DEFAULT_SCORING_CONFIG = ScoringConfig()
