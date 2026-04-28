from __future__ import annotations

from datetime import date

from app.scorer import parse_study_description, predict_relevance


SAMPLE_DATE = date.fromisoformat("2026-03-08")
OLDER_DATE = date.fromisoformat("2021-03-08")


def test_parse_study_description_detects_breast_ultrasound_context() -> None:
    features = parse_study_description("MAM US breast LT limited dx")
    assert features.modality == "US"
    assert "BREAST" in features.anatomy
    assert "LEFT" in features.laterality


def test_identical_prior_is_relevant() -> None:
    assert predict_relevance(
        "MRI BRAIN STROKE LIMITED WITHOUT CONTRAST",
        SAMPLE_DATE,
        "MRI BRAIN STROKE LIMITED WITHOUT CONTRAST",
        OLDER_DATE,
    )


def test_cross_modality_neuro_example_is_not_relevant() -> None:
    assert not predict_relevance(
        "MRI BRAIN STROKE LIMITED WITHOUT CONTRAST",
        SAMPLE_DATE,
        "CT HEAD WITHOUT CNTRST",
        OLDER_DATE,
    )


def test_opposite_side_breast_priors_are_not_relevant() -> None:
    assert not predict_relevance(
        "MAM diagnostic RT with tomo",
        SAMPLE_DATE,
        "MAM diagnostic LT with tomo",
        OLDER_DATE,
    )


def test_breast_cross_modality_can_be_relevant() -> None:
    assert predict_relevance(
        "MAM SCREEN 3D",
        SAMPLE_DATE,
        "ULTRASOUND BILAT SCREEN COMP",
        OLDER_DATE,
    )


def test_spine_subregions_are_penalized() -> None:
    assert not predict_relevance(
        "CERVICL SPINE, MIN 4 VIEWS",
        SAMPLE_DATE,
        "LUMBAR SPINE, MIN 4 VIEWS",
        OLDER_DATE,
    )


def test_cardiac_to_chest_is_still_tight() -> None:
    assert not predict_relevance(
        "ECHO Transesophageal",
        SAMPLE_DATE,
        "CT CHEST WITH CNTRST",
        OLDER_DATE,
    )


def test_same_side_msk_prior_can_stay_relevant() -> None:
    assert predict_relevance(
        "XR ribs RT",
        SAMPLE_DATE,
        "CT CHEST WITH CNTRST",
        OLDER_DATE,
    )
