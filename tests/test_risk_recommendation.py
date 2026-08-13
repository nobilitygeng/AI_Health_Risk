from backend.services.prediction_service import compute_risk_level
from backend.services.recommendation_service import build_recommendation

THRESHOLDS = {"low_max": 0.40, "medium_max": 0.70}


def test_risk_level_low():
    assert compute_risk_level(0.10, THRESHOLDS) == "low"
    assert compute_risk_level(0.39, THRESHOLDS) == "low"


def test_risk_level_medium():
    assert compute_risk_level(0.40, THRESHOLDS) == "medium"
    assert compute_risk_level(0.69, THRESHOLDS) == "medium"


def test_risk_level_high():
    assert compute_risk_level(0.70, THRESHOLDS) == "high"
    assert compute_risk_level(0.99, THRESHOLDS) == "high"


def test_recommendation_binary_disease_high_risk():
    rec = build_recommendation("diabetes", 1, "Diabetes", "high")
    assert len(rec) > 0
    assert any("konsultasi" in r.lower() for r in rec)


def test_recommendation_obesity_uses_label_not_risk_level():
    rec = build_recommendation("obesity", 1, "Obese", "high")
    assert len(rec) > 0
    rec_normal = build_recommendation("obesity", 0, "Normal weight", "low")
    assert rec != rec_normal


def test_recommendation_never_claims_diagnosis():
    for disease, groups in [("diabetes", ["low", "medium", "high"])]:
        for level in groups:
            rec = build_recommendation(disease, 1, "x", level)
            for line in rec:
                assert "diagnosis" not in line.lower()
