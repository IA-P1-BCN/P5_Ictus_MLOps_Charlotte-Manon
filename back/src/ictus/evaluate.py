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


def save_training_curves(histories: dict[str, dict], path: Path) -> None:
    """Save loss and AUC-PR per epoch, train and validation, one column per model."""
    from matplotlib.figure import Figure  # dev dependency: the API image does not have it

    figure = Figure(figsize=(4.5 * len(histories), 6), layout="tight")
    axes = figure.subplots(2, len(histories), squeeze=False, sharex="col")
    for column, (name, history) in zip(axes.T, histories.items(), strict=True):
        for ax, metric in zip(column, ("loss", "auc_pr"), strict=True):
            ax.plot(history[metric], label="train")
            ax.plot(history[f"val_{metric}"], label="validation", linestyle="--")
            ax.set(ylabel=metric)
        column[0].set_title(name)
        column[1].set_xlabel("epoch")
    axes[0, 0].legend()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)


def save_importance_figure(permutation, coefficients, path: Path) -> None:
    """Save the AUC-PR lost per shuffled field and, when there are any, the model coefficients."""
    from matplotlib.figure import Figure  # dev dependency: the API image does not have it

    panels = 1 if coefficients is None else 2
    figure = Figure(figsize=(6 * panels, 4.5), layout="tight")
    axes = figure.subplots(1, panels, squeeze=False)[0]
    ranked = permutation.iloc[::-1]  # barh draws the first row at the bottom
    axes[0].barh(ranked.index, ranked["auc_pr_drop"], xerr=ranked["auc_pr_drop_std"])
    axes[0].set(xlabel="AUC-PR lost when the field is shuffled", title="Permutation (validation)")
    if coefficients is not None:
        top = coefficients.iloc[:10].iloc[::-1]
        axes[1].barh(top.index, top, color=["tab:red" if c > 0 else "tab:blue" for c in top])
        axes[1].axvline(0, color="grey", linewidth=0.8)
        axes[1].set(xlabel="coefficient (red: raises the score)", title="Logistic regression")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
