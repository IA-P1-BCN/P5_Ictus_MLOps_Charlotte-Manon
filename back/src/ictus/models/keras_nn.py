"""Keras dense network of the stroke classifier (T13): 64 -> 32, Dropout, L2, EarlyStopping."""

from dataclasses import dataclass
from pathlib import Path

import keras
import numpy as np
from sklearn.utils.class_weight import compute_class_weight

from ictus.config import MODELS_DIR
from ictus.preprocessing import build_preprocessor
from ictus.split import TARGET, load_part
from ictus.tracking import compute_metrics

MODEL_FILE = "keras_nn.keras"
THRESHOLD = 0.5  # untuned on purpose: the real threshold is chosen on validation (T14)


@dataclass(frozen=True)
class KerasConfig:
    """Every knob of the network in one place; change a value here, not in the code."""

    units: tuple[int, ...] = (64, 32)  # neurons of each hidden layer
    dropout: float = 0.3  # share of neurons switched off at each training step
    l2: float = 1e-3  # strength of the penalty on large weights
    learning_rate: float = 1e-3  # size of one weight update
    epochs: int = 200  # upper bound: early stopping usually stops much sooner
    batch_size: int = 64
    patience: int = 10  # epochs without improvement before early stopping fires
    seed: int = 42
    class_weight: bool = False  # True: errors on the rare positive class weigh more in the loss


def balanced_class_weight(y: np.ndarray) -> dict[int, float]:
    """Weight of each class so both count the same in the loss: n / (2 * class count).

    The same formula as `class_weight="balanced"` of the sklearn baseline, so models compare fairly.
    """
    classes = np.unique(y)
    weights = compute_class_weight("balanced", classes=classes, y=y)
    return dict(zip(classes.tolist(), weights, strict=True))


def build_model(n_features: int, config: KerasConfig) -> keras.Sequential:
    """Dense network ending in one sigmoid neuron: the probability of stroke."""
    layers: list[keras.layers.Layer] = [keras.Input(shape=(n_features,))]
    for n_units in config.units:
        layers.append(
            keras.layers.Dense(
                n_units, activation="relu", kernel_regularizer=keras.regularizers.l2(config.l2)
            )
        )
        layers.append(keras.layers.Dropout(config.dropout))
    layers.append(keras.layers.Dense(1, activation="sigmoid"))

    model = keras.Sequential(layers)
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config.learning_rate),
        loss="binary_crossentropy",
        # Threshold-free, so it can be plotted per epoch (recall at 0.5 is 0 on both splits).
        metrics=[keras.metrics.AUC(curve="PR", name="auc_pr")],
    )
    return model


def fit_keras(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    config: KerasConfig | None = None,
    callbacks: list[keras.callbacks.Callback] | None = None,
) -> tuple[keras.Sequential, keras.callbacks.History]:
    """Train with early stopping on validation loss; return (model, history).

    `callbacks` run after the early stopping one (T22 uses one to prune a bad Optuna trial).

    The seed is set before the network is built: the starting weights are drawn there.
    """
    config = config or KerasConfig()
    keras.utils.set_random_seed(config.seed)
    model = build_model(X_train.shape[1], config)
    early_stopping = keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=config.patience, restore_best_weights=True
    )
    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=config.epochs,
        batch_size=config.batch_size,
        callbacks=[early_stopping, *(callbacks or [])],
        class_weight=balanced_class_weight(y_train) if config.class_weight else None,
        verbose=0,
    )
    return model, history


def save_model(model: keras.Model, path: Path) -> Path:
    """Write the network in the native `.keras` format (never pickle a Keras model)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    model.save(path)
    return path


def load_model(path: Path) -> keras.Model:
    return keras.saving.load_model(Path(path))


def run() -> None:
    """Fit on train, score on validation, save the network. The test split is never read.

    Only the bare network is saved, not the fitted preprocessor nor the threshold: it cannot
    score a raw patient record. The model package (T20) is what does that.
    """
    train, val = load_part("train"), load_part("val")
    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(train).astype("float32")  # fit on train only
    X_val = preprocessor.transform(val).astype("float32")
    y_train, y_val = train[TARGET].to_numpy(), val[TARGET].to_numpy()

    model, history = fit_keras(X_train, y_train, X_val, y_val)
    print(f"Saved in {save_model(model, MODELS_DIR / MODEL_FILE)}")
    val_loss = history.history["val_loss"]
    print(f"Stopped after {len(val_loss)} epochs, best epoch {int(np.argmin(val_loss)) + 1}")

    p_val = model.predict(X_val, verbose=0).ravel()
    metrics = compute_metrics(y_val, p_val, THRESHOLD)

    print(f"Validation metrics at threshold {THRESHOLD}:")
    for name, value in metrics.items():
        print(f"  {name:14s} {value:.3f}")
    # At 0.5 recall is 0 on train and validation alike: a gap of 0.000 would prove nothing.
    print("Train-validation gap: not reported until the threshold is tuned (T14, T19).")


if __name__ == "__main__":
    run()
