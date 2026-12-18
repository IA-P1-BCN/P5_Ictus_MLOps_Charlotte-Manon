import pandas as pd
import pytest

from ictus.data import load_raw


def test_bmi_na_text_is_read_as_missing(raw):
    assert raw["bmi"].isna().sum() == 201
    assert pd.api.types.is_numeric_dtype(raw["bmi"])


def test_loader_keeps_every_row(raw):
    assert len(raw) == 5_110
    assert raw["stroke"].sum() == 249


def test_missing_file_explains_where_to_download_it(tmp_path):
    with pytest.raises(FileNotFoundError) as error:
        load_raw(tmp_path / "absent.csv")

    message = str(error.value)
    assert "kaggle.com" in message
    assert "README" in message
