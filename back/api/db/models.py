"""The `predictions` table: what the app was asked and what it answered (docs/DECISIONS.md §10)."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Prediction(Base):
    __tablename__ = "predictions"
    # Named, so a migration can drop them and an error message says which rule was broken.
    __table_args__ = (
        CheckConstraint("hypertension IN (0, 1)", name="ck_predictions_hypertension"),
        CheckConstraint("heart_disease IN (0, 1)", name="ck_predictions_heart_disease"),
        CheckConstraint("label IN (0, 1)", name="ck_predictions_label"),
        CheckConstraint("probability BETWEEN 0 AND 1", name="ck_predictions_probability"),
        CheckConstraint("threshold BETWEEN 0 AND 1", name="ck_predictions_threshold"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # The 10 patient fields, one column each so they can be queried (names = dataset columns).
    gender: Mapped[str]
    age: Mapped[float]
    hypertension: Mapped[int]
    heart_disease: Mapped[int]
    ever_married: Mapped[str]
    work_type: Mapped[str]
    Residence_type: Mapped[str]
    avg_glucose_level: Mapped[float]
    bmi: Mapped[float | None]  # null when unknown (DECISIONS §4b #1)
    smoking_status: Mapped[str]

    # What the model answered.
    probability: Mapped[float]
    label: Mapped[int]
    threshold: Mapped[float]
    model_version: Mapped[str]
