"""
backend/models/prediction_history.py

Model PredictionHistory. Menyimpan hasil setiap prediksi agar bisa
ditampilkan Frontend sebagai riwayat/dashboard (Model Contract v1.0
bagian 18 - tanggung jawab Backend: "database/history").
"""

from datetime import datetime, timezone
from extensions import db


class PredictionHistory(db.Model):
    __tablename__ = "prediction_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    disease = db.Column(db.String(20), nullable=False)  # diabetes|hypertension|heart|obesity
    prediction = db.Column(db.Integer, nullable=False)
    label = db.Column(db.String(50), nullable=False)
    probability = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(10), nullable=False)  # low|medium|high
    recommendation = db.Column(db.JSON, nullable=False, default=list)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "disease": self.disease,
            "prediction": self.prediction,
            "label": self.label,
            "probability": self.probability,
            "risk_level": self.risk_level,
            "recommendation": self.recommendation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<PredictionHistory {self.disease} user={self.user_id}>"
