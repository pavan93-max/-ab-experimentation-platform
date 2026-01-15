"""
Streamlit dashboard for A/B experiment monitoring.

Displays experiment overview, metrics, statistical tests, and decisions.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.metrics import compute_all_metrics, calculate_lift
from src.statistics import test_hypothesis, compute_confidence_interval_proportion
from src.utils import validate_experiment_data, create_experiment_log
import plotly.express as px
import plotly.graph_objects as go


st.set_page_config(
    page_title="A/B Experiment Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 A/B Experiment Dashboard")
st.markdown("---")

# Sidebar for data upload
st.sidebar.header("Data Input")
uploaded_file = st.sidebar.file_uploader(
    "Upload experiment data (CSV)",
    type=["csv"]
)

# Load default data if no upload
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    # Try to load default data
    try:
        df = pd.read_csv("data/raw_events.csv")
        st.sidebar.success("Loaded default data from data/raw_events.csv")
    except FileNotFoundError:
        st.error("Please upload a CSV file or ensure data/raw_events.csv exists")
        st.stop()

# Convert timestamp if present
if "timestamp" in df.columns:
    df["timestamp"] = pd.to_datetime(df["timestamp"])

# Experiment configuration
st.sidebar.header("Experiment Config")
primary_metric = st.sidebar.selectbox(
    "Primary Metric",
    ["ctr", "conversion_rate", "session_duration"],
    index=0
)
alpha = st.sidebar.slider("Significance Level (α)", 0.01, 0.10, 0.05, 0.01)

# Data validation
st.header("🔍 Data Validation")
validation_results = validate_experiment_data(df)

col1, col2, col3 = st.columns(3)

with col1:
    srm_valid = validation_results["sample_ratio"]["is_valid"]
    srm_status = "✅ Valid" if srm_valid else "❌ Invalid (SRM detected)"
    st.metric("Sample Ratio", srm_status)
    st.caption(
        f"Treatment: {validation_results['sample_ratio']['treatment_proportion']:.1%} | "
        f"Control: {validation_results['sample_ratio']['control_proportion']:.1%}"
    )

with col2:
    missing_status = "✅ No Missing" if not validation_results["missing_data"]["has_missing"] else "⚠️ Missing Data"
    st.metric("Data Quality", missing_status)

with col3:
    date_range = validation_results["date_range"]["date_range_days"]
    st.metric("Experiment Duration", f"{date_range} days")

if not srm_valid:
    st.error("⚠️ Sample Ratio Mismatch detected! Experiment may be invalid.")

st.markdown("---")

# Compute metrics
st.header("📈 Metrics Overview")

metrics_dict = compute_all_metrics(df, primary_metric=primary_metric)
primary_metrics = metrics_dict["primary"]

# Display primary metric
st.subheader(f"Primary Metric: {primary_metric.upper().replace('_', ' ')}")

metric_cols = st.columns(len(primary_metrics))

for idx, row in primary_metrics.iterrows():
    variant = row["variant"]
    
    if primary_metric == "ctr":
        value = row["ctr"]
        metric_cols[idx].metric(
            f"{variant.capitalize()} CTR",
            f"{value:.4f}",
            help=f"Impressions: {int(row['impressions'])}, Clicks: {int(row['clicks'])}"
        )
    elif primary_metric == "conversion_rate":
        value = row["conversion_rate"]
        metric_cols[idx].metric(
            f"{variant.capitalize()} Conversion Rate",
            f"{value:.4f}",
            help=f"Users: {int(row['unique_users'])}, Purchases: {int(row['purchases'])}"
        )
    elif primary_metric == "session_duration":
        value = row["mean_duration"]
        metric_cols[idx].metric(
            f"{variant.capitalize()} Avg Duration",
            f"{value:.1f}s",
            help=f"Count: {int(row['count'])}"
        )

# Calculate lift
control_row = primary_metrics[primary_metrics["variant"] == "control"].iloc[0]
treatment_row = primary_metrics[primary_metrics["variant"] == "treatment"].iloc[0]

if primary_metric == "ctr":
    control_value = control_row["ctr"]
    treatment_value = treatment_row["ctr"]
elif primary_metric == "conversion_rate":
    control_value = control_row["conversion_rate"]
    treatment_value = treatment_row["conversion_rate"]
else:
    control_value = control_row["mean_duration"]
    treatment_value = treatment_row["mean_duration"]

lift = calculate_lift(control_value, treatment_value)

# Statistical testing
st.subheader("🧪 Statistical Testing")

test_results = test_hypothesis(df, metric_type=primary_metric, alternative="two-sided")
p_value = test_results["p_value"]
statistic = test_results["statistic"]

# Display test results
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Lift", f"{lift:.2f}%")

with col2:
    st.metric("P-value", f"{p_value:.4f}")

with col3:
    st.metric("Test Statistic", f"{statistic:.3f}")

with col4:
    significant = p_value < alpha
    decision = "✅ Significant" if significant else "❌ Not Significant"
    st.metric("Result", decision)

# Confidence intervals
if primary_metric in ["ctr", "conversion_rate"]:
    st.subheader("📊 Confidence Intervals")
    
    if primary_metric == "ctr":
        clicks_t = (df[df["variant"] == "treatment"]["event_type"] == "click").sum()
        impr_t = (df[df["variant"] == "treatment"]["event_type"] == "view").sum()
        clicks_c = (df[df["variant"] == "control"]["event_type"] == "click").sum()
        impr_c = (df[df["variant"] == "control"]["event_type"] == "view").sum()
        
        p_t, ci_lower_t, ci_upper_t = compute_confidence_interval_proportion(clicks_t, impr_t)
        p_c, ci_lower_c, ci_upper_c = compute_confidence_interval_proportion(clicks_c, impr_c)
    
    elif primary_metric == "conversion_rate":
        treatment_data = df[df["variant"] == "treatment"]
        control_data = df[df["variant"] == "control"]
        
        users_t = treatment_data["user_id"].nunique()
        purchases_t = (treatment_data["event_type"] == "purchase").sum()
        users_c = control_data["user_id"].nunique()
        purchases_c = (control_data["event_type"] == "purchase").sum()
        
        p_t, ci_lower_t, ci_upper_t = compute_confidence_interval_proportion(purchases_t, users_t)
        p_c, ci_lower_c, ci_upper_c = compute_confidence_interval_proportion(purchases_c, users_c)
    
    ci_cols = st.columns(2)
    
    with ci_cols[0]:
        st.write("**Control**")
        st.write(f"95% CI: [{ci_lower_c:.4f}, {ci_upper_c:.4f}]")
    
    with ci_cols[1]:
        st.write("**Treatment**")
        st.write(f"95% CI: [{ci_lower_t:.4f}, {ci_upper_t:.4f}]")

# Decision banner
st.markdown("---")
st.header("🎯 Experiment Decision")

# Decision logic
if p_value < alpha and lift > 0:
    decision = "🚀 SHIP"
    decision_color = "green"
    decision_text = "Treatment shows statistically significant improvement. Recommend shipping."
elif p_value < alpha and lift < 0:
    decision = "⛔ DO NOT SHIP"
    decision_color = "red"
    decision_text = "Treatment shows statistically significant negative impact. Do not ship."
else:
    decision = "⏸️ CONTINUE EXPERIMENT"
    decision_color = "orange"
    decision_text = "No statistically significant difference detected. Consider continuing experiment or increasing sample size."

st.markdown(
    f'<div style="background-color: {decision_color}; padding: 20px; border-radius: 10px; text-align: center;">'
    f'<h2 style="color: white;">{decision}</h2>'
    f'<p style="color: white;">{decision_text}</p>'
    f'</div>',
    unsafe_allow_html=True
)

# Guardrail metrics
st.markdown("---")
st.header("🛡️ Guardrail Metrics")

guardrail_cols = st.columns(2)

with guardrail_cols[0]:
    st.subheader("Bounce Rate")
    bounce_df = metrics_dict["bounce_rate"]
    for _, row in bounce_df.iterrows():
        st.write(f"{row['variant'].capitalize()}: {row['bounce_rate']:.2%}")

with guardrail_cols[1]:
    st.subheader("Error Rate")
    error_df = metrics_dict["error_rate"]
    for _, row in error_df.iterrows():
        st.write(f"{row['variant'].capitalize()}: {row['error_rate']:.2%}")

# Visualization
st.markdown("---")
st.header("📉 Visualizations")

viz_cols = st.columns(2)

with viz_cols[0]:
    # Metric comparison bar chart
    if primary_metric == "ctr":
        fig = px.bar(
            primary_metrics,
            x="variant",
            y="ctr",
            title="CTR by Variant",
            color="variant",
            color_discrete_map={"control": "#1f77b4", "treatment": "#ff7f0e"}
        )
    elif primary_metric == "conversion_rate":
        fig = px.bar(
            primary_metrics,
            x="variant",
            y="conversion_rate",
            title="Conversion Rate by Variant",
            color="variant",
            color_discrete_map={"control": "#1f77b4", "treatment": "#ff7f0e"}
        )
    else:
        fig = px.bar(
            primary_metrics,
            x="variant",
            y="mean_duration",
            title="Average Session Duration by Variant",
            color="variant",
            color_discrete_map={"control": "#1f77b4", "treatment": "#ff7f0e"}
        )
    st.plotly_chart(fig, use_container_width=True)

with viz_cols[1]:
    # Daily trend
    if "timestamp" in df.columns:
        daily_events = (
            df.groupby([df["timestamp"].dt.date, "variant"])
            .size()
            .reset_index(name="count")
        )
        daily_events["timestamp"] = pd.to_datetime(daily_events["timestamp"])
        
        fig = px.line(
            daily_events,
            x="timestamp",
            y="count",
            color="variant",
            title="Daily Event Count",
            color_discrete_map={"control": "#1f77b4", "treatment": "#ff7f0e"}
        )
        st.plotly_chart(fig, use_container_width=True)

# Experiment log
st.markdown("---")
st.header("📝 Experiment Log")

exp_id = st.text_input("Experiment ID", value="homepage_v2")
start_date = st.date_input("Start Date", value=df["timestamp"].min().date() if "timestamp" in df.columns else pd.Timestamp.now().date())
end_date = st.date_input("End Date", value=df["timestamp"].max().date() if "timestamp" in df.columns else pd.Timestamp.now().date())

if st.button("Save Experiment Log"):
    experiment_log = create_experiment_log(
        exp_id=exp_id,
        start_date=str(start_date),
        end_date=str(end_date),
        metrics=primary_metrics.to_dict(),
        p_value=p_value,
        lift=lift,
        decision=decision.replace("🚀 ", "").replace("⛔ ", "").replace("⏸️ ", "")
    )
    
    st.success("Experiment log saved!")
    st.json(experiment_log)

