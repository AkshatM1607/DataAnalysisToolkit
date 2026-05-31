"""
Data Cleaner Module — All cleaning operations.

WHY: Extracted from original main.py so it's reusable and testable.
Each function takes a DataFrame, performs one cleaning operation, and returns it.
"""

import pandas as pd
import numpy as np


def drop_missing(df: pd.DataFrame, columns: list = None) -> pd.DataFrame:
    """Drop rows with missing values, optionally only in specified columns."""
    if columns:
        return df.dropna(subset=columns)
    return df.dropna()


def fill_missing(df: pd.DataFrame, strategy: str = "mean", columns: list = None, fill_value=None) -> pd.DataFrame:
    """
    Fill missing values using the given strategy.

    Args:
        df: Input DataFrame.
        strategy: "mean", "median", "mode", "constant"
        columns: Columns to fill. None = all columns.
        fill_value: Value to use when strategy is "constant".
    """
    df = df.copy()
    target_cols = columns if columns else df.columns.tolist()

    for col in target_cols:
        if df[col].isnull().sum() == 0:
            continue

        if strategy == "mean" and np.issubdtype(df[col].dtype, np.number):
            df[col] = df[col].fillna(df[col].mean())
        elif strategy == "median" and np.issubdtype(df[col].dtype, np.number):
            df[col] = df[col].fillna(df[col].median())
        elif strategy == "mode":
            mode_val = df[col].mode()
            if not mode_val.empty:
                df[col] = df[col].fillna(mode_val.iloc[0])
        elif strategy == "constant":
            df[col] = df[col].fillna(fill_value if fill_value is not None else 0)

    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows."""
    return df.drop_duplicates()


def convert_dtype(df: pd.DataFrame, column: str, target_type: str) -> pd.DataFrame:
    """Convert a column to the specified data type."""
    df = df.copy()
    try:
        if target_type == "int":
            df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")
        elif target_type == "float":
            df[column] = pd.to_numeric(df[column], errors="coerce")
        elif target_type == "str":
            df[column] = df[column].astype(str)
        elif target_type == "datetime":
            df[column] = pd.to_datetime(df[column], errors="coerce")
        elif target_type == "category":
            df[column] = df[column].astype("category")
    except Exception as e:
        raise ValueError(f"Cannot convert '{column}' to {target_type}: {e}")
    return df


def remove_outliers(df: pd.DataFrame, column: str, method: str = "iqr", threshold: float = 1.5) -> pd.DataFrame:
    """
    Remove outliers from a numeric column.

    Methods:
        - "iqr": Interquartile Range method
        - "zscore": Z-score method (threshold = number of std devs)
    """
    df = df.copy()
    if method == "iqr":
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        df = df[(df[column] >= lower) & (df[column] <= upper)]
    elif method == "zscore":
        mean = df[column].mean()
        std = df[column].std()
        if std > 0:
            z_scores = (df[column] - mean) / std
            df = df[z_scores.abs() <= threshold]
    return df
