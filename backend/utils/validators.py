"""
backend/utils/validators.py

Validasi request prediction SEBELUM dipanggil ke model, sesuai
Model Contract v1.0 bagian 12.

Aturan:
- Semua feature wajib di metadata harus ada di request -> selain itu 400.
- Feature numerik harus bisa dikonversi ke float/int.
- Feature kategorikal harus berupa string (non-empty).
- Field yang TIDAK ada di contract (mis. Patient_ID, Systolic_BP_Avg,
  Diastolic_BP_Avg untuk hypertension) otomatis diabaikan karena kita
  hanya membaca kolom yang tercantum di metadata["features"].
"""


class ValidationError(Exception):
    """Dilempar saat input tidak lolos validasi. fields = list nama field bermasalah."""

    def __init__(self, message: str, fields: list):
        super().__init__(message)
        self.message = message
        self.fields = fields


def validate_prediction_input(
    payload: dict,
    numerical_features: list,
    categorical_features: list,
) -> dict:
    """
    Validasi payload terhadap daftar feature numerik & kategorikal dari metadata.

    Return: dict input yang sudah bersih (hanya berisi feature yang dikenal,
    dengan tipe numerik sudah dikonversi ke float).

    Raise: ValidationError jika ada field wajib yang hilang atau tipe salah.
    """
    if payload is None or not isinstance(payload, dict):
        raise ValidationError("Input tidak lengkap.", fields=["body"])

    missing_fields = []
    invalid_fields = []
    cleaned = {}

    for feature in numerical_features:
        if feature not in payload or payload[feature] is None or payload[feature] == "":
            missing_fields.append(feature)
            continue
        value = payload[feature]
        try:
            cleaned[feature] = float(value)
        except (TypeError, ValueError):
            invalid_fields.append(feature)

    for feature in categorical_features:
        if feature not in payload or payload[feature] is None or payload[feature] == "":
            missing_fields.append(feature)
            continue
        value = payload[feature]
        # Kategorikal bisa berupa string (mis. diabetes: "Male", "never")
        # ATAU kode numerik (mis. heart: sex=1, cp=3) - tergantung bagaimana
        # dataset asli dilabeli saat training. Backend tidak menebak/mengubah
        # encoding; tugasnya hanya memastikan value tidak kosong/hilang dan
        # meneruskannya apa adanya ke Pipeline model (yang sudah tahu cara
        # meng-encode-nya).
        if not isinstance(value, (str, int, float, bool)):
            invalid_fields.append(feature)
            continue
        cleaned[feature] = value

    if missing_fields:
        raise ValidationError("Input tidak lengkap.", fields=missing_fields)

    if invalid_fields:
        raise ValidationError("Tipe data tidak sesuai.", fields=invalid_fields)

    return cleaned


def validate_register_input(payload: dict) -> None:
    required = ["username", "email", "password"]
    missing = [f for f in required if not payload.get(f)]
    if missing:
        raise ValidationError("Input tidak lengkap.", fields=missing)
    if len(payload.get("password", "")) < 8:
        raise ValidationError("Password minimal 8 karakter.", fields=["password"])


def validate_login_input(payload: dict) -> None:
    required = ["username", "password"]
    missing = [f for f in required if not payload.get(f)]
    if missing:
        raise ValidationError("Input tidak lengkap.", fields=missing)
