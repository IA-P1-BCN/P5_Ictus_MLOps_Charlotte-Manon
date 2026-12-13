"""Evaluation figures, shared by every model."""

from pathlib import Path

import numpy as np
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

LABELS = ("no stroke", "stroke")


def save_confusion_matrix(y_true, y_pred, path: Path, title: str) -> np.ndarray:
    """Save the 2x2 confusion matrix as a figure and return it (rows actual, columns predicted)."""
    from matplotlib.figure import Figure  # dev dependency: the API image does not have it

    matrix = confusion_matrix(y_true, y_pred, labels=[0, 1])
    figure = Figure(figsize=(4.5, 4), layout="tight")  # no pyplot: works without a display
    axes = figure.subplots()
    ConfusionMatrixDisplay(matrix, display_labels=LABELS).plot(
        ax=axes, cmap="Blues", colorbar=False
    )
    axes.set_title(title)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
    return matrix


def save_threshold_curve(scan, chosen: float | None, path: Path, title: str) -> None:
    """Save recall and precision against the threshold, with the chosen threshold marked."""
    from matplotlib.figure import Figure  # dev dependency: the API image does not have it

    figure = Figure(figsize=(6, 4), layout="tight")
    axes = figure.subplots()
    axes.plot(scan["threshold"], scan["recall"], label="recall")
    axes.plot(scan["threshold"], scan["precision"], label="precision")
    if chosen is not None:
        axes.axvline(chosen, color="grey", linestyle="--", label=f"chosen: {chosen:.2f}")
    axes.set(xlabel="threshold", ylabel="validation score", title=title, ylim=(0, 1.02))
    axes.legend()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
