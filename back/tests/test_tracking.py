import mlflow
import pytest

from ictus import tracking


def test_metric_names_are_the_fixed_set():
    assert tracking.METRIC_NAMES == (
        "val_recall",
        "val_precision",
        "val_f1",
        "val_auc_roc",
        "val_auc_pr",
        "train_val_gap",
    )


def test_routine_metrics_never_use_the_test_prefix():
    assert not any(name.startswith("test_") for name in tracking.METRIC_NAMES)


Y_TRUE = [0, 0, 1, 1]
Y_PROBA = [0.1, 0.6, 0.4, 0.9]


def test_compute_metrics_returns_the_fixed_keys():
    metrics = tracking.compute_metrics(Y_TRUE, Y_PROBA, threshold=0.5)
    assert tuple(metrics) == tracking.METRIC_NAMES[:-1]  # everything but the gap


def test_compute_metrics_at_threshold_half():
    # predictions at 0.5 are [0, 1, 0, 1]: 1 of 2 positives found, 1 of 2 alarms right
    m = tracking.compute_metrics(Y_TRUE, Y_PROBA, threshold=0.5)
    assert m["val_recall"] == pytest.approx(0.5)
    assert m["val_precision"] == pytest.approx(0.5)
    assert m["val_f1"] == pytest.approx(0.5)
    assert m["val_auc_roc"] == pytest.approx(0.75)
    assert m["val_auc_pr"] == pytest.approx(5 / 6)


def test_lower_threshold_raises_recall_and_lowers_precision():
    # predictions at 0.3 are [0, 1, 1, 1]
    m = tracking.compute_metrics(Y_TRUE, Y_PROBA, threshold=0.3)
    assert m["val_recall"] == pytest.approx(1.0)
    assert m["val_precision"] == pytest.approx(2 / 3)


@pytest.fixture
def client(tmp_path):
    """A throw-away MLflow store, so tests never touch ./mlruns or the Docker server."""
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    exp_id = mlflow.create_experiment("t18", artifact_location=(tmp_path / "art").as_uri())
    mlflow.set_experiment(experiment_id=exp_id)
    return mlflow.MlflowClient()


@pytest.fixture
def package_dir(tmp_path):
    """Stands in for the pyfunc package that T20 will build."""
    d = tmp_path / "pkg"
    d.mkdir()
    (d / "MLmodel").write_text("fake package")
    return d


def run(package_dir, **overrides):
    kwargs = dict(
        run_name="lr",
        params={"model": "logreg", "C": 1.0},
        y_train=[0, 0, 1, 1],
        p_train=[0.1, 0.2, 0.8, 0.9],  # recall 1.0 at 0.5
        y_val=Y_TRUE,
        p_val=Y_PROBA,  # recall 0.5 at 0.5
        threshold=0.5,
        seed=42,
        data_version="split-v1",
        package_dir=package_dir,
    )
    kwargs.update(overrides)
    return tracking.log_run(**kwargs)


def test_log_run_logs_exactly_the_fixed_metrics(client, package_dir):
    run_id = run(package_dir)
    assert set(client.get_run(run_id).data.metrics) == set(tracking.METRIC_NAMES)


def test_two_different_models_expose_the_same_keys(client, package_dir):
    a = run(package_dir, run_name="logreg")
    b = run(package_dir, run_name="keras", p_val=[0.2, 0.3, 0.7, 0.8])
    assert set(client.get_run(a).data.metrics) == set(client.get_run(b).data.metrics)


def test_gap_is_train_recall_minus_validation_recall(client, package_dir):
    metrics = client.get_run(run(package_dir)).data.metrics
    assert metrics["train_val_gap"] == pytest.approx(1.0 - 0.5)


def test_no_test_metric_is_logged(client, package_dir):
    metrics = client.get_run(run(package_dir)).data.metrics
    assert not any(name.startswith("test_") for name in metrics)


def test_params_seed_threshold_data_version_and_commit_are_logged(client, package_dir):
    data = client.get_run(run(package_dir)).data
    assert data.params["model"] == "logreg"
    assert data.params["C"] == "1.0"
    assert data.params["threshold"] == "0.5"
    assert data.params["seed"] == "42"
    assert data.params["data_version"] == "split-v1"
    assert data.tags["git_commit"]


def test_the_given_package_is_logged(client, package_dir):
    run_id = run(package_dir)
    paths = [f.path for f in client.list_artifacts(run_id, "model_package")]
    assert "model_package/MLmodel" in paths


def test_final_test_metrics_are_logged_on_the_chosen_run(client, package_dir):
    run_id = run(package_dir)  # stored threshold is 0.5
    returned = tracking.log_final_test_metrics(run_id, Y_TRUE, Y_PROBA)
    logged = client.get_run(run_id).data.metrics
    assert set(returned) == set(tracking.FINAL_METRIC_NAMES)
    assert logged["test_recall"] == pytest.approx(0.5)
    assert set(tracking.FINAL_METRIC_NAMES) <= set(logged)


def test_final_test_evaluation_refuses_a_second_call(client, package_dir):
    run_id = run(package_dir)
    tracking.log_final_test_metrics(run_id, Y_TRUE, Y_PROBA)
    with pytest.raises(RuntimeError):
        tracking.log_final_test_metrics(run_id, Y_TRUE, Y_PROBA)


def test_log_run_refuses_a_missing_package_dir(client, tmp_path):
    with pytest.raises(FileNotFoundError):
        run(tmp_path / "nope")
    assert client.search_runs([client.get_experiment_by_name("t18").experiment_id]) == []


def test_log_run_refuses_a_package_dir_without_mlmodel(client, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(FileNotFoundError):
        run(empty)
    assert client.search_runs([client.get_experiment_by_name("t18").experiment_id]) == []


def test_final_test_metrics_include_the_train_test_gap(client, package_dir):
    run_id = run(package_dir)  # train recall 1.0, validation recall 0.5
    returned = tracking.log_final_test_metrics(run_id, Y_TRUE, Y_PROBA)  # test recall 0.5
    assert returned["train_test_gap"] == pytest.approx(0.5)
    assert client.get_run(run_id).data.metrics["train_test_gap"] == pytest.approx(0.5)


def test_train_test_gap_is_zero_when_test_recall_equals_train_recall(client, package_dir):
    run_id = run(package_dir)
    returned = tracking.log_final_test_metrics(run_id, [0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9])
    assert returned["train_test_gap"] == pytest.approx(0.0)


# --- T39 / cross-validated runs (train only) ---------------------------------------------

CV_MEANS = ("cv_recall", "cv_precision", "cv_f1", "cv_auc_roc", "cv_auc_pr")


def cv_data(n=300, seed=0):
    import numpy as np

    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    y = (X[:, 0] + rng.normal(scale=1.0, size=n) > 1.0).astype(int)
    return X, y


def cv_run(package_dir, **overrides):
    from sklearn.linear_model import LogisticRegression

    X, y = cv_data()
    kwargs = dict(
        run_name="cv-median-flag",
        params={"imputer": "median", "bmi_flag": True},
        estimator=LogisticRegression(class_weight="balanced"),
        X_train=X,
        y_train=y,
        seed=42,
        data_version="split-v1",
        package_dir=package_dir,
    )
    kwargs.update(overrides)
    return tracking.log_cv_run(**kwargs)


def test_cv_metric_names_are_the_agreed_set():
    assert tracking.CV_METRIC_NAMES == (
        *CV_MEANS,
        *(f"{n}_std" for n in CV_MEANS),
        "train_cv_gap",
        "cv_recall_at_p015",
    )


def test_cv_metrics_never_use_val_or_test_prefix():
    assert not any(n.startswith(("val_", "test_")) for n in tracking.CV_METRIC_NAMES)


def test_cv_run_logs_the_fixed_metrics_and_tags(client, package_dir):
    run_id = cv_run(package_dir)
    data = client.get_run(run_id).data
    assert set(data.metrics) == {*tracking.CV_METRIC_NAMES, tracking.CV_FOLD_METRIC}
    assert data.tags["evaluation"] == "cv_train"
    assert data.params["threshold"] == "0.5"
    assert data.params["n_folds"] == "5"
    assert [f.path for f in client.list_artifacts(run_id)] == ["model_package"]


def test_cv_run_is_reproducible_with_the_same_seed(client, package_dir):
    a = client.get_run(cv_run(package_dir)).data.metrics
    b = client.get_run(cv_run(package_dir)).data.metrics
    assert a == b


def test_cv_recall_at_p015_is_the_best_recall_with_precision_at_least_015():
    # scores sorted: 0.9(1) 0.8(0) 0.7(1) 0.6(0) 0.5(0) 0.4(0) 0.3(0) 0.2(1) 0.1(0)
    y = [1, 0, 1, 0, 0, 0, 0, 1, 0]
    p = [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]
    # at 0.2 all 3 positives are found with precision 3/8 = 0.375 >= 0.15
    assert tracking.recall_at_precision(y, p, 0.15) == pytest.approx(1.0)
    # at 0.9 only: recall 1/3, precision 1.0; no threshold has precision >= 0.99 and recall 1
    assert tracking.recall_at_precision(y, p, 0.99) == pytest.approx(1 / 3)


def test_cv_run_refuses_a_package_dir_without_mlmodel(client, tmp_path):
    with pytest.raises(FileNotFoundError):
        cv_run(tmp_path)


def test_cv_run_logs_nothing_when_the_package_is_missing(client, tmp_path):
    with pytest.raises(FileNotFoundError):
        cv_run(tmp_path)
    assert client.search_runs([mlflow.get_experiment_by_name("t18").experiment_id]) == []


def test_cv_run_logs_auc_pr_of_each_fold_for_paired_comparisons(client, package_dir):
    # T39 compares variants fold by fold: mean and std alone cannot give the paired differences
    run_id = cv_run(package_dir)
    history = client.get_metric_history(run_id, tracking.CV_FOLD_METRIC)
    assert [m.step for m in history] == [0, 1, 2, 3, 4]
    mean = client.get_run(run_id).data.metrics["cv_auc_pr"]
    assert sum(m.value for m in history) / 5 == pytest.approx(mean)


def test_cv_folds_are_the_same_for_every_variant(client, package_dir):
    # same seed and same y -> same folds, so per-fold values of two variants are comparable
    from sklearn.linear_model import LogisticRegression

    a = cv_run(package_dir)
    b = cv_run(package_dir, estimator=LogisticRegression(C=0.01, class_weight="balanced"))
    steps = lambda r: [m.step for m in client.get_metric_history(r, tracking.CV_FOLD_METRIC)]  # noqa: E731
    assert steps(a) == steps(b) == [0, 1, 2, 3, 4]


def test_cv_run_keeps_column_names_for_a_pipeline_that_selects_by_name(client, package_dir):
    # the T08 preprocessor finds the raw fields by name: a bare numpy array would crash fold 1
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    X, y = cv_data()
    frame = pd.DataFrame(X, columns=["age", "bmi", "avg_glucose_level"])
    pipe = make_pipeline(
        ColumnTransformer([("num", StandardScaler(), ["age", "bmi"])]),
        LogisticRegression(class_weight="balanced"),
    )
    run_id = cv_run(package_dir, estimator=pipe, X_train=frame, y_train=pd.Series(y))
    assert set(client.get_run(run_id).data.metrics) >= set(tracking.CV_METRIC_NAMES)


def test_cv_run_sets_the_tags_it_is_given(client, package_dir):
    run_id = cv_run(package_dir, tags={"imputer": "knn", "bmi_flag": "false"})
    tags = client.get_run(run_id).data.tags
    assert tags["imputer"] == "knn"
    assert tags["bmi_flag"] == "false"
    assert tags["evaluation"] == "cv_train"  # always set, the caller cannot drop it


def test_cv_run_cannot_override_the_evaluation_tag(client, package_dir):
    run_id = cv_run(package_dir, tags={"evaluation": "validation"})
    assert client.get_run(run_id).data.tags["evaluation"] == "cv_train"


def test_log_run_can_be_nested_under_an_active_run(client, package_dir):
    with mlflow.start_run(run_name="parent") as parent:
        child = run(package_dir, run_name="child", nested=True)
    assert client.get_run(child).data.tags["mlflow.parentRunId"] == parent.info.run_id
    assert set(client.get_run(child).data.metrics) == set(tracking.METRIC_NAMES)


def test_log_to_active_run_logs_into_the_run_that_is_open(client, package_dir):
    kwargs = dict(
        params={"model": "keras"},
        y_train=[0, 0, 1, 1],
        p_train=[0.1, 0.2, 0.8, 0.9],
        y_val=Y_TRUE,
        p_val=Y_PROBA,
        threshold=0.5,
        seed=42,
        data_version="split-v1",
        package_dir=package_dir,
    )
    with mlflow.start_run(run_name="parent") as parent:
        tracking.log_to_active_run(**kwargs)
    data = client.get_run(parent.info.run_id).data
    assert set(data.metrics) == set(tracking.METRIC_NAMES)
    assert data.params["threshold"] == "0.5"
