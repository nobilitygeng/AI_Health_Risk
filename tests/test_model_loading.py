from backend.services.model_service import model_registry, DISEASES


def test_all_models_loaded(app):
    assert model_registry.loaded is True
    for disease in DISEASES:
        assert model_registry.get_model(disease) is not None
        assert len(model_registry.get_features(disease)) > 0


def test_hypertension_forbidden_features_not_in_metadata(app):
    features = model_registry.get_features("hypertension")
    for forbidden in ("Patient_ID", "Systolic_BP_Avg", "Diastolic_BP_Avg"):
        assert forbidden not in features


def test_label_mapping_present(app):
    mapping = model_registry.get_label_mapping("diabetes")
    assert mapping.get("0") == "Tidak Diabetes"
    assert mapping.get("1") == "Diabetes"
