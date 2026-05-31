"""
Data Profiler Module — Automatically analyzes a dataset.

WHY THIS FILE EXISTS:
- Generates a comprehensive "profile" dictionary from any DataFrame.
- This profile is the CONTEXT that gets fed into the LLM for insight generation.
- The better the profile, the better the AI insights.

WHAT IT PRODUCES:
- Shape (rows × columns)
- Column types, missing values, unique counts
- Statistical summary (mean, median, std, min, max)
- Correlation matrix for numeric columns
- Memory usage
- Data quality score
"""

import pandas as pd
import numpy as np


def generate_profile(df: pd.DataFrame) -> dict:
    """
    Generate a comprehensive dataset profile.

    This is the MOST IMPORTANT function for AI insights because
    it creates the context that the LLM reads to understand your data.

    Args:
        df: The input DataFrame.

    Returns:
        A dictionary with all profile information.
    """
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    profile = {
        # ── Basic Info ──
        "n_rows": len(df),
        "n_columns": len(df.columns),
        "columns": df.columns.tolist(),
        "dtypes": {col: str(df[col].dtype) for col in df.columns},
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        # ── Memory ──
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
        # ── Missing Values ──
        "missing_values": df.isnull().sum().to_dict(),
        "missing_percentage": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
        "total_missing": int(df.isnull().sum().sum()),
        # ── Unique Values ──
        "unique_counts": {col: int(df[col].nunique()) for col in df.columns},
        # ── Duplicates ──
        "duplicate_rows": int(df.duplicated().sum()),
        # ── Statistics ──
        "statistics": {},
        # ── Correlations ──
        "correlations": {},
        "high_correlations": [],
        # ── Data Quality ──
        "quality_score": 0.0,
        # ── Column Details ──
        "column_details": {},
    }

    # ── Numeric Statistics ──
    if numeric_cols:
        stats = df[numeric_cols].describe().round(3).to_dict()
        profile["statistics"] = stats

        # Correlation matrix
        corr_matrix = df[numeric_cols].corr().round(3)
        profile["correlations"] = corr_matrix.to_dict()

        # Find high correlations (above 0.7, exclude self-correlation)
        high_corrs = []
        for i, col1 in enumerate(numeric_cols):
            for col2 in numeric_cols[i + 1:]:
                corr_val = corr_matrix.loc[col1, col2]
                if abs(corr_val) > 0.7:
                    high_corrs.append({
                        "column_1": col1,
                        "column_2": col2,
                        "correlation": round(float(corr_val), 3),
                        "strength": "strong" if abs(corr_val) > 0.85 else "moderate",
                    })
        profile["high_correlations"] = high_corrs

    # ── Per-Column Details ──
    for col in df.columns:
        detail = {
            "dtype": str(df[col].dtype),
            "missing": int(df[col].isnull().sum()),
            "unique": int(df[col].nunique()),
        }
        if col in numeric_cols:
            detail.update({
                "mean": round(float(df[col].mean()), 3),
                "median": round(float(df[col].median()), 3),
                "std": round(float(df[col].std()), 3),
                "min": float(df[col].min()),
                "max": float(df[col].max()),
                "skewness": round(float(df[col].skew()), 3),
            })
        elif col in categorical_cols:
            top_values = df[col].value_counts().head(5).to_dict()
            detail["top_values"] = {str(k): int(v) for k, v in top_values.items()}
        profile["column_details"][col] = detail

    # ── Data Quality Score (0-100) ──
    profile["quality_score"] = _calculate_quality_score(df, profile)

    return profile


def _calculate_quality_score(df: pd.DataFrame, profile: dict) -> float:
    """
    Calculate a data quality score from 0 to 100.

    Scoring:
    - Completeness (40%): % of non-null values
    - Uniqueness (20%): Low duplicate rate
    - Consistency (20%): Columns have consistent types
    - Validity (20%): No extreme outliers in numeric columns
    """
    n_cells = df.shape[0] * df.shape[1]

    # Completeness: what percentage of cells are NOT null?
    completeness = (1 - profile["total_missing"] / max(n_cells, 1)) * 40

    # Uniqueness: low duplicate rows is good
    dup_ratio = profile["duplicate_rows"] / max(len(df), 1)
    uniqueness = (1 - dup_ratio) * 20

    # Consistency: all columns have valid dtypes (simplified check)
    consistency = 20  # Full marks by default for loaded data

    # Validity: check for extreme outliers using IQR
    validity_score = 20
    numeric_cols = profile["numeric_columns"]
    if numeric_cols:
        outlier_cols = 0
        for col in numeric_cols:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                outliers = ((df[col] < q1 - 3 * iqr) | (df[col] > q3 + 3 * iqr)).sum()
                if outliers > len(df) * 0.05:  # More than 5% outliers
                    outlier_cols += 1
        if numeric_cols:
            validity_score = (1 - outlier_cols / len(numeric_cols)) * 20

    total = completeness + uniqueness + consistency + validity_score
    return round(min(total, 100), 1)


def detect_anomalies(df: pd.DataFrame) -> list:
    """
    Detect statistical anomalies using the IQR method.

    WHY: Anomaly detection is a key insight type. The LLM uses these
    detected anomalies to generate "Region X shows abnormal spikes" insights.

    Returns:
        List of dicts with column, count, and percentage of anomalies.
    """
    anomalies = []
    numeric_cols = df.select_dtypes(include=["number"]).columns

    for col in numeric_cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
        count = int(outlier_mask.sum())

        if count > 0:
            anomalies.append({
                "column": col,
                "count": count,
                "percentage": round(count / len(df) * 100, 2),
                "lower_bound": round(float(lower_bound), 3),
                "upper_bound": round(float(upper_bound), 3),
            })

    return anomalies


def get_profile_summary_text(profile: dict) -> str:
    """
    Convert profile dict into a readable text string for LLM prompts.

    WHY: The LLM needs a TEXT description, not a Python dict.
    This function creates a human-readable summary the LLM can understand.
    """
    lines = []
    lines.append(f"Dataset: {profile['n_rows']} rows × {profile['n_columns']} columns")
    lines.append(f"Memory: {profile['memory_mb']} MB")
    lines.append(f"Data Quality Score: {profile['quality_score']}/100")
    lines.append(f"Total Missing Values: {profile['total_missing']}")
    lines.append(f"Duplicate Rows: {profile['duplicate_rows']}")

    lines.append("\n--- COLUMNS ---")
    for col, detail in profile["column_details"].items():
        dtype = detail["dtype"]
        missing = detail["missing"]
        unique = detail["unique"]
        line = f"  • {col} ({dtype}): {unique} unique, {missing} missing"
        if "mean" in detail:
            line += f", mean={detail['mean']}, median={detail['median']}, range=[{detail['min']}, {detail['max']}]"
        if "top_values" in detail:
            top = list(detail["top_values"].items())[:3]
            top_str = ", ".join(f"{k}({v})" for k, v in top)
            line += f", top_values=[{top_str}]"
        lines.append(line)

    if profile["high_correlations"]:
        lines.append("\n--- HIGH CORRELATIONS ---")
        for hc in profile["high_correlations"]:
            lines.append(
                f"  • {hc['column_1']} ↔ {hc['column_2']}: "
                f"{hc['correlation']} ({hc['strength']})"
            )

    return "\n".join(lines)
