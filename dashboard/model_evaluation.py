
import pandas as pd
import plotly.express as px
import streamlit as st

from models.baseline_models import evaluate_baseline_models


METRICS = ["Accuracy", "Precision", "Recall", "F1 Score"]

CYAN = "#67E8F9"
NAVY = "#102A43"
TEXT = "#E2E8F0"


def style_chart(fig, height=420):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, size=13),
        title_font_color=CYAN,
        title_font_size=20,
        margin=dict(l=30, r=30, t=65, b=35),
        legend_title_font_color=CYAN,
    )

    fig.update_xaxes(
        title_font_color=CYAN,
        tickfont_color=TEXT,
        gridcolor="#29445D"
    )

    fig.update_yaxes(
        title_font_color=CYAN,
        tickfont_color=TEXT,
        gridcolor="#29445D",
        range=[0, 1],
        tickformat=".0%"
    )

    return fig


def show_model_evaluation():

    st.markdown(
        "<h2 style='color:#67E8F9;'>Machine Learning Model Evaluation</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='color:#A5D8FF;'>Random Forest, Gradient Boosting, "
        "and SVM are evaluated using historical EM-DAT disaster records. "
        "The newest 20% of records by year are held out for testing.</p>",
        unsafe_allow_html=True
    )

    results = evaluate_baseline_models()
    df = pd.DataFrame(results)

    if df.empty:
        st.warning("No model evaluation results are available.")
        return

    required_columns = ["Model"] + METRICS
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        st.error(
            "Model results are missing these columns: "
            + ", ".join(missing_columns)
        )
        return

    for column in METRICS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # ------------------------------------------
    # PERFORMANCE METRICS TABLE
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>Model Performance Metrics</h3>",
        unsafe_allow_html=True
    )

    display_df = df.copy()

    for column in METRICS:
        display_df[column] = display_df[column].map(
            lambda value: (
                f"{value:.2%}" if pd.notna(value) else "N/A"
            )
        )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # ------------------------------------------
    # CHART 1: COMBINED PERFORMANCE COMPARISON
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>1. Combined Performance Comparison</h3>",
        unsafe_allow_html=True
    )

    chart_data = df.melt(
        id_vars="Model",
        value_vars=METRICS,
        var_name="Metric",
        value_name="Score"
    )

    fig = px.bar(
        chart_data,
        x="Model",
        y="Score",
        color="Metric",
        barmode="group",
        text_auto=".1%",
        title="Accuracy, Precision, Recall and F1 Score",
        color_discrete_sequence=[
            "#38BDF8",
            "#A78BFA",
            "#34D399",
            "#FBBF24"
        ]
    )

    style_chart(fig, 500)
    fig.update_traces(textposition="outside")

    st.plotly_chart(fig, use_container_width=True)

    # ------------------------------------------
    # CHART 2: ACCURACY
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>2. Accuracy Comparison</h3>",
        unsafe_allow_html=True
    )

    accuracy_data = df.sort_values(
        "Accuracy",
        ascending=True
    )

    fig_accuracy = px.bar(
        accuracy_data,
        x="Accuracy",
        y="Model",
        orientation="h",
        text="Accuracy",
        title="Which Model Predicts Most Correctly?",
        color="Accuracy",
        color_continuous_scale=[
            "#164E63",
            "#0891B2",
            "#67E8F9"
        ]
    )

    fig_accuracy.update_traces(
        texttemplate="%{x:.1%}",
        textposition="outside"
    )

    style_chart(fig_accuracy, 350)
    fig_accuracy.update_xaxes(range=[0, 1], tickformat=".0%")

    st.plotly_chart(fig_accuracy, use_container_width=True)

    # ------------------------------------------
    # CHART 3: PRECISION VS RECALL
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>3. Precision vs Recall</h3>",
        unsafe_allow_html=True
    )

    fig_pr = px.scatter(
        df,
        x="Recall",
        y="Precision",
        color="Model",
        size="F1 Score",
        text="Model",
        title="High-Impact Disaster Detection",
        hover_data=["Accuracy", "F1 Score"],
        color_discrete_sequence=[
            "#67E8F9",
            "#A78BFA",
            "#34D399",
            "#FBBF24"
        ]
    )

    fig_pr.update_traces(
        textposition="top center",
        marker=dict(
            opacity=0.9,
            line=dict(width=1, color="#E2E8F0")
        )
    )

    style_chart(fig_pr, 450)
    fig_pr.update_xaxes(range=[0, 1], tickformat=".0%")
    fig_pr.update_yaxes(range=[0, 1], tickformat=".0%")

    st.plotly_chart(fig_pr, use_container_width=True)

    # ------------------------------------------
    # CHART 4: F1 SCORE RANKING
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>4. F1 Score Ranking</h3>",
        unsafe_allow_html=True
    )

    f1_data = df.sort_values(
        "F1 Score",
        ascending=True
    )

    fig_f1 = px.bar(
        f1_data,
        x="F1 Score",
        y="Model",
        orientation="h",
        text="F1 Score",
        title="Model Ranking by F1 Score",
        color="F1 Score",
        color_continuous_scale=[
            "#164E63",
            "#0891B2",
            "#67E8F9"
        ]
    )

    fig_f1.update_traces(
        texttemplate="%{x:.1%}",
        textposition="outside"
    )

    style_chart(fig_f1, 350)
    fig_f1.update_xaxes(range=[0, 1], tickformat=".0%")

    st.plotly_chart(fig_f1, use_container_width=True)

    # ------------------------------------------
    # CHART 5: RADAR CHART
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>5. Overall Model Profile</h3>",
        unsafe_allow_html=True
    )

    radar_data = df.melt(
        id_vars="Model",
        value_vars=METRICS,
        var_name="Metric",
        value_name="Score"
    )

    fig_radar = px.line_polar(
        radar_data,
        r="Score",
        theta="Metric",
        color="Model",
        line_close=True,
        title="Radar Chart: Compare All Evaluation Metrics",
        color_discrete_sequence=[
            "#67E8F9",
            "#A78BFA",
            "#34D399",
            "#FBBF24"
        ]
    )

    fig_radar.update_traces(
        fill="toself",
        opacity=0.65
    )

    fig_radar.update_layout(
        template="plotly_dark",
        height=500,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT),
        title_font_color=CYAN,
        polar=dict(
            bgcolor=NAVY,
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                tickformat=".0%",
                gridcolor="#29445D",
                color=TEXT
            ),
            angularaxis=dict(
                gridcolor="#29445D",
                color=CYAN
            )
        )
    )

    st.plotly_chart(fig_radar, use_container_width=True)

    # ------------------------------------------
    # CHART 6: PERFORMANCE HEATMAP
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>6. Performance Heatmap</h3>",
        unsafe_allow_html=True
    )

    heatmap_data = df.set_index("Model")[METRICS]

    fig_heatmap = px.imshow(
        heatmap_data,
        text_auto=".1%",
        aspect="auto",
        color_continuous_scale=[
            "#102A43",
            "#0E7490",
            "#67E8F9"
        ],
        zmin=0,
        zmax=1,
        title="Model Performance Across All Metrics",
        labels={
            "x": "Evaluation Metric",
            "y": "Machine Learning Model",
            "color": "Score"
        }
    )

    fig_heatmap.update_layout(
        template="plotly_dark",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT),
        title_font_color=CYAN
    )

    st.plotly_chart(
        fig_heatmap,
        use_container_width=True
    )

    # ------------------------------------------
    # METRIC EXPLANATION
    # ------------------------------------------

    st.markdown(
        """
        <div style="
            background-color:#102A43;
            border:1px solid #67E8F9;
            border-radius:10px;
            padding:15px;
            margin-top:20px;
            color:#E2E8F0;
        ">
            <h4 style="color:#67E8F9; margin-top:0;">
                Understanding the Evaluation Metrics
            </h4>
            <p><b style="color:#67E8F9;">Accuracy:</b>
            Percentage of all predictions that were correct.</p>
            <p><b style="color:#67E8F9;">Precision:</b>
            Of the events predicted as high-impact, how many were actually high-impact.</p>
            <p><b style="color:#67E8F9;">Recall:</b>
            Of the actual high-impact events, how many the model detected.</p>
            <p><b style="color:#67E8F9;">F1 Score:</b>
            Harmonic mean of Precision and Recall.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
