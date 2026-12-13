"""T31: the `predictions` table (SQLAlchemy model) and its Alembic migration."""

from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.db.models import Base, Prediction
from api.db.settings import database_url
from ictus.preprocessing import RAW_FIELDS

PATIENT = {
    "gender": "Female",
    "age": 67.0,
    "hypertension": 0,
    "heart_disease": 1,
    "ever_married": "Yes",
    "work_type": "Private",
    "Residence_type": "Urban",
    "avg_glucose_level": 228.69,
    "bmi": 36.6,
    "smoking_status": "formerly smoked",
}
ANSWER = {"probability": 0.31, "label": 1, "threshold": 0.3, "model_version": "logreg-1"}

OUT_OF_RANGE = [
    {"label": 2},
    {"probability": 1.5},
    {"threshold": -0.1},
    {"hypertension": 7},
    {"heart_disease": 2},
]

RESULT_COLUMNS = {"probability", "threshold", "label", "model_version"}


def columns():
    return Prediction.__table__.columns


def test_the_table_is_called_predictions():
    assert Prediction.__tablename__ == "predictions"


def test_columns_are_the_patient_fields_the_result_an_id_and_a_timestamp():
    expected = set(RAW_FIELDS) | RESULT_COLUMNS | {"id", "created_at"}
    assert {c.name for c in columns()} == expected


def test_only_bmi_may_be_empty():
    nullable = {c.name for c in columns() if c.nullable}
    assert nullable == {"bmi"}


@pytest.fixture
def session():
    """An empty in-memory SQLite database with the table created from the model."""
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_a_complete_row_is_stored_with_a_timestamp(session):
    session.add(Prediction(**PATIENT, **ANSWER))
    session.commit()
    row = session.query(Prediction).one()
    assert row.id == 1
    assert row.created_at is not None


def test_a_row_without_bmi_is_accepted(session):
    session.add(Prediction(**{**PATIENT, "bmi": None}, **ANSWER))
    session.commit()


def test_a_row_without_probability_is_rejected(session):
    session.add(Prediction(**PATIENT, **{**ANSWER, "probability": None}))
    with pytest.raises(IntegrityError):
        session.commit()


@pytest.mark.parametrize("bad", OUT_OF_RANGE)
def test_an_out_of_range_value_is_rejected(session, bad):
    session.add(Prediction(**{**PATIENT, **ANSWER, **bad}))
    with pytest.raises(IntegrityError):
        session.commit()


@pytest.fixture
def migrated_url(tmp_path, monkeypatch):
    """An empty SQLite file database, the URL given to Alembic the way `.env` gives it in Docker."""
    url = f"sqlite:///{tmp_path / 'app.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    return url


def alembic_config():
    return Config(str(Path(__file__).parents[1] / "alembic.ini"))


def table_names(url):
    return set(inspect(create_engine(url)).get_table_names())


def test_the_migration_creates_the_table_on_an_empty_database(migrated_url):
    assert table_names(migrated_url) == set()
    command.upgrade(alembic_config(), "head")
    assert "predictions" in table_names(migrated_url)


def test_the_migration_gives_the_same_columns_as_the_model(migrated_url):
    command.upgrade(alembic_config(), "head")
    migrated = inspect(create_engine(migrated_url)).get_columns("predictions")
    assert {c["name"] for c in migrated} == {c.name for c in columns()}
    assert {c["name"] for c in migrated if c["nullable"]} == {"bmi"}


def test_the_downgrade_removes_the_table(migrated_url):
    command.upgrade(alembic_config(), "head")
    command.downgrade(alembic_config(), "base")
    assert "predictions" not in table_names(migrated_url)


@pytest.mark.parametrize("bad", OUT_OF_RANGE)
def test_the_migrated_table_refuses_an_out_of_range_value(migrated_url, bad):
    command.upgrade(alembic_config(), "head")
    with Session(create_engine(migrated_url)) as session:
        session.add(Prediction(**{**PATIENT, **ANSWER, **bad}))
        with pytest.raises(IntegrityError):
            session.commit()


def test_the_migration_and_the_model_have_not_drifted_apart(migrated_url):
    """If someone edits the model without a new migration, Alembic would see a difference."""
    command.upgrade(alembic_config(), "head")
    with create_engine(migrated_url).connect() as connection:
        diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)
    assert diff == []


def test_the_url_is_read_from_the_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@postgres:5432/app")
    assert database_url() == "postgresql+psycopg://u:p@postgres:5432/app"


@pytest.mark.parametrize("value", [None, ""])
def test_a_missing_or_empty_url_fails_with_a_clear_message(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", value)
    with pytest.raises(RuntimeError, match="DATABASE_URL.*\\.env"):
        database_url()


def test_alembic_without_the_url_fails_with_the_same_message(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        command.upgrade(alembic_config(), "head")
