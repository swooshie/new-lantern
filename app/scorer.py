from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from functools import lru_cache
import re

from app.config import DEFAULT_SCORING_CONFIG, ScoringConfig


TOKEN_RE = re.compile(r"[A-Z0-9]+")

MODALITY_MAP = {
    "CT": "CT",
    "CTA": "CT",
    "MRI": "MR",
    "MRA": "MR",
    "MR": "MR",
    "US": "US",
    "ULTRASOUND": "US",
    "XR": "XR",
    "XRAY": "XR",
    "X-RAY": "XR",
    "RAD": "XR",
    "NM": "NM",
    "PET": "PET",
    "MAMMO": "MG",
    "MAM": "MG",
    "MAMMOGRAM": "MG",
    "MAMMOGRAPHY": "MG",
    "TOMO": "MG",
    "MG": "MG",
    "ECHO": "US",
    "TTE": "US",
    "TEE": "US",
    "ULTRASOUND": "US",
    "DEXA": "DEXA",
    "DXA": "DEXA",
    "FL": "FL",
    "IR": "IR",
}

ANATOMY_GROUPS = {
    "NEURO": {
        "BRAIN",
        "HEAD",
        "SKULL",
        "CSPINE",
        "CERVICAL",
        "NECK",
        "STROKE",
        "SINUS",
        "SINUSES",
        "MAXFACIAL",
    },
    "SPINE": {
        "SPINE",
        "LSPINE",
        "TSPINE",
        "CSPINE",
        "LUMBAR",
        "THORACIC",
        "SACRUM",
    },
    "CHEST": {
        "CHEST",
        "LUNG",
        "THORAX",
        "RIB",
        "RIBS",
    },
    "CARDIAC": {
        "CARDIAC",
        "HEART",
        "CORONARY",
        "MYO",
        "SPECT",
        "STRESS",
        "ECHO",
        "TTE",
        "TEE",
        "TRANSTHORAC",
        "TRANSESOPHAGEAL",
    },
    "ABDOMEN": {
        "ABDOMEN",
        "ABD",
        "LIVER",
        "PANCREAS",
        "GALLBLADDER",
        "RENAL",
        "KIDNEY",
        "KIDNEYS",
        "AORTA",
    },
    "PELVIS": {
        "PELVIS",
        "PELVIC",
        "UTERUS",
        "OVARY",
        "PROSTATE",
        "BLADDER",
    },
    "MSK": {
        "SHOULDER",
        "ELBOW",
        "WRIST",
        "HAND",
        "HIP",
        "KNEE",
        "ANKLE",
        "FOOT",
        "FEMUR",
        "TIBIA",
        "FIBULA",
        "HUMERUS",
        "LEG",
        "LEGS",
        "ARM",
        "ARMS",
        "EXTREM",
        "EXTREMITY",
        "EXTREMITIES",
        "UE",
        "LE",
    },
    "BREAST": {
        "BREAST",
        "MAMMO",
        "MAM",
        "MAMMOGRAM",
        "MAMMOGRAPHY",
        "TOMO",
        "CAD",
        "STEREO",
        "BIOPSY",
    },
}

LATERALITY_TOKENS = {
    "LEFT": {"LEFT", "LT", "L"},
    "RIGHT": {"RIGHT", "RT", "R"},
    "BILATERAL": {"BILATERAL", "BILAT", "BI"},
}

STOPWORDS = {
    "WITH",
    "WITHOUT",
    "AND",
    "OR",
    "WO",
    "W",
    "CNTRST",
    "CONTRAST",
    "LIMITED",
    "COMPLETE",
    "REST",
    "STR",
    "SCREENING",
}

SPINE_REGION_TOKENS = {
    "CERVICAL": {"CERVICAL", "CERVICL", "CSPINE"},
    "THORACIC": {"THORACIC", "TSPINE"},
    "LUMBAR": {"LUMBAR", "LSPINE", "LUM", "LS"},
    "SACRAL": {"SACRUM", "SACRAL"},
}


@dataclass(frozen=True)
class StudyFeatures:
    raw: str
    normalized: str
    tokens: frozenset[str]
    modality: str | None
    anatomy: frozenset[str]
    contrast_state: str | None
    laterality: frozenset[str]


def _normalize_text(text: str) -> str:
    return " ".join(TOKEN_RE.findall(text.upper()))


@lru_cache(maxsize=8192)
def parse_study_description(description: str) -> StudyFeatures:
    normalized = _normalize_text(description)
    tokens = frozenset(normalized.split())
    modality = next((mapped for token, mapped in MODALITY_MAP.items() if token in tokens), None)

    anatomy_hits = {
        name
        for name, group_tokens in ANATOMY_GROUPS.items()
        if tokens.intersection(group_tokens)
    }
    laterality_hits = {
        name
        for name, side_tokens in LATERALITY_TOKENS.items()
        if tokens.intersection(side_tokens)
    }

    contrast_state = None
    if "WITHOUT" in tokens or "WO" in tokens:
        contrast_state = "WITHOUT"
    elif "WITH" in tokens or "W" in tokens:
        contrast_state = "WITH"

    if modality == "US" and "BREAST" not in anatomy_hits:
        breast_like_tokens = {"MAM", "MAMMO", "DIAG", "TARGET", "SCREEN", "TOMO", "CAD"}
        non_breast_us_tokens = {
            "ABDOMINAL",
            "ABDOMEN",
            "THYROID",
            "KIDNEY",
            "KIDNEYS",
            "RENAL",
            "PELVIS",
            "PELVIC",
            "SCROTUM",
            "OB",
            "TRANSVAGINAL",
        }
        if tokens.intersection(breast_like_tokens) and not tokens.intersection(non_breast_us_tokens):
            anatomy_hits.add("BREAST")

    if "RIB" in tokens or "RIBS" in tokens:
        anatomy_hits.add("CHEST")

    return StudyFeatures(
        raw=description,
        normalized=normalized,
        tokens=tokens,
        modality=modality,
        anatomy=frozenset(anatomy_hits),
        contrast_state=contrast_state,
        laterality=frozenset(laterality_hits),
    )


def _days_between(current_date: date, prior_date: date) -> int:
    return abs((current_date - prior_date).days)


def _token_overlap_score(current_tokens: frozenset[str], prior_tokens: frozenset[str]) -> float:
    filtered_current = current_tokens - STOPWORDS
    filtered_prior = prior_tokens - STOPWORDS
    if not filtered_current or not filtered_prior:
        return 0.0
    overlap = len(filtered_current.intersection(filtered_prior))
    return overlap / max(1, min(len(filtered_current), len(filtered_prior)))


def predict_relevance(
    current_description: str,
    current_date: date,
    prior_description: str,
    prior_date: date,
    config: ScoringConfig = DEFAULT_SCORING_CONFIG,
) -> bool:
    current = parse_study_description(current_description)
    prior = parse_study_description(prior_description)

    opposite_unilateral_breast = (
        "BREAST" in current.anatomy
        and "BREAST" in prior.anatomy
        and "BILATERAL" not in current.laterality
        and "BILATERAL" not in prior.laterality
        and current.laterality
        and prior.laterality
        and current.laterality != prior.laterality
    )
    if opposite_unilateral_breast:
        return False

    if current.normalized == prior.normalized:
        return True

    score = 0.0

    if current.modality and current.modality == prior.modality:
        score += config.same_modality_bonus
    elif {current.modality, prior.modality} <= {"CT", "MR"} and current.modality and prior.modality:
        score += config.ct_mr_cross_modality_bonus

    anatomy_overlap = current.anatomy.intersection(prior.anatomy)
    if anatomy_overlap:
        score += config.anatomy_overlap_bonus
    elif current.anatomy and prior.anatomy:
        score -= config.anatomy_mismatch_penalty

    token_overlap = _token_overlap_score(current.tokens, prior.tokens)
    score += token_overlap * config.token_overlap_multiplier

    same_family_cross_modality = (
        current.modality != prior.modality
        and {current.modality, prior.modality} <= {"CT", "MR"}
        and bool(anatomy_overlap)
    )
    if same_family_cross_modality and token_overlap < config.weak_cross_modality_overlap_threshold:
        score -= config.weak_cross_modality_penalty

    if current.contrast_state and prior.contrast_state and current.contrast_state == prior.contrast_state:
        score += config.same_contrast_bonus

    same_unilateral_family = (
        bool(current.anatomy.intersection({"BREAST", "MSK"}))
        and bool(prior.anatomy.intersection({"BREAST", "MSK"}))
    )
    if same_unilateral_family:
        current_sides = current.laterality - {"BILATERAL"}
        prior_sides = prior.laterality - {"BILATERAL"}
        if current_sides and prior_sides and current_sides != prior_sides:
            score -= config.unilateral_mismatch_penalty
        elif "BILATERAL" in current.laterality or "BILATERAL" in prior.laterality:
            score += config.bilateral_bonus

    age_days = _days_between(current_date, prior_date)
    if age_days <= 365:
        score += config.recency_1y_bonus
    elif age_days <= 3 * 365:
        score += config.recency_3y_bonus
    elif age_days > config.staleness_threshold_days:
        score -= config.staleness_penalty

    if current.modality == "NM" and prior.modality in {"CT", "MR", "XR"} and not anatomy_overlap:
        score -= config.nm_cross_modality_penalty

    if token_overlap < config.low_overlap_threshold and not anatomy_overlap and current.modality != prior.modality:
        score -= config.low_overlap_cross_modality_penalty

    if "SPINE" in current.anatomy and "SPINE" in prior.anatomy:
        current_spine_regions = {
            name for name, region_tokens in SPINE_REGION_TOKENS.items() if current.tokens.intersection(region_tokens)
        }
        prior_spine_regions = {
            name for name, region_tokens in SPINE_REGION_TOKENS.items() if prior.tokens.intersection(region_tokens)
        }
        if current_spine_regions and prior_spine_regions and current_spine_regions.isdisjoint(prior_spine_regions):
            score -= config.spine_subregion_mismatch_penalty

    breast_cross_modality = (
        "BREAST" in current.anatomy
        and "BREAST" in prior.anatomy
        and current.modality != prior.modality
    )
    if breast_cross_modality:
        score += config.breast_cross_modality_bonus

    cardiac_chest_link = (
        bool(current.anatomy.intersection({"CARDIAC", "CHEST"}))
        and bool(prior.anatomy.intersection({"CARDIAC", "CHEST"}))
    )
    if cardiac_chest_link:
        score += config.cardiac_chest_bonus

    threshold = config.default_threshold
    if same_family_cross_modality:
        threshold = config.ct_mr_cross_modality_threshold

    return score >= threshold
