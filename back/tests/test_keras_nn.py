"""Tests of the Keras dense network (T13).

Synthetic data on purpose: no CSV and no preprocessor needed, so the tests are fast.
The labels are noisy, so the validation loss stops improving quickly and early stopping fires.
"""

import keras
import numpy as np
import pytest

from ictus.models.keras_nn import KerasConfig, build_model, fit_keras, load_model, save_model

N_FEATURES = 12


@pytest.fixture(scope="module")
def data():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, N_FEATURES)).astype("float32")
    y = (X[:, 0] + rng.normal(scale=2.0, size=600) > 1.5).astype(int)
    return X[:400], y[:400], X[400:], y[400:]


def test_architecture_follows_the_config():
    config = KerasConfig(units=(8, 4), dropout=0.2, l2=0.01, learning_rate=0.005)
    model = build_model(N_FEATURES, config)

    dense = [layer for layer in model.layers if isinstance(layer, keras.layers.Dense)]
    dropouts = [layer for layer in model.layers if isinstance(layer, keras.layers.Dropout)]

    assert [layer.units for layer in dense] == [8, 4, 1]
    assert dense[-1].activation.__name__ == "sigmoid"
    assert [layer.rate for layer in dropouts] == [0.2, 0.2]
    for layer in dense[:-1]:
        assert float(layer.kernel_regularizer.l2) == pytest.approx(0.01)
    assert float(model.optimizer.learning_rate) == pytest.approx(0.005)


def test_default_architecture_is_64_then_32():
    model = build_model(N_FEATURES, KerasConfig())
    dense = [layer for layer in model.layers if isinstance(layer, keras.layers.Dense)]
    assert [layer.units for layer in dense] == [64, 32, 1]


def test_output_is_a_probability(data):
    X_train, y_train, X_val, y_val = data
    model, _ = fit_keras(X_train, y_train, X_val, y_val, KerasConfig(epochs=2))

    proba = model.predict(X_val, verbose=0)

    assert proba.shape == (len(X_val), 1)
    assert ((proba >= 0) & (proba <= 1)).all()


def test_early_stopping_stops_and_keeps_the_best_weights(data):
    X_train, y_train, X_val, y_val = data
    config = KerasConfig(epochs=200, patience=3)
    model, history = fit_keras(X_train, y_train, X_val, y_val, config)

    val_loss = history.history["val_loss"]
    assert len(val_loss) < config.epochs  # stopped before the epoch budget
    # The weights kept are those of the best validation epoch, not those of the last one.
    assert float(model.evaluate(X_val, y_val, verbose=0)) == pytest.approx(min(val_loss), rel=1e-3)


def test_saved_keras_file_reloads_with_the_same_predictions(data, tmp_path):
    X_train, y_train, X_val, y_val = data
    model, _ = fit_keras(X_train, y_train, X_val, y_val, KerasConfig(epochs=2))

    path = save_model(model, tmp_path / "network.keras")
    reloaded = load_model(path)

    assert path.suffix == ".keras"
    np.testing.assert_allclose(
        model.predict(X_val[:20], verbose=0),
        reloaded.predict(X_val[:20], verbose=0),
        atol=1e-6,
    )


def test_same_seed_twice_gives_the_same_predictions(data):
    X_train, y_train, X_val, y_val = data
    config = KerasConfig(epochs=5)

    first, _ = fit_keras(X_train, y_train, X_val, y_val, config)
    second, _ = fit_keras(X_train, y_train, X_val, y_val, config)

    np.testing.assert_allclose(
        first.predict(X_val, verbose=0), second.predict(X_val, verbose=0), atol=1e-5
    )
