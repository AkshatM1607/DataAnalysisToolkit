"""
Data Loader Module — Handles file uploads and format detection.

WHY THIS FILE EXISTS:
- The original main.py had file loading logic mixed into the UI code.
- This module separates data ingestion into its own testable unit.
- It handles CSV, Excel, JSON, TXT, and Pickle formats.
- It auto-detects encoding issues and provides clear error messages.

HOW IT WORKS:
1. User uploads a file through Streamlit.
2. This module detects the file type from the extension.
3. It uses the appropriate Pandas reader to load the data.
4. Returns a clean DataFrame ready for analysis.
"""

import pandas as pd
import streamlit as st


@st.cache_data(show_spinner=False)
def load_file(uploaded_file) -> pd.DataFrame:
    """
    Load an uploaded file into a Pandas DataFrame.

    WHY @st.cache_data?
    - Streamlit reruns the entire script on every interaction.
    - Without caching, the file would be re-read on every button click.
    - @st.cache_data stores the result so it's only loaded once.

    Args:
        uploaded_file: A Streamlit UploadedFile object.

    Returns:
        pd.DataFrame: The loaded dataset.

    Raises:
        ValueError: If the file format is not supported.
    """
    filename = uploaded_file.name.lower()

    try:
        if filename.endswith(".csv"):
            # Try UTF-8 first, then fallback to latin-1 for edge cases
            try:
                df = pd.read_csv(uploaded_file)
            except UnicodeDecodeError:
                uploaded_file.seek(0)  # Reset file pointer
                df = pd.read_csv(uploaded_file, encoding="latin-1")

        elif filename.endswith(".txt"):
            df = pd.read_csv(uploaded_file, delimiter="\t")

        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)

        elif filename.endswith(".json"):
            df = pd.read_json(uploaded_file)

        elif filename.endswith(".pkl"):
            df = pd.read_pickle(uploaded_file)

        else:
            raise ValueError(
                f"Unsupported file format: {filename.split('.')[-1]}. "
                f"Supported formats: CSV, TXT, XLSX, XLS, JSON, PKL"
            )

        # Basic validation
        if df.empty:
            raise ValueError("The uploaded file is empty.")

        if len(df.columns) < 2:
            st.warning("Dataset has only 1 column. Some features may be limited.")

        return df

    except Exception as e:
        raise ValueError(f"Error loading file: {str(e)}")


def get_file_info(uploaded_file) -> dict:
    """
    Get metadata about the uploaded file.

    Returns:
        dict with keys: name, size_kb, type
    """
    return {
        "name": uploaded_file.name,
        "size_kb": round(uploaded_file.size / 1024, 2),
        "type": uploaded_file.name.split(".")[-1].upper(),
    }
