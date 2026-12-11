"""The one preprocessing code path of training and serving (`docs/tech.md` §1)."""

from typing import Literal

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HIGH_GLUCOSE_MG_DL = 126  # fixed clinical threshold (diabetic range), not learned from data
KNN_NEIGHBOURS = 5

NUMERIC = ["age", "avg_glucose_level", "bmi"]
BINARY = ["hypertension", "heart_disease"]
CATEGORIES = {
    "gender": ["Female", "Male"],
    "ever_married": ["No", "Yes"],
    "work_type": ["Govt_job", "Private", "Self-employed", "children"],
    "Residence_type": ["Rural", "Urban"],
    "smoking_status": ["Unknown", "formerly smoked", "never smoked", "smokes"],
}
RAW_FIELDS = [*NUMERIC, *BINARY, *CATEGORIES]


class DerivedFields(TransformerMixin, BaseEstimator):
    """Pick the raw fields by name, merge the rare work type and add the flags."""

    def __init__(self, bmi_flag: bool = True):
        self.bmi_flag = bmi_flag

    def fit(self, X: pd.DataFrame, y=None):
        return self

    def __sklearn_is_fitted__(self) -> bool:
        return True

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        missing = [field for field in RAW_FIELDS if field not in X.columns]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")
        fields = X[RAW_FIELDS].astype(dict.fromkeys(NUMERIC, float))
        fields["work_type"] = fields["work_type"].replace("Never_worked", "children")
        if self.bmi_flag:
            fields["bmi_missing"] = fields["bmi"].isna().astype(int)
        fields["high_glucose"] = (fields["avg_glucose_level"] >= HIGH_GLUCOSE_MG_DL).astype(int)
        return fields

    def get_feature_names_out(self, input_features=None) -> np.ndarray:
        flags = ["bmi_missing"] if self.bmi_flag else []
        return np.array([*RAW_FIELDS, *flags, "high_glucose"], dtype=object)


class BmiImputer(TransformerMixin, BaseEstimator):
    """Fill the blank `bmi` of the encoded table, with the median or from the nearest rows.

    Columns are addressed by position. KNN measures the distance on `distance_columns` only.
    """

    def __init__(self, strategy: str, bmi_column: int, distance_columns: tuple[int, ...] = ()):
        self.strategy = strategy
        self.bmi_column = bmi_column
        self.distance_columns = distance_columns

    def fit(self, X, y=None):
        table = np.asarray(X, dtype=float)
        self.n_features_in_ = table.shape[1]
        if self.strategy == "knn":
            self.used_ = list(self.distance_columns)
            self.imputer_ = KNNImputer(n_neighbors=KNN_NEIGHBOURS)
        else:
            self.used_ = [self.bmi_column]
            self.imputer_ = SimpleImputer(strategy="median")
        self.imputer_.fit(table[:, self.used_])
        return self

    def transform(self, X) -> np.ndarray:
        table = np.array(X, dtype=float)  # a copy: the input is left as it was
        filled = self.imputer_.transform(table[:, self.used_])
        table[:, self.bmi_column] = filled[:, self.used_.index(self.bmi_column)]
        return table

    def get_feature_names_out(self, input_features=None) -> np.ndarray:
        return np.asarray(input_features, dtype=object)


def build_preprocessor(
    bmi_imputer: Literal["median", "knn"] = "median", bmi_flag: bool = True
) -> Pipeline:
    """Unfitted preprocessor; fit it on train only (or on the training folds)."""
    if bmi_imputer not in ("median", "knn"):
        raise ValueError(f"bmi_imputer must be 'median' or 'knn', not {bmi_imputer!r}")
    flags = ["bmi_missing"] if bmi_flag else []
    passthrough = [*BINARY, *flags, "high_glucose"]
    # Scaling comes before filling so that glucose does not dominate the KNN distance.
    encode = ColumnTransformer(
        [
            ("num", StandardScaler(), NUMERIC),
            ("flags", "passthrough", passthrough),
            (
                "cat",
                OneHotEncoder(
                    categories=list(CATEGORIES.values()),
                    handle_unknown="ignore",
                    sparse_output=False,
                ),
                list(CATEGORIES),
            ),
        ],
        verbose_feature_names_out=False,
    )
    # One-hot columns would outweigh age and glucose; a flag would pull blank rows together.
    # `bmi` is listed because the imputer needs the column it fills.
    encoded_first = [*NUMERIC, *passthrough]  # the one-hot columns come after these
    distance_columns = tuple(
        encoded_first.index(column) for column in [*NUMERIC, *BINARY, "high_glucose"]
    )
    return Pipeline(
        [
            ("fields", DerivedFields(bmi_flag)),
            ("encode", encode),
            ("impute", BmiImputer(bmi_imputer, NUMERIC.index("bmi"), distance_columns)),
        ]
    )
