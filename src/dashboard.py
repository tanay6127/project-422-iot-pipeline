import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from config import DB_PATH

st.set_page_config(page_title="Project 422 | Data Lineage", layout="wide")
# --- Custom Glassmorphism & Neon Dark Theme ---
st.markdown("""
<style>
    /* Subtle radial dark gradient background */
    .stApp {
        background: radial-gradient(circle at top left, #11192e 0%, #0b0f19 45%, #06090f 100%);
        color: #f1f5f9;
    }

    /* Clean header typography with subtle glow */
    h1 {
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
        margin-bottom: 0.2rem !important;
    }

    /* Glassmorphic KPI metric cards */
    div[data-testid="stMetric"] {
        background: rgba(17, 25, 40, 0.65);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35), 0 0 15px rgba(56, 189, 248, 0.08);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.65);
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.5), 0 0 22px rgba(56, 189, 248, 0.25);
    }

    /* Metric label & value styling */
    div[data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    div[data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-weight: 700 !important;
        font-size: 1.9rem !important;
    }

    /* Glass container for tables */
    div[data-testid="stDataFrame"] {
        background: rgba(15, 23, 42, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 14px;
        padding: 8px;
        overflow: hidden;
    }

    /* Subheaders with cyan accent bar */
    h2, h3 {
        color: #e2e8f0 !important;
        border-left: 3px solid #38bdf8;
        padding-left: 10px;
        margin-top: 1.4rem !important;
    }

    /* Hide default Streamlit hamburger & footer for a cleaner app look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
st.title("Manufacturing IoT Data Pipeline — Metadata & Lineage")
st.markdown(
    """<span style="background: rgba(16, 185, 129, 0.18); color: #34d399;
    border: 1px solid rgba(52, 211, 153, 0.4); padding: 4px 12px;
    border-radius: 999px; font-size: 0.82rem; font-weight: 600;">
    ● PIPELINE ACTIVE &nbsp;|&nbsp; AI4I 2020 DATASET
    </span>""",
    unsafe_allow_html=True
)
st.caption("Project 422 | Prefect orchestration · SQLite metadata · Data quality · Cost estimates")

if not DB_PATH.exists():
    st.info("No pipeline runs yet. Run `python src/run_pipeline.py` first.")
    st.stop()
con = sqlite3.connect(DB_PATH)
runs = pd.read_sql_query("SELECT * FROM pipeline_runs ORDER BY started_at DESC", con)
lineage = pd.read_sql_query("SELECT * FROM lineage_events ORDER BY event_id DESC", con)
metadata = pd.read_sql_query("SELECT * FROM dataset_metadata ORDER BY dataset_id DESC", con)
con.close()
if runs.empty:
    st.info("No pipeline runs recorded yet.")
    st.stop()
latest = runs.iloc[0]
a,b,c,d = st.columns(4)
a.metric("Latest status", latest.status)
b.metric("Input rows", f"{int(latest.input_rows):,}")
c.metric("Output rows", f"{int(latest.output_rows):,}")
d.metric("Estimated cost (USD)", f"${latest.estimated_cost_usd:.6f}")
st.subheader("Pipeline run history")
st.dataframe(runs, use_container_width=True, hide_index=True)
if len(runs) > 1:
    fig = px.bar(runs.sort_values("started_at"), x="run_id", y="duration_seconds", title="Pipeline duration by run")
    st.plotly_chart(fig, use_container_width=True)
st.subheader("Dataset metadata")
st.dataframe(metadata, use_container_width=True, hide_index=True)
st.subheader("Data lineage events")
st.dataframe(lineage, use_container_width=True, hide_index=True)
st.subheader("Latest output preview")
out = latest.output_file
if isinstance(out, str) and out:
    tab1, tab2, tab3 = st.tabs(["📊 Overview & Charts", "🧾 Run History", "🗂️ Dataset Metadata"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Rows Processed per Run")
        st.bar_chart(runs.set_index("started_at")["output_rows"], color="#38bdf8")
    with c2:
        st.subheader("Run Duration (s)")
        st.line_chart(runs.set_index("started_at")["duration_seconds"], color="#c084fc")

with tab2:
    st.dataframe(runs, use_container_width=True, hide_index=True)

with tab3:
    st.dataframe(metadata, use_container_width=True, hide_index=True)