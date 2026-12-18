import pandas as pd
import pytest

from ictus.split import SEED, load_part, load_split, make_split, save_split

PARTS = ("train", "val", "test")


@pytest.fixture(scope="module")
def split(raw):
    return make_split(raw)


def test_default_seed_is_42():
    assert SEED == 42


def test_sizes_are_60_20_20_of_the_usable_rows(split):
    usable = 5_110 - 1
    assert len(split.train) == pytest.approx(0.6 * usable, abs=1)
    assert len(split.val) == pytest.approx(0.2 * usable, abs=1)
    assert len(split.test) == pytest.approx(0.2 * usable, abs=1)


@pytest.mark.parametrize("part", PARTS)
def test_stroke_rate_is_preserved_in_each_part(split, part):
    rate = getattr(split, part)["stroke"].mean()
    assert rate == pytest.approx(249 / 5_109, abs=0.003)


@pytest.mark.parametrize("part", PARTS)
def test_each_part_has_at_least_40_positives(split, part):
    assert getattr(split, part)["stroke"].sum() >= 40


def test_same_seed_gives_the_same_rows(raw):
    first, second = make_split(raw), make_split(raw)
    for part in PARTS:
        assert getattr(first, part)["id"].tolist() == getattr(second, part)["id"].tolist()


def test_other_seed_changes_the_rows(raw, split):
    other = make_split(raw, seed=7)
    assert other.train["id"].tolist() != split.train["id"].tolist()


def test_other_gender_is_set_aside_and_in_no_part(split):
    assert split.set_aside["gender"].tolist() == ["Other"]
    for part in PARTS:
        assert "Other" not in set(getattr(split, part)["gender"])


def test_parts_are_disjoint_and_cover_the_dataset(raw, split):
    id_sets = [set(getattr(split, p)["id"]) for p in (*PARTS, "set_aside")]
    assert sum(len(s) for s in id_sets) == len(raw)
    assert set.union(*id_sets) == set(raw["id"])


def test_split_does_not_modify_the_input(raw):
    before = raw.copy()
    make_split(raw)
    pd.testing.assert_frame_equal(raw, before)


def test_save_then_load_gives_the_same_split(split, tmp_path):
    save_split(split, tmp_path)

    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "set_aside.csv",
        "test.csv",
        "train.csv",
        "val.csv",
    ]
    loaded = load_split(tmp_path)
    for part in (*PARTS, "set_aside"):
        pd.testing.assert_frame_equal(getattr(loaded, part), getattr(split, part))


def test_load_split_without_files_says_how_to_create_them(tmp_path):
    with pytest.raises(FileNotFoundError, match="ictus.split"):
        load_split(tmp_path)


def test_one_part_can_be_loaded_without_the_others(split, tmp_path):
    save_split(split, tmp_path)
    (tmp_path / "test.csv").unlink()

    assert len(load_part("val", tmp_path)) == len(split.val)
