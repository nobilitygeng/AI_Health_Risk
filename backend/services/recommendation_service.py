"""
backend/services/recommendation_service.py

Recommendation adalah business logic BACKEND, bukan output model ML
(Model Contract v1.0 bagian 11). Tidak boleh diklaim sebagai diagnosis
medis; risiko tinggi selalu diarahkan untuk konsultasi tenaga kesehatan.
"""

_GENERAL_HIGH_RISK_TAIL = (
    "Pertimbangkan konsultasi dengan tenaga kesehatan untuk pemeriksaan lebih lanjut."
)

_RECOMMENDATIONS = {
    "diabetes": {
        "high": [
            "Perhatikan pola makan dan batasi konsumsi gula/karbohidrat sederhana.",
            "Lakukan aktivitas fisik secara teratur.",
            _GENERAL_HIGH_RISK_TAIL,
        ],
        "medium": [
            "Jaga pola makan seimbang dan kurangi asupan gula berlebih.",
            "Tingkatkan aktivitas fisik ringan secara rutin.",
        ],
        "low": [
            "Pertahankan pola hidup sehat yang sudah berjalan.",
            "Lakukan pemeriksaan kesehatan berkala.",
        ],
    },
    "hypertension": {
        "high": [
            "Batasi konsumsi garam dan makanan olahan.",
            "Kelola stres dan jaga waktu istirahat yang cukup.",
            _GENERAL_HIGH_RISK_TAIL,
        ],
        "medium": [
            "Kurangi konsumsi garam berlebih dalam makanan sehari-hari.",
            "Perbanyak aktivitas fisik ringan hingga sedang.",
        ],
        "low": [
            "Pertahankan pola makan rendah garam dan gaya hidup aktif.",
            "Lakukan pemeriksaan tekanan darah secara berkala.",
        ],
    },
    "heart": {
        "high": [
            "Hindari aktivitas fisik berat tanpa pengawasan medis.",
            "Perhatikan pola makan rendah lemak jenuh dan kolesterol.",
            _GENERAL_HIGH_RISK_TAIL,
        ],
        "medium": [
            "Jaga pola makan rendah lemak dan rutin berolahraga ringan.",
            "Pantau tekanan darah dan kadar kolesterol secara berkala.",
        ],
        "low": [
            "Pertahankan gaya hidup sehat dan aktivitas fisik teratur.",
            "Lakukan pemeriksaan kesehatan jantung secara berkala.",
        ],
    },
    "obesity": {
        "Obese": [
            "Konsultasikan rencana pengelolaan berat badan dengan tenaga kesehatan atau ahli gizi.",
            "Terapkan pola makan seimbang dan tingkatkan aktivitas fisik secara bertahap.",
        ],
        "Overweight": [
            "Perhatikan porsi makan dan tingkatkan aktivitas fisik rutin.",
            "Pantau berat badan secara berkala.",
        ],
        "Underweight": [
            "Konsultasikan pola makan dengan tenaga kesehatan atau ahli gizi untuk mencapai berat badan ideal.",
        ],
        "Normal weight": [
            "Pertahankan pola makan seimbang dan aktivitas fisik rutin.",
        ],
    },
}


def build_recommendation(disease: str, prediction: int, label: str, risk_level: str) -> list:
    """
    Untuk diabetes/hypertension/heart (binary): dikelompokkan berdasarkan risk_level.
    Untuk obesity (multiclass): dikelompokkan berdasarkan label kelas yang diprediksi.
    """
    if disease == "obesity":
        return list(_RECOMMENDATIONS["obesity"].get(label, []))

    return list(_RECOMMENDATIONS.get(disease, {}).get(risk_level, []))
