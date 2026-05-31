"""
Page 5 — ML Studio: Model building, AutoML, cleaning, feature engineering, scaling.

All original main.py features (cleaning, scaling, feature engineering, model building,
hyperparameter tuning, cross-validation) rebuilt here with better UI + AutoML.
"""

import streamlit as st
import numpy as np
import plotly.express as px

from core.data_cleaner import drop_missing, fill_missing, remove_duplicates, convert_dtype, remove_outliers
from core.feature_engine import apply_scaling, create_polynomial_features, apply_binning, apply_log_transform, encode_categorical
from core.ml_engine import train_model, auto_ml
from ui.components import render_section_header, render_divider, render_kpi_card
from utils.helpers import download_link


def render(df):
    """Render the ML studio page."""
    render_section_header("ml", "ML Studio")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Data Cleaning", "Feature Engineering", "Model Building", "AutoML"
    ])

    # ═══════ TAB 1: Data Cleaning ═══════
    with tab1:
        st.markdown("#### Data Cleaning Operations")
        working_df = df.copy()

        # Missing values summary
        missing = working_df.isnull().sum()
        has_missing = missing[missing > 0]
        if len(has_missing) > 0:
            st.warning(f"{len(has_missing)} columns have missing values (total: {has_missing.sum()})")
            st.dataframe(has_missing.reset_index().rename(columns={"index": "Column", 0: "Missing Count"}), use_container_width=True)

            op = st.selectbox("Select operation", ["Fill Missing (Mean)", "Fill Missing (Median)", "Fill Missing (Mode)", "Drop Missing Rows", "Remove Duplicates"])
            if st.button("Apply Cleaning", key="clean_btn"):
                if "Fill" in op:
                    strategy = op.split("(")[1].strip(")").lower()
                    working_df = fill_missing(working_df, strategy=strategy)
                elif "Drop" in op:
                    working_df = drop_missing(working_df)
                elif "Duplicate" in op:
                    working_df = remove_duplicates(working_df)
                st.session_state.df = working_df
                st.success(f"Applied: {op}")
                st.dataframe(working_df.head(), use_container_width=True)
        else:
            st.success("No missing values!")

        # Outlier removal
        st.markdown("#### Outlier Removal")
        numeric_cols = working_df.select_dtypes(include=["number"]).columns.tolist()
        if numeric_cols:
            outlier_col = st.selectbox("Select column", numeric_cols, key="outlier_col")
            if st.button("Remove Outliers (IQR)", key="outlier_btn"):
                working_df = remove_outliers(working_df, outlier_col)
                st.session_state.df = working_df
                st.success(f"Outliers removed from {outlier_col}. New shape: {working_df.shape}")

        download_link(working_df, "cleaned_dataset.csv")

    # ═══════ TAB 2: Feature Engineering ═══════
    with tab2:
        st.markdown("#### Feature Engineering")
        working_df = st.session_state.get("df", df).copy()
        numeric_cols = working_df.select_dtypes(include=["number"]).columns.tolist()
        cat_cols = working_df.select_dtypes(include=["object", "category"]).columns.tolist()

        operation = st.selectbox("Select operation", [
            "Scaling", "Log Transform", "Polynomial Features", "Binning", "Encode Categorical"
        ])

        if operation == "Scaling":
            cols = st.multiselect("Select columns to scale", numeric_cols)
            method = st.selectbox("Scaling method", ["standard", "minmax", "robust"])
            if cols and st.button("Apply Scaling"):
                working_df = apply_scaling(working_df, cols, method)
                st.session_state.df = working_df
                st.success(f"{method} scaling applied to {len(cols)} columns")
                st.dataframe(working_df.head(), use_container_width=True)

        elif operation == "Log Transform":
            cols = st.multiselect("Select columns", numeric_cols, key="log_cols")
            if cols and st.button("Apply Log Transform"):
                working_df = apply_log_transform(working_df, cols)
                st.session_state.df = working_df
                st.success(f"Log transform applied. New columns added.")
                st.dataframe(working_df.head(), use_container_width=True)

        elif operation == "Polynomial Features":
            cols = st.multiselect("Select columns", numeric_cols, key="poly_cols")
            degree = st.slider("Degree", 2, 4, 2)
            if cols and st.button("Create Polynomial Features"):
                working_df = create_polynomial_features(working_df, cols, degree)
                st.session_state.df = working_df
                st.success(f"Polynomial features (degree {degree}) created.")
                st.dataframe(working_df.head(), use_container_width=True)

        elif operation == "Binning":
            col = st.selectbox("Select column", numeric_cols, key="bin_col")
            bins = st.slider("Number of bins", 2, 20, 5)
            if col and st.button("Apply Binning"):
                working_df = apply_binning(working_df, col, bins)
                st.session_state.df = working_df
                st.success(f"Binned {col} into {bins} intervals")
                st.dataframe(working_df.head(), use_container_width=True)

        elif operation == "Encode Categorical":
            cols = st.multiselect("Select categorical columns", cat_cols, key="enc_cols")
            method = st.selectbox("Encoding method", ["onehot", "label"])
            if cols and st.button("Apply Encoding"):
                working_df = encode_categorical(working_df, cols, method)
                st.session_state.df = working_df
                st.success(f"{method} encoding applied")
                st.dataframe(working_df.head(), use_container_width=True)

        download_link(working_df, "engineered_dataset.csv")

    # ═══════ TAB 3: Model Building ═══════
    with tab3:
        st.markdown("#### Train a Model")
        working_df = st.session_state.get("df", df).copy()

        target_col = st.selectbox("Select target column", working_df.columns.tolist())
        model_name = st.selectbox("Select model", ["random_forest", "logistic", "gradient_boosting", "decision_tree"])
        test_size = st.slider("Test size", 0.1, 0.4, 0.2, 0.05)

        if st.button("Train Model", type="primary"):
            with st.spinner("Training model..."):
                try:
                    result = train_model(working_df, target_col, model_name, test_size)
                    st.success(f"{result['model_name']} trained successfully!")

                    # Show metrics
                    c1, c2 = st.columns(2)
                    if result["task_type"] == "classification":
                        c1.metric("Accuracy", f"{result['accuracy']:.4f}")
                        c2.metric("F1 Score", f"{result['f1_score']:.4f}")
                        st.text("Classification Report:")
                        st.code(result["report"])
                    else:
                        c1.metric("R² Score", f"{result['r2_score']:.4f}")
                        c2.metric("RMSE", f"{result['rmse']:.4f}")

                    # Feature importance
                    if "feature_importances" in result:
                        st.markdown("#### Feature Importances")
                        imp = result["feature_importances"]
                        top_features = dict(list(imp.items())[:15])
                        fig = px.bar(
                            x=list(top_features.values()),
                            y=list(top_features.keys()),
                            orientation='h',
                            title="Top Feature Importances",
                            template="plotly_dark",
                            color=list(top_features.values()),
                            color_continuous_scale="Viridis"
                        )
                        fig.update_layout(yaxis=dict(autorange="reversed"), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.info("💡 Make sure the target column and features are compatible.")

    # ═══════ TAB 4: AutoML ═══════
    with tab4:
        st.markdown("#### AutoML — Automatic Model Selection")
        st.caption("Tries multiple models and picks the best one for your data.")

        working_df = st.session_state.get("df", df).copy()
        target_col_auto = st.selectbox("Select target column", working_df.columns.tolist(), key="automl_target")

        if st.button("Run AutoML", type="primary"):
            with st.spinner("Running AutoML — trying multiple models..."):
                try:
                    result = auto_ml(working_df, target_col_auto)
                    st.success(f"AutoML complete! Task type: **{result['task_type']}**")

                    # Rankings table
                    st.markdown("#### Model Rankings")
                    for i, r in enumerate(result["rankings"]):
                        medal = ["1.", "2.", "3."][i] if i < 3 else f"#{i+1}"
                        st.markdown(f"{medal} **{r['model_name']}** — Score: `{r['mean_score']:.4f}` (±{r['std_score']:.4f})")

                    # Best model details
                    best = result["best_model"]
                    render_divider()
                    st.markdown(f"#### Best Model: {best['model_name']}")
                    if best["task_type"] == "classification":
                        c1, c2 = st.columns(2)
                        c1.metric("Accuracy", f"{best['accuracy']:.4f}")
                        c2.metric("F1 Score", f"{best['f1_score']:.4f}")
                    else:
                        c1, c2 = st.columns(2)
                        c1.metric("R² Score", f"{best['r2_score']:.4f}")
                        c2.metric("RMSE", f"{best['rmse']:.4f}")

                    if "feature_importances" in best:
                        imp = best["feature_importances"]
                        top_features = dict(list(imp.items())[:10])
                        fig = px.bar(
                            x=list(top_features.values()),
                            y=list(top_features.keys()),
                            orientation='h',
                            title="Top Features (Best Model)",
                            template="plotly_dark",
                            color=list(top_features.values()),
                            color_continuous_scale="Viridis"
                        )
                        fig.update_layout(yaxis=dict(autorange="reversed"), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                        st.plotly_chart(fig, use_container_width=True)

                except Exception as e:
                    st.error(f"❌ AutoML Error: {e}")
                    st.info("💡 Ensure your dataset has numeric features and a valid target column.")
