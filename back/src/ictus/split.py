"""Stratified 60/20/20 train/validation/test split, saved once and shared by every model.

Run `uv run python -m ictus.split` from `back/` to (re)create the files in `data/splits/`.
The split is deterministic (seed 42), so a fresh clone rebuilds exactly the same rows.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from ictus.config import RAW_CSV, SPLIT_DIR
from ictus.data import load_raw

SEED = 42
TARGET = "stroke"
UNSEEN_GENDER = "Other"  # one patient: too rare to learn, kept to test the serving path
PART_NAMES = ("train", "val", "test", "set_aside")


@dataclass(frozen=True)
class Split:
    train: pd.DataFrame
    val: pd.DataFrame
    test: pd.DataFrame
    set_aside: pd.DataFrame


def make_split(df: pd.DataFrame, seed: int = SEED) -> Split:
    """Set aside the `gender = Other` rows, then split the rest 60/20/20 stratified on stroke."""
    is_aside = df["gender"] == UNSEEN_GENDER
    usable = df[~is_aside]

    train, rest = train_test_split(
        usable, test_size=0.4, stratify=usable[TARGET], random_state=seed
    )
    val, test = train_test_split(rest, test_size=0.5, stratify=rest[TARGET], random_state=seed)

    parts = [train, val, test, df[is_aside]]
    return Split(*(part.reset_index(drop=True) for part in parts))


def save_split(split: Split, directory: Path = SPLIT_DIR) -> None:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name in PART_NAMES:
        getattr(split, name).to_csv(directory / f"{name}.csv", index=False)


def load_part(name: str, directory: Path = SPLIT_DIR) -> pd.DataFrame:
    """Read one part only, so that training code never has to open the test file."""
    path = Path(directory) / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Split file {path} not found. Create it with: uv run python -m ictus.split"
        )
    return pd.read_csv(path)


def load_split(directory: Path = SPLIT_DIR) -> Split:
    directory = Path(directory)
    missing = [n for n in PART_NAMES if not (directory / f"{n}.csv").exists()]
    if missing:
        raise FileNotFoundError(
            f"Split files {missing} not found in {directory}. "
            "Create them with: uv run python -m ictus.split"
        )
    return Split(*(load_part(n, directory) for n in PART_NAMES))


def main() -> None:
    split = make_split(load_raw(RAW_CSV))
    save_split(split)
    for name in PART_NAMES:
        part = getattr(split, name)
        print(f"{name:10s} {len(part):5,d} rows, {part[TARGET].sum():3d} strokes")
    print(f"Saved in {SPLIT_DIR}")


if __name__ == "__main__":
    main()
