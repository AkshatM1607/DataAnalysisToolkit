"""
Page 2 — Data Explorer: Interactive EDA and visualization.

Rebuilt from original main.py with better UI and more chart types.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

from ui.components import render_section_header, render_divider
from utils.helpers import download_link


def render(df):
    """Render the data explorer page."""
    render_section_header("explorer", "Data Explorer")

    tab1, tab2, tab3 = st.tabs(["📊 Statistics", "📈 Visualizations", "🔬 Column Deep Dive"])

    # ═══════ TAB 1: Statistics ═══════
    with tab1:
        st.markdown("#### Dataset Shape")
        c1, c2 = st.columns(2)
        c1.metric("Rows", f"{df.shape[0]:,}")
        c2.metric("Columns", f"{df.shape[1]:,}")

        st.markdown("#### Statistical Summary")
        st.dataframe(df.describe(include="all").round(3), use_container_width=True)

        st.markdown("#### Data Types")
        dtype_df = df.dtypes.reset_index()
        dtype_df.columns = ["Column", "Type"]
        dtype_df["Type"] = dtype_df["Type"].astype(str)  # Convert dtype objects to strings
        dtype_df["Non-Null"] = df.notnull().sum().values
        dtype_df["Null"] = df.isnull().sum().values
        dtype_df["Unique"] = [df[c].nunique() for c in df.columns]
        st.dataframe(dtype_df)

    # ═══════ TAB 2: Visualizations ═══════
    with tab2:
        all_columns = df.columns.tolist()
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

        chart_type = st.selectbox("📊 Chart Type", [
            "Histogram", "Box Plot", "Scatter Plot", "Line Chart",
            "Bar Chart", "Violin Plot", "Pie Chart", "Density Contour",
        ])

        if chart_type in ["Scatter Plot", "Line Chart", "Density Contour"]:
            c1, c2 = st.columns(2)
            x_col = c1.selectbox("X-axis", numeric_cols if numeric_cols else all_columns)
            y_col = c2.selectbox("Y-axis", numeric_cols if numeric_cols else all_columns, index=min(1, len(all_columns) - 1))
            color_col = st.selectbox("Color by (optional)", ["None"] + cat_cols)
            color = color_col if color_col != "None" else None

            if st.button("🎨 Generate Chart", key="viz_btn"):
                if chart_type == "Scatter Plot":
                    fig = px.scatter(df, x=x_col, y=y_col, color=color, title=f"{y_col} vs {x_col}", template="plotly_dark")
                elif chart_type == "Line Chart":
                    fig = px.line(df, x=x_col, y=y_col, color=color, title=f"{y_col} over {x_col}", template="plotly_dark")
                elif chart_type == "Density Contour":
                    fig = px.density_contour(df, x=x_col, y=y_col, title=f"Density: {y_col} vs {x_col}", template="plotly_dark")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

        elif chart_type in ["Histogram", "Box Plot", "Violin Plot"]:
            col = st.selectbox("Select Column", numeric_cols if numeric_cols else all_columns)
            group_col = st.selectbox("Group by (optional)", ["None"] + cat_cols)
            group = group_col if group_col != "None" else None

            if st.button("🎨 Generate Chart", key="viz_btn2"):
                if chart_type == "Histogram":
                    fig = px.histogram(df, x=col, color=group, title=f"Distribution of {col}", template="plotly_dark", marginal="box")
                elif chart_type == "Box Plot":
                    fig = px.box(df, y=col, x=group, title=f"Box Plot of {col}", template="plotly_dark")
                elif chart_type == "Violin Plot":
                    fig = px.violin(df, y=col, x=group, title=f"Violin Plot of {col}", template="plotly_dark", box=True)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Bar Chart":
            col = st.selectbox("Select Column", cat_cols if cat_cols else all_columns)
            if st.button("🎨 Generate Chart", key="viz_btn3"):
                counts = df[col].value_counts().reset_index()
                counts.columns = [col, "Count"]
                fig = px.bar(counts.head(20), x=col, y="Count", title=f"Top Values: {col}", template="plotly_dark", color="Count", color_continuous_scale="Viridis")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Pie Chart":
            col = st.selectbox("Select Column", cat_cols if cat_cols else all_columns)
            if st.button("🎨 Generate Chart", key="viz_btn4"):
                fig = px.pie(df, names=col, title=f"Distribution of {col}", template="plotly_dark", hole=0.4)
                fig.update_traces(textinfo="percent+label")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

    # ═══════ TAB 3: Column Deep Dive ═══════
    with tab3:
        selected_col = st.selectbox("Select a column to analyze", df.columns.tolist())
        if selected_col:
            col_data = df[selected_col]
            c1, c2, c3 = st.columns(3)
            c1.metric("Unique Values", f"{col_data.nunique():,}")
            c2.metric("Missing", f"{col_data.isnull().sum():,}")
            c3.metric("Type", str(col_data.dtype))

            if np.issubdtype(col_data.dtype, np.number):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Mean", f"{col_data.mean():.3f}")
                c2.metric("Median", f"{col_data.median():.3f}")
                c3.metric("Std Dev", f"{col_data.std():.3f}")
                c4.metric("Skewness", f"{col_data.skew():.3f}")

                fig = px.histogram(df, x=selected_col, marginal="box", title=f"Distribution of {selected_col}", template="plotly_dark")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.markdown("**Top 10 Values:**")
                top_vals = col_data.value_counts().head(10).reset_index()
                top_vals.columns = [selected_col, "Count"]
                fig = px.bar(top_vals, x=selected_col, y="Count", template="plotly_dark", color="Count", color_continuous_scale="Viridis")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

    render_divider()
    download_link(df, "explored_dataset.csv")
