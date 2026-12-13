"""Create the predictions table (T31).

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "predictions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("gender", sa.String(), nullable=False),
        sa.Column("age", sa.Double(), nullable=False),
        sa.Column("hypertension", sa.Integer(), nullable=False),
        sa.Column("heart_disease", sa.Integer(), nullable=False),
        sa.Column("ever_married", sa.String(), nullable=False),
        sa.Column("work_type", sa.String(), nullable=False),
        sa.Column("Residence_type", sa.String(), nullable=False),
        sa.Column("avg_glucose_level", sa.Double(), nullable=False),
        sa.Column("bmi", sa.Double(), nullable=True),
        sa.Column("smoking_status", sa.String(), nullable=False),
        sa.Column("probability", sa.Double(), nullable=False),
        sa.Column("label", sa.Integer(), nullable=False),
        sa.Column("threshold", sa.Double(), nullable=False),
        sa.Column("model_version", sa.String(), nullable=False),
        sa.CheckConstraint("hypertension IN (0, 1)", name="ck_predictions_hypertension"),
        sa.CheckConstraint("heart_disease IN (0, 1)", name="ck_predictions_heart_disease"),
        sa.CheckConstraint("label IN (0, 1)", name="ck_predictions_label"),
        sa.CheckConstraint("probability BETWEEN 0 AND 1", name="ck_predictions_probability"),
        sa.CheckConstraint("threshold BETWEEN 0 AND 1", name="ck_predictions_threshold"),
    )


def downgrade() -> None:
    op.drop_table("predictions")
