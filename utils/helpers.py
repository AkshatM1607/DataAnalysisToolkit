"""
Shared utility functions used across the entire application.

WHY THIS FILE EXISTS:
- Avoids duplicating helper code in multiple modules.
- Functions like download_link, number formatting, dataframe truncation
  are needed by both UI and AI layers.
"""

import io
import pandas as pd
import streamlit as st


def download_link(df: pd.DataFrame, filename: str):
    """
    Generate a Streamlit download button for a DataFrame.

    Args:
        df: The DataFrame to download.
        filename: Name for the downloaded file.
    """
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return st.download_button(
        label="📥 Download Dataset",
        data=buffer.getvalue(),
        file_name=filename,
        mime="text/csv",
    )


def format_number(value: float) -> str:
    """
    Format large numbers for display in KPI cards.

    Examples:
        1234 → "1,234"
        1500000 → "1.5M"
        0.8543 → "85.4%"
    """
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    elif abs(value) >= 1_000:
        return f"{value:,.0f}"
    elif 0 < abs(value) < 1:
        return f"{value:.1%}"
    else:
        return f"{value:,.2f}"


def truncate_df_for_prompt(df: pd.DataFrame, max_rows: int = 5) -> str:
    """
    Convert a DataFrame to a compact string for LLM prompts.

    WHY: LLMs have token limits. We can't send the entire dataset.
    Instead, we send a small sample so the LLM understands the structure.

    Args:
        df: Full DataFrame.
        max_rows: Number of sample rows to include.

    Returns:
        A string representation of the DataFrame head.
    """
    return df.head(max_rows).to_string(index=False, max_colwidth=50)


def get_dtype_summary(df: pd.DataFrame) -> dict:
    """
    Summarize column data types into categories.

    Returns dict like: {"numeric": 5, "categorical": 3, "datetime": 1}
    """
    numeric = len(df.select_dtypes(include=["number"]).columns)
    categorical = len(df.select_dtypes(include=["object", "category"]).columns)
    datetime = len(df.select_dtypes(include=["datetime"]).columns)
    boolean = len(df.select_dtypes(include=["bool"]).columns)
    return {
        "numeric": numeric,
        "categorical": categorical,
        "datetime": datetime,
        "boolean": boolean,
    }
