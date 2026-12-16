"""T28: the form, run headless with Streamlit's AppTest; HTTP is faked, no API is needed."""

import runpy
from pathlib import Path
from typing import get_args
from unittest.mock import patch

import httpx
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parents[1] / "app.py")
OK = {"probability": 0.31, "label": 1, "threshold": 0.3, "model_version": "logreg-1"}


def fill(age=67.0, glucose=228.69, bmi=36.6, bmi_unknown=False, gender="Female"):
    at = AppTest.from_file(APP).run()
    at.segmented_control(key="gender").set_value(gender)
    at.number_input(key="age").set_value(age)
    at.segmented_control(key="hypertension").set_value(0)
    at.segmented_control(key="heart_disease").set_value(1)
    at.segmented_control(key="ever_married").set_value("Yes")
    at.selectbox(key="work_type").set_value("Private")
    at.segmented_control(key="Residence_type").set_value("Urban")
    at.number_input(key="avg_glucose_level").set_value(glucose)
    at.number_input(key="bmi").set_value(bmi)
    at.checkbox(key="bmi_unknown").set_value(bmi_unknown)
    at.selectbox(key="smoking_status").set_value("formerly smoked")
    return at


def submit(at, status=200, body=OK, error=None):
    reply = httpx.Response(status, json=body)
    with patch("httpx.post", return_value=reply, side_effect=error) as post:
        at.button[0].click().run()
    assert not at.exception
    return post


def texts(elements):
    return " ".join(e.value for e in elements)


def test_limits_notice_is_shown_on_open():
    at = AppTest.from_file(APP).run()
    assert "real patient data" in texts(at.warning)


def test_sends_every_api_field_over_http():
    post = submit(fill())
    assert post.call_args.args[0].endswith("/predict")
    assert post.call_args.kwargs["json"] == {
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


def test_unknown_bmi_and_non_binary_are_sent():
    post = submit(fill(bmi=None, bmi_unknown=True, gender="non-binary"))
    assert post.call_args.kwargs["json"]["bmi"] is None
    assert post.call_args.kwargs["json"]["gender"] == "non-binary"


@pytest.mark.parametrize(("label", "words"), [(1, "higher risk"), (0, "lower risk")])
def test_shows_probability_threshold_and_label(label, words):
    at = fill()
    submit(at, body={**OK, "label": label})
    assert [m.value for m in at.metric] == ["31.0%", "30.0%"]
    shown = texts(at.subheader)
    assert words in shown
    assert "will have" not in shown


@pytest.mark.parametrize(
    ("values", "named"),
    [
        ({"age": 130.0}, "Age"),
        ({"glucose": 0.0}, "glucose"),
        ({"bmi": 101.0}, "BMI"),
        ({"age": None}, "Age"),
        ({"bmi": None}, "BMI"),
    ],
)
def test_invalid_values_are_not_sent(values, named):
    at = fill(**values)
    post = submit(at)
    post.assert_not_called()
    assert named in texts(at.error)
    assert not at.metric


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"error": httpx.ConnectError("refused")}, "not reachable"),
        ({"error": httpx.ReadTimeout("slow")}, "not reachable"),
        ({"status": 503, "body": {"detail": "Model not available"}}, "No model"),
        (
            {"status": 422, "body": {"detail": [{"loc": ["body", "age"], "msg": "bad"}]}},
            "Check these values: Age.",
        ),
        (
            {"status": 422, "body": {"detail": [{"loc": ["body", "Residence_type"], "msg": "x"}]}},
            "Check these values: Residence type.",
        ),
        ({"body": {**OK, "label": "1"}}, "could not"),
        ({"body": {**OK, "label": 2}}, "could not"),
        ({"status": 500, "body": {"detail": "Prediction failed"}}, "could not"),
        ({"body": {"unexpected": True}}, "could not"),
    ],
)
def test_api_failures_show_a_clear_message(kwargs, message):
    at = fill()
    submit(at, **kwargs)
    assert message in texts(at.error)
    assert not at.metric


def test_a_typed_bmi_is_never_silently_dropped():
    at = fill(bmi=36.6, bmi_unknown=True)
    post = submit(at)
    post.assert_not_called()
    assert "BMI unknown" in texts(at.error)


def test_limits_and_choices_match_the_api_schema():
    app = runpy.run_path(APP)
    schema = runpy.run_path(str(Path(__file__).parents[3] / "back" / "api" / "schemas.py"))
    fields = schema["PatientInput"].model_fields
    assert set(app["NUMBERS"]) | set(app["CHOICES"]) == set(fields)
    for name, (_, low, high, low_allowed) in app["NUMBERS"].items():
        limits = {
            k: getattr(m, k)
            for m in fields[name].metadata
            for k in ("ge", "gt", "le")
            if hasattr(m, k)
        }
        assert limits == {"ge" if low_allowed else "gt": low, "le": high}, name
    for name, values in app["CHOICES"].items():
        assert set(values) == set(get_args(fields[name].annotation)), name
