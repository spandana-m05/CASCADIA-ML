
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx

from dashboard.model_evaluation import show_model_evaluation
from preprocessing.emdat_loader import load_emdat_data

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CASCADIA-ML | Infrastructure Resilience",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM DASHBOARD DESIGN
# --------------------------------------------------

st.markdown("""
<style>

/* EM-DAT event information boxes */
div[data-testid="stAlert"] {
    background-color: #102A43 !important;
    border: 1px solid #67E8F9 !important;
}

div[data-testid="stAlert"] p {
    color: #67E8F9 !important;
    font-weight: bold !important;
}


.stApp {
    background:
        radial-gradient(circle at top left, #172554 0%, #0B1120 35%, #070B14 100%);
    color: #E2E8F0;
}

[data-testid="stSidebar"] {
    background: #0F172A;
    border-right: 1px solid #263449;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #FFFFFF; !important;
}

p, label {
    color: #CBD5E1;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #172554, #111827);
    border: 1px solid #334155;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.25);
}

[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
}

[data-testid="stMetricValue"] {
    color: #38BDF8 !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    border-bottom: 1px solid #334155;
}

.stTabs [data-baseweb="tab"] {
    background: #111827;
    border-radius: 10px 10px 0 0;
    padding: 12px 20px;
    color: #CBD5E1;
}

.stTabs [aria-selected="true"] {
    background: #1E3A8A !important;
    color: white !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 12px;
}

div.stButton > button {
    background: linear-gradient(90deg, #2563EB, #06B6D4);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: bold;
}

div.stButton > button:hover {
    border: 1px solid #7DD3FC;
    color: white;
}
/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #FFFFFF !important;
}

/* Graph and chart titles */
.stPlotlyChart text {
    fill: #FFFFFF !important;
}

/* Streamlit subheaders and section titles */
.stSubheader,
.stMarkdown h2,
.stMarkdown h3 {
    color: #FFFFFF !important;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #67E8F9 !important;
}

/* Graph titles */
.stPlotlyChart .gtitle {
    fill: #67E8F9 !important;
}

/* Dashboard tab names */
.stTabs [data-baseweb="tab"] {
    color: #A5D8FF !important;
}

.stTabs [aria-selected="true"] {
    color: #67E8F9 !important;
    border-bottom-color: #67E8F9 !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
# CASCADIA-ML

### Historical Disaster Analysis & Infrastructure Resilience

Explore historical disaster events, reported impacts,
and disaster patterns using EM-DAT records.
""")

st.caption(
    "Research prototype | Historical disaster data: EM-DAT | "
    "Infrastructure dependency network: simulated"
)

st.divider()


# --------------------------------------------------
# LOAD REAL EM-DAT DATA
# --------------------------------------------------

emdat_df = load_emdat_data()

emdat_df["Start Year"] = pd.to_numeric(
    emdat_df["Start Year"],
    errors="coerce"
)

# --------------------------------------------------
# SIDEBAR CONTROLS
# --------------------------------------------------

st.sidebar.title("EM-DAT Historical Event")

st.sidebar.markdown(
    "Select a recorded historical disaster and view its reported impacts."
)

# --------------------------------------------------
# SELECT A REAL HISTORICAL DISASTER
# --------------------------------------------------

st.sidebar.markdown("### Historical Disaster")

disaster_types = sorted(
    emdat_df["Disaster Type"]
    .dropna()
    .unique()
    .tolist()
)

selected_disaster_type = st.sidebar.selectbox(
    "Disaster Type",
    disaster_types,
    index=disaster_types.index("Flood")
    if "Flood" in disaster_types else 0
)

disaster_options = emdat_df[
    emdat_df["Disaster Type"] == selected_disaster_type
].copy()

disaster_options = disaster_options.dropna(
    subset=["Start Year"]
)

disaster_options["Event Label"] = (
    disaster_options["Start Year"].astype(int).astype(str)
    + " | "
    + disaster_options["Country"].fillna("Unknown")
    + " | "
    + disaster_options["Disaster Subtype"].fillna("Unknown")
)

selected_event_label = st.sidebar.selectbox(
    "Select Historical Event",
    disaster_options["Event Label"].tolist()
)

selected_event = disaster_options[
    disaster_options["Event Label"] == selected_event_label
].iloc[0]

# --------------------------------------------------
# DISPLAY SELECTED HISTORICAL DISASTER
# --------------------------------------------------


# --------------------------------------------------
# EM-DAT HISTORICAL SUMMARY METRICS
# ------------------------------------------

emdat_summary = load_emdat_data()

emdat_summary["Start Year"] = pd.to_numeric(
    emdat_summary["Start Year"],
    errors="coerce"
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Historical Disaster Events",
        f"{len(emdat_summary):,}"
    )

with col2:
    year_count = emdat_summary["Start Year"].nunique()

    st.metric(
        "Years Covered",
        f"{year_count:,}"
    )

with col3:
    disaster_type_count = emdat_summary["Disaster Type"].nunique()

    st.metric(
        "Disaster Types",
        f"{disaster_type_count:,}"
    )

with col4:
    country_count = emdat_summary["Country"].nunique()

    st.metric(
        "Countries Affected",
        f"{country_count:,}"
    )


st.divider()


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "Overview",
    "Historical Disaster Analysis",
    "Historical Risk Analysis",
    "Historical Impact Comparison",
    "EM-DAT Event Network",
    "Model Evaluation",
    "EM-DAT Historical Data",
    "Mitigation & Solution"
])


# --------------------------------------------------
# TAB 1: OVERVIEW
# --------------------------------------------------

with tab1:

    st.subheader("EM-DAT Disaster Overview")
        # ------------------------------------------
    # SELECTED REAL EM-DAT DISASTER
    # ------------------------------------------

    st.markdown("### Selected Historical Disaster")

    event_country = selected_event.get("Country", "Unknown")
    event_year = int(selected_event["Start Year"])
    event_type = selected_event.get("Disaster Type", "Unknown")
    event_subtype = selected_event.get("Disaster Subtype", "Unknown")

    st.markdown(
    f"<div style='color:#67E8F9;  margin-bottom: 20px; font-weight:bold; "
    f"background-color:#102A43; padding:10px; border-radius:8px;'>"
    f"Historical event: {event_type} ({event_subtype}) "
    f"in {event_country}, {event_year}"
    f"</div>",
    unsafe_allow_html=True
)

    deaths = pd.to_numeric(
        selected_event.get("Total Deaths"),
        errors="coerce"
    )

    affected = pd.to_numeric(
        selected_event.get("Total Affected"),
        errors="coerce"
    )

    damage = pd.to_numeric(
        selected_event.get("Total Damage ('000 US$)"),
        errors="coerce"
    )

    event_col1, event_col2, event_col3 = st.columns(3)

    with event_col1:
        st.metric(
            "Reported Deaths",
            f"{deaths:,.0f}" if pd.notna(deaths) else "Not reported"
        )

    with event_col2:
        st.metric(
            "Reported Affected",
            f"{affected:,.0f}" if pd.notna(affected) else "Not reported"
        )

    with event_col3:
        st.metric(
            "Reported Damage",
            f"${damage / 1000:,.2f} M"
            if pd.notna(damage)
            else "Not reported"
        )

    st.caption(
        "Historical impact values are reported by EM-DAT. "
        "They describe the disaster event, not predicted "
        "infrastructure component failures."
    )

    st.divider()

    
    # ------------------------------------------
    # EM-DAT HISTORICAL DISASTER ANALYSIS
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>EM-DAT Historical Disaster Analysis</h3>",
        unsafe_allow_html=True
    )

    # Use historical records for the selected disaster type
    historical_df = emdat_df[
        emdat_df["Disaster Type"] == selected_disaster_type
    ].copy()

    historical_df["Start Year"] = pd.to_numeric(
        historical_df["Start Year"],
        errors="coerce"
    )

    historical_df = historical_df.dropna(subset=["Start Year"])
    historical_df["Start Year"] = historical_df["Start Year"].astype(int)

    # Chart 1: Disaster events by year
    col1, col2 = st.columns(2)

    with col1:

        yearly_counts = (
            historical_df.groupby("Start Year")
            .size()
            .reset_index(name="Number of Disasters")
        )

        fig = px.line(
            yearly_counts,
            x="Start Year",
            y="Number of Disasters",
            markers=True,
            title=f"{selected_disaster_type} Events by Year",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title_font_color="#67E8F9",
            font=dict(color="#E2E8F0"),
            height=400
        )

        fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#102A43",
    plot_bgcolor="#102A43",
    font=dict(
        color="#E2E8F0",
        family="Arial"
    ),
    title_font=dict(
        color="#67E8F9",
        size=20
    ),
    xaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    ),
    yaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    )
)
        fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#102A43",
    plot_bgcolor="#102A43",
    font=dict(
        color="#E2E8F0",
        family="Arial"
    ),
    title_font=dict(
        color="#67E8F9",
        size=20
    ),
    xaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    ),
    yaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    )
)
   
        st.plotly_chart(fig, use_container_width=True)

    # Chart 2: Countries with most recorded events
    with col2:

        country_counts = (
            historical_df["Country"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        country_counts.columns = ["Country", "Number of Disasters"]

        fig = px.bar(
            country_counts,
            x="Number of Disasters",
            y="Country",
            orientation="h",
            title=f"Top 10 Countries: {selected_disaster_type}",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title_font_color="#67E8F9",
            font=dict(color="#E2E8F0"),
            height=400,
            yaxis=dict(autorange="reversed")
        )
        fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#102A43",
    plot_bgcolor="#102A43",
    font=dict(
        color="#E2E8F0",
        family="Arial"
    ),
    title_font=dict(
        color="#67E8F9",
        size=20
    ),
    xaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    ),
    yaxis=dict(
        color="#E2E8F0",
        gridcolor="#29445D",
        zerolinecolor="#29445D"
    )
)

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Historical event records table
    st.markdown(
        "<h3 style='color:#67E8F9;'>Historical EM-DAT Records</h3>",
        unsafe_allow_html=True
    )

    display_columns = [
        "Start Year",
        "Country",
        "Disaster Type",
        "Disaster Subtype",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    available_columns = [
        column for column in display_columns
        if column in historical_df.columns
    ]

    recent_events = historical_df.sort_values(
        "Start Year",
        ascending=False
    )

    st.dataframe(
        recent_events[available_columns].head(25),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Source: EM-DAT historical disaster records. "
        "Charts show recorded disaster events, not simulated "
        "infrastructure components. Blank impact values mean "
        "the impact was not reported in the dataset."
    )




# --------------------------------------------------
# TAB 2: EM-DAT HISTORICAL DISASTER ANALYSIS
# --------------------------------------------------

with tab2:

    st.subheader("EM-DAT Historical Disaster Analysis")

    st.markdown(
        """
        <p style="color:#67E8F9; font-size:17px; font-weight:bold;">
            Real-World Disaster Data
        </p>
        """,
        unsafe_allow_html=True
    )

    # ----------------------------------------------
    # SELECTED HISTORICAL DISASTER
    # ----------------------------------------------

    event_country = selected_event.get("Country", "Unknown")
    event_year = selected_event.get("Start Year", "Unknown")
    event_type = selected_event.get("Disaster Type", "Unknown")
    event_subtype = selected_event.get("Disaster Subtype", "Unknown")

    st.markdown(
        f"""
        <div style="
            background-color:#102A43;
            color:#67E8F9;
            border:2px solid #67E8F9;
            border-radius:10px;
            padding:14px 18px;
            margin-bottom:20px;
        ">
            <h4 style="color:#67E8F9; margin:0;">
                Selected Historical Disaster
            </h4>
            <p style="color:#67E8F9; margin:8px 0 0 0;">
                {event_type} ({event_subtype}) in
                {event_country}, {event_year}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ----------------------------------------------
    # REPORTED IMPACT FROM EM-DAT
    # ----------------------------------------------

    deaths = pd.to_numeric(
        selected_event.get("Total Deaths"),
        errors="coerce"
    )

    affected = pd.to_numeric(
        selected_event.get("Total Affected"),
        errors="coerce"
    )

    damage = pd.to_numeric(
        selected_event.get("Total Damage ('000 US$)"),
        errors="coerce"
    )

    impact_col1, impact_col2, impact_col3 = st.columns(3)

    with impact_col1:
        st.markdown(
            "<p style='color:#67E8F9; font-weight:bold;'>"
            "Reported Deaths</p>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<h3 style='color:#67E8F9;'>{deaths:,.0f}</h3>"
            if pd.notna(deaths)
            else "<h3 style='color:#67E8F9;'>Not reported</h3>",
            unsafe_allow_html=True
        )

    with impact_col2:
        st.markdown(
            "<p style='color:#67E8F9; font-weight:bold;'>"
            "Total Affected</p>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<h3 style='color:#67E8F9;'>{affected:,.0f}</h3>"
            if pd.notna(affected)
            else "<h3 style='color:#67E8F9;'>Not reported</h3>",
            unsafe_allow_html=True
        )

    with impact_col3:
        st.markdown(
            "<p style='color:#67E8F9; font-weight:bold;'>"
            "Damage (000 US$)</p>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<h3 style='color:#67E8F9;'>{damage:,.0f}</h3>"
            if pd.notna(damage)
            else "<h3 style='color:#67E8F9;'>Not reported</h3>",
            unsafe_allow_html=True
        )

    st.caption(
        "Impact values are reported by EM-DAT. "
        "Missing values are shown as Not reported, not zero."
    )

    st.divider()

    # ----------------------------------------------
    # FILTER EM-DAT RECORDS BY DISASTER TYPE
    # ----------------------------------------------

    historical_df = emdat_df.copy()

    historical_df["Start Year"] = pd.to_numeric(
        historical_df["Start Year"],
        errors="coerce"
    )

    historical_df = historical_df.dropna(
        subset=["Start Year"]
    )

    historical_df["Start Year"] = (
        historical_df["Start Year"].astype(int)
    )

    selected_type_df = historical_df[
        historical_df["Disaster Type"] == event_type
    ].copy()

    st.markdown(
        f"""
        <h4 style="color:#67E8F9;">
            Historical {event_type} Records in EM-DAT
        </h4>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <p style="color:#67E8F9;">
            Total historical records for this disaster type:
            <b>{len(selected_type_df):,}</b>
        </p>
        """,
        unsafe_allow_html=True
    )

    # ----------------------------------------------
    # DISASTER EVENTS OVER TIME
    # ----------------------------------------------

    if not selected_type_df.empty:

        yearly_events = (
            selected_type_df
            .groupby("Start Year")
            .size()
            .reset_index(name="Number of Disasters")
        )

        fig_yearly = px.line(
            yearly_events,
            x="Start Year",
            y="Number of Disasters",
            markers=True,
            title=f"Historical {event_type} Events Over Time"
        )

        fig_yearly.update_layout(
            template="plotly_dark",
            title_font_color="#67E8F9",
            font_color="#E2E8F0",
            xaxis_title="Year",
            yaxis_title="Number of Events"
        )

        fig_yearly.update_traces(
            line=dict(color="#67E8F9", width=3),
            marker=dict(color="#67E8F9", size=7)
        )

        st.plotly_chart(
            fig_yearly,
            use_container_width=True
        )

        # ------------------------------------------
        # TOP COUNTRIES
        # ------------------------------------------

        country_events = (
            selected_type_df["Country"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        country_events.columns = [
            "Country",
            "Number of Disasters"
        ]

        fig_country = px.bar(
            country_events,
            x="Number of Disasters",
            y="Country",
            orientation="h",
            title=f"Top 10 Countries Affected by {event_type}"
        )

        fig_country.update_layout(
            template="plotly_dark",
            title_font_color="#67E8F9",
            font_color="#E2E8F0",
            yaxis=dict(autorange="reversed"),
            xaxis_title="Number of Events",
            yaxis_title="Country"
        )

        fig_country.update_traces(
            marker_color="#67E8F9"
        )

        st.plotly_chart(
            fig_country,
            use_container_width=True
        )

    else:

        st.warning(
            "No historical EM-DAT records found "
            "for the selected disaster type."
        )

    st.divider()

    # ----------------------------------------------
    # EM-DAT HISTORICAL RECORDS TABLE
    # ----------------------------------------------

    st.markdown(
        """
        <h4 style="color:#67E8F9;">
            Historical Disaster Records
        </h4>
        """,
        unsafe_allow_html=True
    )

    display_columns = [
        "Start Year",
        "Country",
        "Disaster Type",
        "Disaster Subtype",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    available_columns = [
        column
        for column in display_columns
        if column in selected_type_df.columns
    ]

    records_to_display = (
        selected_type_df[available_columns]
        .sort_values(
            by="Start Year",
            ascending=False
        )
        .head(100)
    )

    st.dataframe(
        records_to_display,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Showing up to 100 historical EM-DAT records "
        "for the selected disaster type."
    )




# --------------------------------------------------
# TAB 3: EM-DAT HISTORICAL RISK ANALYSIS
# --------------------------------------------------

with tab3:

    st.markdown(
        "<h2 style='color:#67E8F9;'>"
        "EM-DAT Historical Disaster Risk Analysis"
        "</h2>",
        unsafe_allow_html=True
    )

    st.caption(
        "Historical disaster records and reported impacts "
        "from the EM-DAT dataset."
    )

    # ------------------------------------------
    # PREPARE EM-DAT DATA
    # ------------------------------------------

    risk_df = emdat_df.copy()

    risk_df["Start Year"] = pd.to_numeric(
        risk_df["Start Year"],
        errors="coerce"
    )

    impact_columns = [
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    for column in impact_columns:
        if column in risk_df.columns:
            risk_df[column] = pd.to_numeric(
                risk_df[column],
                errors="coerce"
            )

    # ------------------------------------------
    # SELECT DISASTER TYPE
    # ------------------------------------------

    disaster_types = sorted(
        risk_df["Disaster Type"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_type = st.selectbox(
        "Select Disaster Type",
        disaster_types,
        index=(
            disaster_types.index(
                str(selected_event["Disaster Type"])
            )
            if str(selected_event["Disaster Type"])
            in disaster_types
            else 0
        )
    )

    filtered_df = risk_df[
        risk_df["Disaster Type"].astype(str) == selected_type
    ].copy()

    # ------------------------------------------
    # EM-DAT SUMMARY METRICS
    # ------------------------------------------

    total_events = len(filtered_df)

    reported_deaths = filtered_df[
        "Total Deaths"
    ].sum(min_count=1)

    reported_affected = filtered_df[
        "Total Affected"
    ].sum(min_count=1)

    reported_damage = filtered_df[
        "Total Damage ('000 US$)"
    ].sum(min_count=1)

    metric1, metric2, metric3, metric4 = st.columns(4)

    with metric1:
        st.metric(
            "Historical Events",
            f"{total_events:,}"
        )

    with metric2:
        st.metric(
            "Reported Deaths",
            "Not reported"
            if pd.isna(reported_deaths)
            else f"{reported_deaths:,.0f}"
        )

    with metric3:
        st.metric(
            "Reported Affected",
            "Not reported"
            if pd.isna(reported_affected)
            else f"{reported_affected:,.0f}"
        )

    with metric4:
        st.metric(
            "Reported Damage",
            "Not reported"
            if pd.isna(reported_damage)
            else f"${reported_damage:,.0f}K"
        )

    st.caption(
        "Impact totals include reported values only. "
        "Missing EM-DAT values are not treated as zero."
    )

    st.divider()

    # ------------------------------------------
    # HISTORICAL EVENTS BY YEAR
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Historical Disaster Frequency"
        "</h3>",
        unsafe_allow_html=True
    )

    yearly_events = (
        filtered_df.dropna(subset=["Start Year"])
        .groupby("Start Year")
        .size()
        .reset_index(name="Number of Events")
        .sort_values("Start Year")
    )

    if not yearly_events.empty:

        fig_year = px.line(
            yearly_events,
            x="Start Year",
            y="Number of Events",
            markers=True,
            title=f"Number of {selected_type} Events by Year"
        )

        fig_year.update_traces(
            line=dict(color="#67E8F9", width=3),
            marker=dict(color="#67E8F9", size=7)
        )

        fig_year.update_layout(
            template="plotly_dark",
            paper_bgcolor="#102A43",
            plot_bgcolor="#102A43",
            font=dict(color="#E2E8F0"),
            title_font=dict(color="#67E8F9"),
            xaxis=dict(
                title="Year",
                gridcolor="#29445D"
            ),
            yaxis=dict(
                title="Number of Events",
                gridcolor="#29445D"
            )
        )

        st.plotly_chart(
            fig_year,
            use_container_width=True
        )

    else:
        st.warning("No year information is available for this disaster type.")

    st.divider()

    # ------------------------------------------
    # TOP COUNTRIES
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Countries with Most Historical Events"
        "</h3>",
        unsafe_allow_html=True
    )

    country_events = (
        filtered_df.dropna(subset=["Country"])
        .groupby("Country")
        .size()
        .reset_index(name="Number of Events")
        .sort_values("Number of Events", ascending=False)
        .head(10)
    )

    if not country_events.empty:

        fig_country = px.bar(
            country_events,
            x="Number of Events",
            y="Country",
            orientation="h",
            title=f"Top 10 Countries for {selected_type}",
            color_discrete_sequence=["#67E8F9"]
        )

        fig_country.update_layout(
            template="plotly_dark",
            paper_bgcolor="#102A43",
            plot_bgcolor="#102A43",
            font=dict(color="#E2E8F0"),
            title_font=dict(color="#67E8F9"),
            xaxis=dict(gridcolor="#29445D"),
            yaxis=dict(gridcolor="#29445D")
        )

        fig_country.update_yaxes(
            categoryorder="total ascending"
        )

        st.plotly_chart(
            fig_country,
            use_container_width=True
        )

    else:
        st.warning("No country information is available.")

    st.divider()

    # ------------------------------------------
    # HISTORICAL IMPACT COMPARISON
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Historical Disaster Impact Comparison"
        "</h3>",
        unsafe_allow_html=True
    )

    impact_choice = st.selectbox(
        "Select impact measure",
        [
            "Total Deaths",
            "Total Affected",
            "Total Damage ('000 US$)"
        ],
        key="emdat_risk_impact_choice"
    )

    impact_df = filtered_df.dropna(
        subset=[impact_choice]
    ).copy()

    if not impact_df.empty:

        impact_df["Event Label"] = (
            impact_df["Start Year"].fillna(
                "Unknown"
            ).astype(str)
            + " | "
            + impact_df["Country"].fillna("Unknown").astype(str)
            + " | "
            + impact_df["Disaster Subtype"].fillna("Unknown").astype(str)
        )

        impact_df = impact_df.nlargest(
            10,
            impact_choice
        )

        fig_impact = px.bar(
            impact_df,
            x=impact_choice,
            y="Event Label",
            orientation="h",
            title=f"Top 10 {selected_type} Events by {impact_choice}",
            color_discrete_sequence=["#67E8F9"]
        )

        fig_impact.update_layout(
            template="plotly_dark",
            paper_bgcolor="#102A43",
            plot_bgcolor="#102A43",
            font=dict(color="#E2E8F0"),
            title_font=dict(color="#67E8F9"),
            xaxis=dict(gridcolor="#29445D"),
            yaxis=dict(gridcolor="#29445D")
        )

        fig_impact.update_yaxes(
            categoryorder="total ascending"
        )

        st.plotly_chart(
            fig_impact,
            use_container_width=True
        )

    else:
        st.warning(
            f"No reported {impact_choice} values are available "
            f"for {selected_type}."
        )

    st.divider()

    # ------------------------------------------
    # EM-DAT HISTORICAL RECORDS
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "EM-DAT Historical Records"
        "</h3>",
        unsafe_allow_html=True
    )

    table_columns = [
        "DisNo.",
        "Start Year",
        "Disaster Type",
        "Disaster Subtype",
        "Country",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    available_columns = [
        column for column in table_columns
        if column in filtered_df.columns
    ]

    report_df = filtered_df[available_columns].copy()

    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download EM-DAT Historical Report",
        data=report_df.to_csv(index=False),
        file_name="emdat_historical_risk_report.csv",
        mime="text/csv"
    )





# --------------------------------------------------
# TAB 4: EM-DAT HISTORICAL IMPACT COMPARISON
# --------------------------------------------------

with tab4:

    st.markdown(
        "<h2 style='color:#67E8F9;'>"
        "EM-DAT Historical Disaster Impact Comparison"
        "</h2>",
        unsafe_allow_html=True
    )

    st.caption(
        "Comparison of historical disaster records and reported "
        "impacts using the EM-DAT dataset."
    )

    # ------------------------------------------
    # PREPARE EM-DAT DATA
    # ------------------------------------------

    impact_df = emdat_df.copy()

    impact_columns = [
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    for column in impact_columns:
        impact_df[column] = pd.to_numeric(
            impact_df[column],
            errors="coerce"
        )

    impact_df = impact_df.dropna(
        subset=["Disaster Type"]
    )

    # ------------------------------------------
    # HISTORICAL SUMMARY METRICS
    # ------------------------------------------

    total_events = len(impact_df)

    total_deaths = impact_df[
        "Total Deaths"
    ].sum(min_count=1)

    total_affected = impact_df[
        "Total Affected"
    ].sum(min_count=1)

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "EM-DAT Historical Events",
            f"{total_events:,}"
        )

    with metric2:
        st.metric(
            "Reported Deaths",
            "Not reported"
            if pd.isna(total_deaths)
            else f"{total_deaths:,.0f}"
        )

    with metric3:
        st.metric(
            "Reported Affected",
            "Not reported"
            if pd.isna(total_affected)
            else f"{total_affected:,.0f}"
        )

    st.caption(
        "These totals summarize reported EM-DAT values. "
        "Missing values are not treated as zero."
    )

    st.divider()

    # ------------------------------------------
    # AGGREGATE BY DISASTER TYPE
    # ------------------------------------------

    disaster_summary = (
        impact_df.groupby("Disaster Type")
        .agg(
            Event_Count=("Disaster Type", "size"),
            Total_Deaths=(
                "Total Deaths",
                lambda values: values.sum(min_count=1)
            ),
            Total_Affected=(
                "Total Affected",
                lambda values: values.sum(min_count=1)
            ),
            Total_Damage=(
                "Total Damage ('000 US$)",
                lambda values: values.sum(min_count=1)
            )
        )
        .reset_index()
    )

    # ------------------------------------------
    # SELECT IMPACT MEASURE
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Compare Disaster Types"
        "</h3>",
        unsafe_allow_html=True
    )

    measure_options = {
        "Number of Historical Events": "Event_Count",
        "Reported Deaths": "Total_Deaths",
        "Reported Affected People": "Total_Affected",
        "Reported Economic Damage (thousand US$)": "Total_Damage"
    }

    selected_measure = st.selectbox(
        "Choose comparison measure",
        list(measure_options.keys()),
        key="emdat_tab4_measure"
    )

    selected_column = measure_options[selected_measure]

    comparison_df = disaster_summary.dropna(
        subset=[selected_column]
    ).copy()

    comparison_df = comparison_df.nlargest(
        10,
        selected_column
    )

    # ------------------------------------------
    # CHART
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Top 10 Disaster Types"
        "</h3>",
        unsafe_allow_html=True
    )

    if comparison_df.empty:

        st.warning(
            "No reported data is available for this measure."
        )

    else:

        fig = px.bar(
            comparison_df,
            x=selected_column,
            y="Disaster Type",
            orientation="h",
            title=selected_measure,
            color_discrete_sequence=["#67E8F9"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#102A43",
            plot_bgcolor="#102A43",
            font=dict(color="#E2E8F0"),
            title_font=dict(
                color="#67E8F9",
                size=20
            ),
            xaxis=dict(
                title=selected_measure,
                gridcolor="#29445D"
            ),
            yaxis=dict(
                title="Disaster Type",
                gridcolor="#29445D"
            )
        )

        fig.update_yaxes(
            categoryorder="total ascending"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ------------------------------------------
    # EM-DAT COMPARISON TABLE
    # ------------------------------------------

    st.markdown(
        "<h3 style='color:#67E8F9;'>"
        "Historical Impact Summary by Disaster Type"
        "</h3>",
        unsafe_allow_html=True
    )

    
    display_df = disaster_summary.sort_values(
        selected_column,
        ascending=False,
        na_position="last"
    ).rename(
        columns={
            "Disaster Type": "Disaster Type",
            "Event_Count": "Historical Events",
            "Total_Deaths": "Reported Deaths",
            "Total_Affected": "Reported Affected",
            "Total_Damage": "Reported Damage ('000 US$)"
        }
    )


    display_df = display_df.sort_values(
    "Historical Events",
    ascending=False,
    na_position="last"
)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download EM-DAT Impact Comparison",
        data=display_df.to_csv(index=False),
        file_name="emdat_disaster_impact_comparison.csv",
        mime="text/csv"
    )

    st.caption(
        "This tab reports historical disaster impacts from EM-DAT. "
        "It does not estimate intervention effectiveness or "
        "infrastructure failures prevented."
    )





# --------------------------------------------------
# TAB 5: EM-DAT HISTORICAL DISASTER NETWORK
# --------------------------------------------------

with tab5:

    st.markdown(
        "<h2 style='color:#67E8F9;'>"
        "EM-DAT Historical Disaster Network"
        "</h2>",
        unsafe_allow_html=True
    )

    st.caption(
        "This graph connects disaster types with countries "
        "using historical EM-DAT records."
    )

    # ------------------------------------------
    # PREPARE EM-DAT DATA
    # ------------------------------------------

    network_df = emdat_df.copy()

    network_df = network_df.dropna(
        subset=["Disaster Type", "Country"]
    )

    network_df["Disaster Type"] = (
        network_df["Disaster Type"].astype(str)
    )

    network_df["Country"] = (
        network_df["Country"].astype(str)
    )

    # ------------------------------------------
    # SELECT DISASTER TYPES
    # ------------------------------------------

    top_types = (
        network_df["Disaster Type"]
        .value_counts()
        .head(10)
        .index.tolist()
    )

    selected_types = st.multiselect(
        "Select disaster types for the graph",
        options=top_types,
        default=top_types[:5],
        key="emdat_network_types"
    )

    graph_df = network_df[
        network_df["Disaster Type"].isin(selected_types)
    ].copy()

    # ------------------------------------------
    # SELECT TOP COUNTRIES
    # ------------------------------------------

    top_countries = (
        graph_df["Country"]
        .value_counts()
        .head(15)
        .index.tolist()
    )

    graph_df = graph_df[
        graph_df["Country"].isin(top_countries)
    ].copy()

    # ------------------------------------------
    # BUILD EM-DAT NETWORK GRAPH
    # ------------------------------------------

    event_graph = nx.Graph()

    # Disaster type nodes
    type_counts = graph_df["Disaster Type"].value_counts()

    for disaster_type, count in type_counts.items():

        node_id = f"TYPE::{disaster_type}"

        event_graph.add_node(
            node_id,
            label=disaster_type,
            category="Disaster Type",
            count=int(count)
        )

    # Country nodes
    country_counts = graph_df["Country"].value_counts()

    for country, count in country_counts.items():

        node_id = f"COUNTRY::{country}"

        event_graph.add_node(
            node_id,
            label=country,
            category="Country",
            count=int(count)
        )

    # Connections between disaster types and countries
    pair_counts = (
        graph_df.groupby(
            ["Disaster Type", "Country"]
        )
        .size()
        .reset_index(name="Events")
    )

    for _, row in pair_counts.iterrows():

        type_node = f"TYPE::{row['Disaster Type']}"
        country_node = f"COUNTRY::{row['Country']}"

        event_graph.add_edge(
            type_node,
            country_node,
            weight=int(row["Events"])
        )

    # ------------------------------------------
    # DRAW GRAPH
    # ------------------------------------------

    if event_graph.number_of_nodes() == 0:

        st.warning(
            "No EM-DAT records are available for the selected types."
        )

    else:

        positions = nx.spring_layout(
            event_graph,
            seed=42,
            k=0.8
        )

        edge_x = []
        edge_y = []

        for source, target in event_graph.edges():

            x0, y0 = positions[source]
            x1, y1 = positions[target]

            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                width=1,
                color="#456078"
            ),
            hoverinfo="none"
        )

        node_x = []
        node_y = []
        node_text = []
        node_sizes = []
        node_colors = []
        node_hover = []

        for node in event_graph.nodes():

            x, y = positions[node]
            data = event_graph.nodes[node]

            node_x.append(x)
            node_y.append(y)
            node_text.append(data["label"])

            node_sizes.append(
                15 + min(data["count"], 300) ** 0.5 * 2
            )

            if data["category"] == "Disaster Type":
                node_colors.append("#67E8F9")
            else:
                node_colors.append("#F59E0B")

            node_hover.append(
                f"<b>{data['label']}</b><br>"
                f"Category: {data['category']}<br>"
                f"Historical events: {data['count']:,}"
            )

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_text,
            textposition="bottom center",
            textfont=dict(
                color="#E2E8F0",
                size=10
            ),
            hovertext=node_hover,
            hoverinfo="text",
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(
                    width=1,
                    color="#E2E8F0"
                )
            )
        )

        network_fig = go.Figure(
            data=[edge_trace, node_trace]
        )

        network_fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#102A43",
            plot_bgcolor="#102A43",
            height=700,
            title=dict(
                text="Disaster Type ↔ Country Network",
                font=dict(
                    color="#67E8F9",
                    size=20
                )
            ),
            showlegend=False,
            margin=dict(
                l=20,
                r=20,
                t=60,
                b=20
            ),
            xaxis=dict(
                visible=False
            ),
            yaxis=dict(
                visible=False
            )
        )

        st.plotly_chart(
            network_fig,
            use_container_width=True
        )

        st.markdown(
            "<p style='color:#67E8F9;'>"
            "Cyan nodes = Disaster Types &nbsp; | &nbsp; "
            "Orange nodes = Countries"
            "</p>",
            unsafe_allow_html=True
        )

        st.caption(
            "Node size represents the number of historical events. "
            "Connections indicate recorded disaster events between "
            "a disaster type and a country."
        )




# --------------------------------------------------
# TAB 6: MODEL EVALUATION
# --------------------------------------------------

with tab6:

    show_model_evaluation()


# --------------------------------------------------
# TAB 7: EM-DAT HISTORICAL DISASTER DATA
# --------------------------------------------------

with tab7:

    st.subheader("EM-DAT Historical Disaster Analysis")

    st.write(
        "Explore historical disaster events recorded in the "
        "EM-DAT dataset."
    )

    st.caption(
        "Historical disaster-level data from the EM-DAT archive. "
        "These records are not individual infrastructure component "
        "failure observations."
    )

    try:
        emdat_df = load_emdat_data()

    except Exception as error:
        st.error(f"Could not load EM-DAT data: {error}")

    else:

        # Ensure numerical fields are correctly formatted
        emdat_df["Start Year"] = pd.to_numeric(
            emdat_df["Start Year"],
            errors="coerce"
        )

        emdat_df["Total Deaths"] = pd.to_numeric(
            emdat_df["Total Deaths"],
            errors="coerce"
        )

        emdat_df["Total Affected"] = pd.to_numeric(
            emdat_df["Total Affected"],
            errors="coerce"
        )

        emdat_df["Total Damage ('000 US$)"] = pd.to_numeric(
            emdat_df["Total Damage ('000 US$)"],
            errors="coerce"
        )

        # ------------------------------------------
        # FILTERS
        # ------------------------------------------

        st.markdown("### Filter Historical Disasters")

        col1, col2, col3 = st.columns(3)

        with col1:

            disaster_types = sorted(
                emdat_df["Disaster Type"]
                .dropna()
                .unique()
                .tolist()
            )

            selected_type = st.selectbox(
                "Disaster Type",
                ["All Types"] + disaster_types
            )

        with col2:

            countries = sorted(
                emdat_df["Country"]
                .dropna()
                .unique()
                .tolist()
            )

            selected_country = st.selectbox(
                "Country",
                ["All Countries"] + countries
            )

        with col3:

            min_year = int(
                emdat_df["Start Year"].min()
            )

            max_year = int(
                emdat_df["Start Year"].max()
            )

            selected_years = st.slider(
                "Year Range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year)
            )

        # ------------------------------------------
        # APPLY FILTERS
        # ------------------------------------------

        filtered_df = emdat_df.copy()

        filtered_df = filtered_df[
            filtered_df["Start Year"].between(
                selected_years[0],
                selected_years[1]
            )
        ]

        if selected_type != "All Types":

            filtered_df = filtered_df[
                filtered_df["Disaster Type"] == selected_type
            ]

        if selected_country != "All Countries":

            filtered_df = filtered_df[
                filtered_df["Country"] == selected_country
            ]

        # ------------------------------------------
        # HISTORICAL METRICS
        # ------------------------------------------

        def format_reported_sum(series):

            value = pd.to_numeric(
                series,
                errors="coerce"
            ).sum(min_count=1)

            if pd.isna(value):
                return "Not reported"

            return f"{value:,.0f}"

        total_events = len(filtered_df)

        reported_deaths = format_reported_sum(
            filtered_df["Total Deaths"]
        )

        reported_affected = format_reported_sum(
            filtered_df["Total Affected"]
        )

        reported_damage = pd.to_numeric(
            filtered_df["Total Damage ('000 US$)"],
            errors="coerce"
        ).sum(min_count=1)

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Disaster Events",
                f"{total_events:,}"
            )

        with col2:
            st.metric(
                "Reported Deaths",
                reported_deaths
            )

        with col3:
            st.metric(
                "Reported Affected",
                reported_affected
            )

        with col4:

            if pd.isna(reported_damage):
                damage_display = "Not reported"
            else:
                damage_display = (
                    f"${reported_damage / 1000:,.2f} M"
                )

            st.metric(
                "Reported Damage",
                damage_display
            )

        st.caption(
            "Reported damage is displayed in million US dollars. "
            "EM-DAT damage values are recorded in thousands of US dollars. "
            "Missing impact values are not treated as zero."
        )

        st.divider()

        # ------------------------------------------
        # DISASTER EVENTS BY YEAR
        # ------------------------------------------

        st.markdown("### Disaster Events Over Time")

        yearly_events = (
            filtered_df
            .dropna(subset=["Start Year"])
            .groupby("Start Year")
            .size()
            .reset_index(name="Number of Events")
        )

        if not yearly_events.empty:

            yearly_events["Start Year"] = (
                yearly_events["Start Year"].astype(int)
            )

            fig_year = px.line(
                yearly_events,
                x="Start Year",
                y="Number of Events",
                markers=True,
                title="Historical Disaster Events by Year"
            )

            fig_year.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=400
            )

            st.plotly_chart(
                fig_year,
                use_container_width=True
            )

        # ------------------------------------------
        # DISASTER TYPE DISTRIBUTION
        # ------------------------------------------

        st.markdown("### Disaster Type Distribution")

        type_counts = (
            filtered_df["Disaster Type"]
            .value_counts()
            .head(12)
            .reset_index()
        )

        type_counts.columns = [
            "Disaster Type",
            "Number of Events"
        ]

        if not type_counts.empty:

            fig_type = px.bar(
                type_counts,
                x="Number of Events",
                y="Disaster Type",
                orientation="h",
                title="Most Common Disaster Types",
                text="Number of Events"
            )

            fig_type.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=450,
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(
                fig_type,
                use_container_width=True
            )

        # ------------------------------------------
        # HISTORICAL RECORDS TABLE
        # ------------------------------------------

        st.markdown("### Historical Disaster Records")

        display_columns = [
            "DisNo.",
            "Disaster Type",
            "Disaster Subtype",
            "Country",
            "Start Year",
            "Total Deaths",
            "Total Affected",
            "Total Damage ('000 US$)"
        ]

        st.dataframe(
            filtered_df[display_columns],
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# TAB 8: MITIGATION & SOLUTION
# --------------------------------------------------

with tab8:

    st.subheader("Disaster Mitigation & Solution")

    st.write(
        "Explore how infrastructure disruptions may spread "
        "and test strategies that could reduce the modeled impact."
    )

    st.warning(
        "This is a hypothetical infrastructure simulation. "
        "EM-DAT provides historical disaster information, "
        "not measured infrastructure failure chains."
    )

    # ------------------------------------------
    # INFRASTRUCTURE DEPENDENCY MODEL
    # ------------------------------------------

    infrastructure_edges = [
        ("Electricity", "Healthcare", 0.75),
        ("Electricity", "Communication", 0.70),
        ("Electricity", "Water Supply", 0.65),
        ("Transportation", "Healthcare", 0.70),
        ("Transportation", "Food Distribution", 0.65),
        ("Water Supply", "Healthcare", 0.60),
        ("Water Supply", "Food Distribution", 0.50),
        ("Communication", "Public Safety", 0.70),
        ("Communication", "Healthcare", 0.55),
        ("Fuel", "Transportation", 0.65),
        ("Fuel", "Electricity", 0.60),
        ("Food Distribution", "Public Safety", 0.40),
    ]

    sectors = sorted(set(
        [edge[0] for edge in infrastructure_edges]
        + [edge[1] for edge in infrastructure_edges]
    ))

    # ------------------------------------------
    # USER INPUTS
    # ------------------------------------------

    st.markdown("### 1. Select a disaster scenario")

    disaster_name = selected_event.get(
        "Disaster Type", "Selected disaster"
    )

    disaster_country = selected_event.get(
        "Country", "Unknown"
    )

    st.info(
        f"Selected historical event: {disaster_name} "
        f"in {disaster_country}"
    )

    initial_failure = st.selectbox(
        "Which infrastructure sector is initially disrupted?",
        sectors,
        index=sectors.index("Electricity"),
        key="mitigation_initial_failure"
    )

    intervention_options = {
        "No intervention": None,
        "Backup power systems": (
            "Electricity",
            ["Healthcare", "Communication", "Water Supply"]
        ),
        "Alternative transport routes": (
            "Transportation",
            ["Healthcare", "Food Distribution"]
        ),
        "Water reserve systems": (
            "Water Supply",
            ["Healthcare", "Food Distribution"]
        ),
        "Communication backup systems": (
            "Communication",
            ["Public Safety", "Healthcare"]
        ),
        "Fuel reserve systems": (
            "Fuel",
            ["Transportation", "Electricity"]
        ),
    }

    intervention = st.selectbox(
        "Choose a mitigation strategy",
        list(intervention_options.keys()),
        key="mitigation_strategy"
    )

    protection = st.slider(
        "Mitigation effectiveness (%)",
        min_value=0,
        max_value=90,
        value=60,
        step=10,
        key="mitigation_effectiveness"
    )

    failure_threshold = st.slider(
        "Failure propagation threshold",
        min_value=0.30,
        max_value=0.90,
        value=0.55,
        step=0.05,
        key="mitigation_threshold"
    )

    # ------------------------------------------
    # CASCADE SIMULATION FUNCTION
    # ------------------------------------------

    def simulate_infrastructure_cascade(
        initial_sector,
        selected_intervention,
        protection_percent,
        threshold
    ):

        modified_edges = []

        intervention_details = intervention_options[
            selected_intervention
        ]

        for source, target, strength in infrastructure_edges:

            modified_strength = strength

            if intervention_details is not None:

                protected_source, protected_targets = (
                    intervention_details
                )

                if (
                    source == protected_source
                    and target in protected_targets
                ):

                    reduction = protection_percent / 100

                    modified_strength = strength * (
                        1 - reduction
                    )

            modified_edges.append(
                (source, target, modified_strength)
            )

        failed = {initial_sector}

        changed = True

        while changed:

            changed = False

            for target in sectors:

                if target in failed:
                    continue

                incoming_impact = sum(
                    strength
                    for source, destination, strength
                    in modified_edges
                    if destination == target
                    and source in failed
                )

                if incoming_impact >= threshold:

                    failed.add(target)
                    changed = True

        return failed

    # ------------------------------------------
    # RUN BASELINE AND MITIGATED SIMULATIONS
    # ------------------------------------------

    baseline_failures = simulate_infrastructure_cascade(
        initial_failure,
        "No intervention",
        0,
        failure_threshold
    )

    mitigated_failures = simulate_infrastructure_cascade(
        initial_failure,
        intervention,
        protection,
        failure_threshold
    )

    prevented_sectors = (
        baseline_failures - mitigated_failures
    )

    baseline_count = len(baseline_failures)
    mitigated_count = len(mitigated_failures)
    prevented_count = len(prevented_sectors)

    reduction_percent = (
        prevented_count / baseline_count * 100
        if baseline_count > 0
        else 0
    )

    # ------------------------------------------
    # DISPLAY RESULTS
    # ------------------------------------------

    st.markdown("### 2. Compare the results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Failures without mitigation",
        baseline_count
    )

    col2.metric(
        "Failures with mitigation",
        mitigated_count
    )

    col3.metric(
        "Modeled failures avoided",
        prevented_count,
        delta=f"{reduction_percent:.1f}% reduction"
    )

    # ------------------------------------------
    # COMPARISON CHART
    # ------------------------------------------

    comparison_df = pd.DataFrame({
        "Scenario": [
            "Without Mitigation",
            "With Mitigation"
        ],
        "Modeled Failed Sectors": [
            baseline_count,
            mitigated_count
        ]
    })

    st.bar_chart(
        comparison_df.set_index("Scenario"),
        y="Modeled Failed Sectors"
    )

    # ------------------------------------------
    # SECTOR DETAILS
    # ------------------------------------------

    st.markdown("### 3. Infrastructure impact")

    result_df = pd.DataFrame({
        "Infrastructure Sector": sectors,
        "Without Mitigation": [
            "Failed" if sector in baseline_failures
            else "Not failed"
            for sector in sectors
        ],
        "With Mitigation": [
            "Failed" if sector in mitigated_failures
            else "Not failed"
            for sector in sectors
        ]
    })

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )

    # ------------------------------------------
    # SOLUTION RECOMMENDATION
    # ------------------------------------------

    st.markdown("### 4. Suggested mitigation")

    if intervention == "No intervention":

        st.write(
            "Choose a mitigation strategy above to see "
            "how it changes the simulated cascade."
        )

    elif prevented_count > 0:

        st.success(
            f"The selected strategy, '{intervention}', "
            f"avoided {prevented_count} modeled sector "
            f"failure(s) in this scenario."
        )

        st.write(
            "Prioritize protecting the sectors listed "
            "below, and consider backup systems or "
            "alternative service routes."
        )

        st.write(
            "Sectors protected in this simulation:",
            ", ".join(sorted(prevented_sectors))
        )

    else:

        st.info(
            "This intervention did not reduce the number "
            "of modeled failures with the current settings. "
            "Try another strategy or adjust its effectiveness."
        )

    st.caption(
        "Results are illustrative outputs from a simplified "
        "dependency model. They are not verified predictions "
        "of real infrastructure failures or real-world "
        "intervention effectiveness."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CASCADIA-ML | Research Prototype | "
    "Historical Data: EM-DAT | "
    "Infrastructure Dependency Network: Simulated"
)