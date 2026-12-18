import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from ictus import importance
from ictus.preprocessing import BINARY, CATEGORIES, NUMERIC, RAW_FIELDS, build_preprocessor

N = 200


def make_patients() -> pd.DataFrame:
    rows = {
        field: [float(i % 80) if field in NUMERIC else i % 2 for i in range(N)]
        for field in [*NUMERIC, *BINARY]
    }
    rows.update(
        {field: [values[i % len(values)] for i in range(N)] for field, values in CATEGORIES.items()}
    )
    patients = pd.DataFrame(rows)
    patients["stroke"] = (patients["age"] >= 60).astype(int)
    return patients


def predict_from_age(patients: pd.DataFrame) -> pd.DataFrame:
    """A stand-in package whose answer depends on `age` only."""
    probability = patients["age"] / 100
    return pd.DataFrame({"probability": probability, "label": (probability >= 0.6).astype(int)})


def test_only_the_field_the_model_reads_loses_score_when_shuffled():
    result = importance.permutation_importance(predict_from_age, make_patients(), n_repeats=5)

    assert result.index[0] == "age"
    assert result.loc["age", "auc_pr_drop"] > 0.1
    assert (result.drop(index="age")["auc_pr_drop"] == 0).all()


def test_the_model_only_receives_the_raw_fields():
    seen = []

    def predict(patients):
        seen.append(list(patients.columns))
        return predict_from_age(patients)

    importance.permutation_importance(predict, make_patients(), n_repeats=1)

    assert all(columns == RAW_FIELDS for columns in seen)


def test_the_shuffle_is_the_same_for_the_same_seed():
    first = importance.permutation_importance(
        predict_from_age, make_patients(), n_repeats=3, seed=1
    )
    second = importance.permutation_importance(
        predict_from_age, make_patients(), n_repeats=3, seed=1
    )

    pd.testing.assert_frame_equal(first, second)


def test_coefficients_are_named_by_encoded_column_and_sorted_by_size():
    patients = make_patients()
    preprocessor = build_preprocessor().fit(patients)
    model = LogisticRegression().fit(preprocessor.transform(patients), patients["stroke"])

    coefficients = importance.logistic_coefficients(preprocessor, model)

    assert coefficients.index[0] == "age"
    assert "work_type_children" in coefficients.index
    assert coefficients.abs().is_monotonic_decreasing


def test_a_model_without_coefficients_gives_none():
    patients = make_patients()
    preprocessor = build_preprocessor().fit(patients)
    tree = DecisionTreeClassifier().fit(preprocessor.transform(patients), patients["stroke"])

    assert importance.logistic_coefficients(preprocessor, tree) is None


def test_a_rerun_keeps_the_hand_written_reading(tmp_path):
    report = tmp_path / "report.md"
    report.write_text("generated\n\n## Reading\n\nmy words\n", encoding="utf-8")

    assert importance.kept_reading(report) == "## Reading\n\nmy words\n"
    assert importance.kept_reading(tmp_path / "missing.md").startswith("## Reading")


def test_the_report_names_the_run_and_the_validation_split():
    permutation = importance.permutation_importance(predict_from_age, make_patients(), n_repeats=2)

    text = importance.render_report("abc123", permutation, None, "## Reading\n")

    assert "`abc123`" in text and "validation" in text
    assert "| age |" in text
