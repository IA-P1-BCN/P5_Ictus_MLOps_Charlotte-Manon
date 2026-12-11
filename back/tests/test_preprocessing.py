"""The preprocessing contract of `docs/tech.md` §1."""

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone

from ictus.preprocessing import build_preprocessor

COLUMNS = [
    "age",
    "avg_glucose_level",
    "bmi",
    "hypertension",
    "heart_disease",
    "bmi_missing",
    "high_glucose",
    "gender_Female",
    "gender_Male",
    "ever_married_No",
    "ever_married_Yes",
    "work_type_Govt_job",
    "work_type_Private",
    "work_type_Self-employed",
    "work_type_children",
    "Residence_type_Rural",
    "Residence_type_Urban",
    "smoking_status_Unknown",
    "smoking_status_formerly smoked",
    "smoking_status_never smoked",
    "smoking_status_smokes",
]
NUMERIC = ["age", "avg_glucose_level", "bmi"]
OPTIONS = [("median", True), ("median", False), ("knn", True), ("knn", False)]


def make_patients(n: int = 200, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    def pick(*values):
        return rng.choice(values, size=n)

    patients = pd.DataFrame(
        {
            "id": np.arange(n),
            "gender": pick("Female", "Male"),
            "age": rng.uniform(1, 82, n).round(1),
            "hypertension": pick(0, 1),
            "heart_disease": pick(0, 1),
            "ever_married": pick("Yes", "No"),
            "work_type": pick("Private", "Self-employed", "Govt_job", "children", "Never_worked"),
            "Residence_type": pick("Urban", "Rural"),
            "avg_glucose_level": rng.uniform(55, 270, n).round(2),
            "bmi": rng.normal(28, 7, n).round(1),
            "smoking_status": pick("formerly smoked", "never smoked", "smokes", "Unknown"),
            "stroke": pick(0, 1),
        }
    )
    patients.loc[patients.index % 10 == 0, "bmi"] = np.nan
    return patients


@pytest.fixture(scope="module")
def train() -> pd.DataFrame:
    return make_patients()


def one_patient(**changes) -> pd.DataFrame:
    patient = {
        "gender": "Female",
        "age": 50.0,
        "hypertension": 0,
        "heart_disease": 0,
        "ever_married": "Yes",
        "work_type": "Private",
        "Residence_type": "Urban",
        "avg_glucose_level": 100.0,
        "bmi": 31.2,
        "smoking_status": "never smoked",
    }
    return pd.DataFrame([patient | changes])


def encode(preprocessor, patients: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        preprocessor.transform(patients), columns=preprocessor.get_feature_names_out()
    )


def unscaled(preprocessor, encoded: pd.DataFrame, column: str) -> float:
    scaler = preprocessor.named_steps["encode"].named_transformers_["num"]
    position = NUMERIC.index(column)
    return encoded[column].iloc[0] * scaler.scale_[position] + scaler.mean_[position]


@pytest.fixture(scope="module")
def fitted(train):
    return build_preprocessor().fit(train)


def test_output_columns_follow_the_contract(fitted, train):
    assert list(fitted.get_feature_names_out()) == COLUMNS
    assert fitted.transform(train).shape == (len(train), len(COLUMNS))


@pytest.mark.parametrize(("imputer", "flag"), OPTIONS)
def test_every_option_fills_every_blank(train, imputer, flag):
    preprocessor = build_preprocessor(imputer, flag)

    encoded = preprocessor.fit_transform(train)

    expected = COLUMNS if flag else [c for c in COLUMNS if c != "bmi_missing"]
    assert list(preprocessor.get_feature_names_out()) == expected
    assert not np.isnan(encoded.astype(float)).any()


def test_unknown_imputer_is_rejected():
    with pytest.raises(ValueError, match="mean"):
        build_preprocessor("mean")


@pytest.mark.parametrize("blank", [None, np.nan])
def test_default_fills_a_blank_bmi_with_the_train_median_and_flags_it(fitted, train, blank):
    encoded = encode(fitted, one_patient(bmi=blank))

    assert unscaled(fitted, encoded, "bmi") == pytest.approx(train["bmi"].median())
    assert encoded["bmi_missing"].iloc[0] == 1


def test_known_bmi_is_kept_and_not_flagged(fitted):
    encoded = encode(fitted, one_patient(bmi=31.2))

    assert unscaled(fitted, encoded, "bmi") == pytest.approx(31.2)
    assert encoded["bmi_missing"].iloc[0] == 0


@pytest.mark.parametrize("flag", [True, False])
def test_knn_estimates_bmi_from_similar_patients(flag):
    # Two clearly separated groups: the estimate must come from the patient's own group.
    young = make_patients(20, seed=1).assign(age=10.0, avg_glucose_level=70.0, bmi=18.0)
    old = make_patients(20, seed=2).assign(age=75.0, avg_glucose_level=220.0, bmi=34.0)
    blank = old.head(8).assign(bmi=np.nan)
    preprocessor = build_preprocessor("knn", flag).fit(pd.concat([young, old, blank]))

    encoded = encode(preprocessor, one_patient(age=76.0, avg_glucose_level=225.0, bmi=np.nan))

    assert unscaled(preprocessor, encoded, "bmi") == pytest.approx(34.0)


@pytest.mark.parametrize("flag", [True, False])
def test_categories_do_not_change_the_knn_estimate(train, flag):
    preprocessor = build_preprocessor("knn", flag).fit(train)
    other_categories = {
        "gender": "Male",
        "ever_married": "No",
        "work_type": "Govt_job",
        "Residence_type": "Rural",
        "smoking_status": "smokes",
    }

    first = encode(preprocessor, one_patient(bmi=np.nan))
    second = encode(preprocessor, one_patient(bmi=np.nan, **other_categories))

    assert second["bmi"].iloc[0] == pytest.approx(first["bmi"].iloc[0])


def test_statistics_come_from_the_rows_given_to_fit(train):
    preprocessor = build_preprocessor().fit(train)
    unseen = make_patients(seed=3).assign(bmi=60.0, age=80.0)
    before = encode(preprocessor, one_patient(bmi=np.nan))

    preprocessor.transform(unseen)

    pd.testing.assert_frame_equal(encode(preprocessor, one_patient(bmi=np.nan)), before)
    assert unscaled(preprocessor, before, "bmi") == pytest.approx(train["bmi"].median())


@pytest.mark.parametrize(("glucose", "flag"), [(125.99, 0), (126.0, 1), (200.0, 1)])
def test_high_glucose_flag(fitted, glucose, flag):
    encoded = encode(fitted, one_patient(avg_glucose_level=glucose))

    assert encoded["high_glucose"].iloc[0] == flag
    assert unscaled(fitted, encoded, "avg_glucose_level") == pytest.approx(glucose)


@pytest.mark.parametrize("gender", ["non-binary", "Other"])
def test_unseen_gender_encodes_as_all_zeros(fitted, gender):
    encoded = encode(fitted, one_patient(gender=gender))

    assert encoded[["gender_Female", "gender_Male"]].iloc[0].tolist() == [0, 0]


@pytest.mark.parametrize("age", [18.0, 50.0])
def test_never_worked_belongs_to_no_work_type(fitted, age):
    # An adult who never worked must not be scored as a child.
    encoded = encode(fitted, one_patient(age=age, work_type="Never_worked"))

    assert encoded.filter(like="work_type_").iloc[0].tolist() == [0, 0, 0, 0]


def test_unknown_smoking_status_is_its_own_level(fitted):
    encoded = encode(fitted, one_patient(smoking_status="Unknown"))

    assert encoded["smoking_status_Unknown"].iloc[0] == 1
    assert encoded["smoking_status_never smoked"].iloc[0] == 0


def test_columns_are_found_by_name_and_extras_ignored(fitted):
    patient = one_patient()
    shuffled = patient[patient.columns[::-1]].assign(id=7, stroke=1)

    pd.testing.assert_frame_equal(encode(fitted, shuffled), encode(fitted, patient))


def test_missing_column_is_named(fitted):
    with pytest.raises(ValueError, match="age"):
        fitted.transform(one_patient().drop(columns="age"))


def test_absent_bmi_column_is_an_error(fitted):
    # An unknown `bmi` is a blank value, not a missing column: the API sends it as null.
    with pytest.raises(ValueError, match="bmi"):
        fitted.transform(one_patient().drop(columns="bmi"))


@pytest.mark.parametrize(("imputer", "flag"), OPTIONS)
def test_saved_preprocessor_gives_the_same_output(tmp_path, train, imputer, flag):
    preprocessor = build_preprocessor(imputer, flag).fit(train)
    joblib.dump(preprocessor, tmp_path / "preprocessor.joblib")

    reloaded = joblib.load(tmp_path / "preprocessor.joblib")

    np.testing.assert_array_equal(reloaded.transform(train), preprocessor.transform(train))


def test_a_clone_keeps_the_options(train):
    copy = clone(build_preprocessor("knn", bmi_flag=False)).fit(train)

    assert "bmi_missing" not in copy.get_feature_names_out()
