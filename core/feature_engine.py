"""
Feature Engineering Module — Create new features from existing data.

WHY: Feature engineering is crucial for ML model performance.
This module provides common transformations extracted from original main.py.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import (
    StandardScaler,
    MinMaxScaler,
    RobustScaler,
    PolynomialFeatures,
)


def apply_scaling(df: pd.DataFrame, columns: list, method: str = "standard") -> pd.DataFrame:
    """
    Scale numeric columns using the selected method.

    Args:
        method: "standard" (z-score), "minmax" (0-1), or "robust" (IQR-based)
    """
    df = df.copy()
    scalers = {
        "standard": StandardScaler(),
        "minmax": MinMaxScaler(),
        "robust": RobustScaler(),
    }
    scaler = scalers.get(method, StandardScaler())
    df[columns] = scaler.fit_transform(df[columns])
    return df


def create_polynomial_features(df: pd.DataFrame, columns: list, degree: int = 2) -> pd.DataFrame:
    """Create polynomial features for the selected columns."""
    df = df.copy()
    poly = PolynomialFeatures(degree=degree, include_bias=False)
    poly_data = poly.fit_transform(df[columns])
    feature_names = poly.get_feature_names_out(columns)
    df_poly = pd.DataFrame(poly_data, columns=feature_names, index=df.index)
    # Only add the NEW features (not the originals which are already in df)
    new_cols = [c for c in feature_names if c not in columns]
    return pd.concat([df, df_poly[new_cols]], axis=1)


def apply_binning(df: pd.DataFrame, column: str, bins: int = 5, labels: list = None) -> pd.DataFrame:
    """Bin a numeric column into discrete intervals."""
    df = df.copy()
    col_name = f"{column}_binned"
    df[col_name] = pd.cut(df[column], bins=bins, labels=labels)
    return df


def apply_log_transform(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """Apply log1p transformation (handles zeros) to numeric columns."""
    df = df.copy()
    for col in columns:
        df[f"{col}_log"] = np.log1p(df[col])
    return df


def encode_categorical(df: pd.DataFrame, columns: list, method: str = "onehot") -> pd.DataFrame:
    """
    Encode categorical columns.

    Args:
        method: "onehot" (one-hot encoding) or "label" (integer encoding)
    """
    df = df.copy()
    if method == "onehot":
        df = pd.get_dummies(df, columns=columns, drop_first=True)
    elif method == "label":
        for col in columns:
            df[col] = df[col].astype("category").cat.codes
    return df
