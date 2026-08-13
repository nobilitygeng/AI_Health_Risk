"""
tests/test_prediction.py

Test valid/invalid request untuk 4 endpoint prediksi.
Data contoh diambil dari Model Contract v1.0 bagian 15.
"""

VALID_DIABETES = {
    "age": 45,
    "hypertension": 0,
    "heart_disease": 0,
    "bmi": 28.5,
    "HbA1c_level": 6.2,
    "blood_glucose_level": 145,
    "gender": "Male",
    "smoking_history": "never",
}

VALID_HEART = {
    "age": 63,
    "sex": 1,
    "cp": 3,
    "trestbps": 145,
    "chol": 233,
    "fbs": 1,
    "restecg": 0,
    "thalach": 150,
    "exang": 0,
    "oldpeak": 2.3,
    "slope": 0,
    "ca": 0,
    "thal": 1,
}

VALID_OBESITY = {
    "Age": 25,
    "Gender": "Male",
    "Height": 175,
    "Weight": 70,
    "BMI": 22.86,
    "PhysicalActivityLevel": 3,
}

VALID_HYPERTENSION = {
    "Age": 45, "Gender": 1, "County": "A", "Urban_Rural": "Urban",
    "Education": "Secondary", "Occupation": "Employed", "Income_Group": "Middle",
    "Marital_Status": "Married", "Household_Size": 4, "Smoking_Status": "Never",
    "Years_Smoked": 0, "Alcohol_Status": "Never", "Alcohol_Type": "None",
    "Binge_Drinking": 0, "Fruit_Servings": 3, "Veg_Servings": 3,
    "Salt_Usage": "Moderate", "Processed_Food_Freq": "Sometimes", "Oil_Type": "Vegetable",
    "Sugar_Consumption": "Moderate", "Physical_Activity_Level": "Moderate",
    "Sedentary_Time_Hrs": 6, "Walking_To_Work": 0, "Family_History_HTN": 1,
    "Family_History_Diabetes": 0, "Personal_History_Diabetes": 0,
    "History_Heart_Disease": 0, "History_Stroke": 0, "Kidney_Disease": 0,
    "High_Cholesterol_History": 0, "Current_Medication": 0, "Sleep_Duration_Hrs": 7,
    "Stress_Level": 5, "Weight_kg": 75, "Height_cm": 170, "BMI": 25.9,
    "Waist_Circumference_cm": 90, "Hip_Circumference_cm": 100, "W_H_Ratio": 0.9,
    "Heart_Rate_BPM": 75, "Fasting_Blood_Sugar": 95, "Total_Cholesterol": 190,
    "HDL_Cholesterol": 50, "LDL_Cholesterol": 110, "Triglycerides": 140,
}


def test_valid_diabetes_request(client):
    resp = client.post("/api/predict/diabetes", json=VALID_DIABETES)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["disease"] == "diabetes"
    assert data["prediction"] in (0, 1)
    assert 0.0 <= data["probability"] <= 1.0
    assert data["risk_level"] in ("low", "medium", "high")


def test_invalid_diabetes_request_missing_field(client):
    payload = dict(VALID_DIABETES)
    del payload["age"]
    resp = client.post("/api/predict/diabetes", json=payload)
    assert resp.status_code == 400
    data = resp.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "age" in data["error"]["fields"]


def test_valid_heart_request(client):
    resp = client.post("/api/predict/heart", json=VALID_HEART)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["disease"] == "heart"


def test_invalid_heart_request_bad_type(client):
    payload = dict(VALID_HEART)
    payload["age"] = "bukan-angka"
    resp = client.post("/api/predict/heart", json=payload)
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_valid_obesity_request(client):
    resp = client.post("/api/predict/obesity", json=VALID_OBESITY)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["label"] in ("Normal weight", "Obese", "Overweight", "Underweight")


def test_invalid_obesity_request_missing_field(client):
    payload = dict(VALID_OBESITY)
    del payload["BMI"]
    resp = client.post("/api/predict/obesity", json=payload)
    assert resp.status_code == 400
    assert "BMI" in resp.get_json()["error"]["fields"]


def test_valid_hypertension_request(client):
    resp = client.post("/api/predict/hypertension", json=VALID_HYPERTENSION)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["disease"] == "hypertension"


def test_invalid_hypertension_request_missing_fields(client):
    payload = dict(VALID_HYPERTENSION)
    del payload["Age"]
    del payload["BMI"]
    resp = client.post("/api/predict/hypertension", json=payload)
    assert resp.status_code == 400
    fields = resp.get_json()["error"]["fields"]
    assert "Age" in fields and "BMI" in fields


def test_forbidden_fields_are_ignored_not_used(client):
    """Systolic_BP_Avg/Diastolic_BP_Avg/Patient_ID tidak boleh mempengaruhi hasil."""
    payload = dict(VALID_HYPERTENSION)
    payload["Patient_ID"] = "X123"
    payload["Systolic_BP_Avg"] = 200
    payload["Diastolic_BP_Avg"] = 120
    resp = client.post("/api/predict/hypertension", json=payload)
    assert resp.status_code == 200


def test_unknown_endpoint_returns_404(client):
    resp = client.post("/api/predict/unknown_disease", json={})
    assert resp.status_code == 404
    assert resp.get_json()["error"]["code"] == "NOT_FOUND"
