"""Patient form: collects the ten raw fields, calls POST /predict over HTTP, shows the answer.

The model is never imported here (docs/tech.md section 3 is the contract).
"""

import os

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")
YES_NO = {0: "No", 1: "Yes"}
# value sent to the API: text shown
WORK_TYPES = {
    "Private": "Private",
    "Self-employed": "Self-employed",
    "Govt_job": "Government job",
    "children": "Child",
    "Never_worked": "Never worked",
}
# Allowed values, as api/schemas.py (a test compares both).
CHOICES = {
    "gender": ["Female", "Male", "non-binary"],
    "hypertension": [0, 1],
    "heart_disease": [0, 1],
    "ever_married": ["Yes", "No"],
    "work_type": list(WORK_TYPES),
    "Residence_type": ["Urban", "Rural"],
    "smoking_status": ["formerly smoked", "never smoked", "smokes", "Unknown"],
}
# field: (label, lowest, highest, whether the lowest value itself is allowed), as api/schemas.py
NUMBERS = {
    "age": ("Age", 0.0, 120.0, True),
    "avg_glucose_level": ("Average glucose level (mg/dL)", 0.0, 500.0, False),
    "bmi": ("BMI", 0.0, 100.0, False),
}


def choice(label, key, options, **kwargs):
    # No preselected value: a default nobody chose must never be scored.
    return st.selectbox(label, options, index=None, key=key, **kwargs)


def toggle(label, key, options, **kwargs):
    return st.segmented_control(label, options, key=key, width="stretch", **kwargs)


def number(key, placeholder):
    return st.number_input(
        NUMBERS[key][0], value=None, key=key, placeholder=placeholder, step=1.0, format="%g"
    )


def field_label(key):
    return NUMBERS[key][0] if key in NUMBERS else key.replace("_", " ").capitalize()


def problems(patient, bmi_unknown):
    """One message per empty or out-of-range field; the API stays the final check."""
    found = []
    for key, value in patient.items():
        if key == "bmi" and bmi_unknown:
            # The checkbox cannot disable the input inside a form, so refuse the contradiction.
            if value is not None:
                found.append("BMI is filled in and 'BMI unknown' is ticked: keep only one.")
            continue
        if key not in NUMBERS:
            if value is None:
                found.append(f"{field_label(key)} is missing.")
            continue
        label, low, high, low_allowed = NUMBERS[key]
        if value is None:
            hint = " Enter it or tick 'BMI unknown'." if key == "bmi" else ""
            found.append(f"{label} is missing.{hint}")
        elif not (low <= value <= high) or (value == low and not low_allowed):
            above = "from" if low_allowed else "above"
            found.append(f"{label} must be {above} {low:g} and at most {high:g}.")
    return found


def error_message(response):
    if response.status_code == 503:
        return "No model is available right now, so nothing can be classified."
    if response.status_code == 422:
        try:
            details = response.json()["detail"]
            names = ", ".join(field_label(str(d["loc"][-1])) for d in details)
            return f"Check these values: {names}."
        except (ValueError, KeyError, TypeError, IndexError):
            pass
    return "The API could not classify this profile. Please try again."


def classify(patient):
    try:
        with st.spinner("Classifying..."):
            response = httpx.post(f"{API_URL}/predict", json=patient, timeout=90)  # a sleeping Render service is slow
    except httpx.HTTPError:
        st.error("The API is not reachable right now. Please try again in a moment.")
        return
    if response.status_code != 200:
        st.error(error_message(response))
        return
    try:
        result = response.json()
        probability, threshold = float(result["probability"]), float(result["threshold"])
        level = {0: "lower", 1: "higher"}[result["label"]]
        version = result["model_version"]
    except (ValueError, KeyError, TypeError):
        st.error("The API could not classify this profile. Please try again.")
        return
    color = "orange" if level == "higher" else "blue"
    with st.container(border=True, key="result_card"):
        st.subheader(f":{color}[Classified as {level} risk]")
        left, right = st.columns(2)
        left.metric("Model probability", f"{probability:.1%}")
        right.metric("Decision threshold", f"{threshold:.1%}")
        st.progress(min(max(probability, 0.0), 1.0))
        st.caption(f"Model version: {version}")


st.set_page_config(page_title="Ictus · Stroke classification")
# The theme has no header band or white cards; keyed containers get the class st-key-<key>.
st.html(
    """<style>
    .block-container {max-width: 860px; padding-top: 3rem}
    .hero {background: linear-gradient(120deg, #16245C, #2F5BEA); border-radius: 14px;
           padding: 18px 28px; color: #FFFFFF}
    .hero h1 {color: #FFFFFF; font-size: 1.7rem; padding: 0; line-height: 1.3}
    .hero p {margin: 0; opacity: .85}
    .st-key-patient_card, .st-key-clinical_card, .st-key-result_card {
           background: #FFFFFF; padding: 24px;
           box-shadow: 0 2px 10px rgba(22, 36, 92, .07)}
    </style>
    <div class="hero"><h1>Stroke classification</h1>
    <p>Enter a patient profile to see how the model classifies it.</p></div>"""
)
st.warning(
    "Prototype trained on a public dataset. It classifies a profile, it does not prove a future "
    "risk and it is not a diagnosis. Never enter real patient data."
)

# One row of columns per line of fields, so that neighbours always line up.
with st.form("patient", border=False):
    with st.container(border=True, key="patient_card"):
        st.markdown("#### Patient")
        one, two = st.columns(2, gap="large")
        with one:
            age = number("age", "Years")
        with two:
            gender = toggle("Gender", "gender", CHOICES["gender"])
        one, two = st.columns(2, gap="large")
        with one:
            work_type = choice(
                "Work type", "work_type", CHOICES["work_type"], format_func=WORK_TYPES.get
            )
        with two:
            residence = toggle("Residence type", "Residence_type", CHOICES["Residence_type"])
        one, two = st.columns(2, gap="large")
        with one:
            ever_married = toggle("Ever married", "ever_married", CHOICES["ever_married"])
        with two:
            smoking_status = choice("Smoking status", "smoking_status", CHOICES["smoking_status"])

    with st.container(border=True, key="clinical_card"):
        st.markdown("#### Clinical data")
        one, two = st.columns(2, gap="large")
        with one:
            glucose = number("avg_glucose_level", "mg/dL")
        with two:
            bmi = number("bmi", "kg/m²")
            bmi_unknown = st.checkbox("BMI unknown", key="bmi_unknown")
        one, two = st.columns(2, gap="large")
        with one:
            hypertension = toggle(
                "Hypertension", "hypertension", CHOICES["hypertension"], format_func=YES_NO.get
            )
        with two:
            heart_disease = toggle(
                "Heart disease", "heart_disease", CHOICES["heart_disease"], format_func=YES_NO.get
            )

    submitted = st.form_submit_button("Classify profile", type="primary", width="stretch")

patient = {
    "gender": gender,
    "age": age,
    "hypertension": hypertension,
    "heart_disease": heart_disease,
    "ever_married": ever_married,
    "work_type": work_type,
    "Residence_type": residence,
    "avg_glucose_level": glucose,
    "bmi": bmi,
    "smoking_status": smoking_status,
}

if submitted:
    if found := problems(patient, bmi_unknown):
        st.error("\n".join(f"- {p}" for p in found))
    else:
        if bmi_unknown:
            patient["bmi"] = None
        classify(patient)
