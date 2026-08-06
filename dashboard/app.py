"""
Factory Intelligence Command Center — Modern Executive Telemetry Dashboard
Neat, clean, visual, and easy to understand for plant operators & decision makers.
Includes Automated Email Alert Dispatching for Critical Machine Failures.
Run:
    streamlit run dashboard/app.py
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import config
from generator.data_generator import generate_live_telemetry_event, generate_batch_telemetry
from preprocessing.preprocess import clean_and_allocate
from database.dynamodb import (
    write_telemetry_batch,
    get_all_machines,
    get_recent_production_runs,
    get_quality_defect_logs,
    get_kpi_summary
)
from dashboard.charts import (
    create_production_timeline_chart,
    create_defect_rate_by_machine_chart,
    create_defect_type_donut_chart,
    create_downtime_shift_chart,
    create_cost_breakdown_chart
)
from aws.notifier import build_critical_alert_email

# Page Setup
st.set_page_config(
    page_title="Factory Intelligence Command Center",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# High-Contrast Executive Dark Theme CSS
st.markdown("""
<style>
    .main {
        background-color: #0B0F19;
        color: #F8FAFC;
        font-family: 'Inter', sans-serif;
    }
    .kpi-card {
        background: linear-gradient(135deg, #1E293B, #0F172A);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
        text-align: center;
    }
    .kpi-title {
        color: #94A3B8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: 700;
        margin-top: 8px;
        color: #FFFFFF;
    }

    /* Machine Card High-Contrast Styling */
    .machine-card {
        background-color: #1E293B !important;
        border-radius: 12px;
        padding: 18px;
        border-left: 5px solid #00F0FF;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.35);
        color: #FFFFFF !important;
    }
    .status-normal { border-left-color: #10B981 !important; }
    .status-warning { border-left-color: #F59E0B !important; }
    .status-critical { border-left-color: #EF4444 !important; }

    .insight-callout {
        background: rgba(0, 240, 255, 0.08);
        border-left: 4px solid #00F0FF;
        border-radius: 8px;
        padding: 14px 18px;
        margin: 14px 0;
        font-size: 0.93rem;
        line-height: 1.5;
        color: #F8FAFC;
    }

    .sim-card {
        background: linear-gradient(135deg, #1E293B, #0F172A);
        border: 1px solid rgba(0, 240, 255, 0.25);
        border-radius: 14px;
        padding: 22px;
        margin-top: 20px;
    }

    /* Tab Button High-Contrast Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        padding-bottom: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1E293B !important;
        border-radius: 8px !important;
        padding: 12px 24px !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #00F0FF !important;
        color: #0F172A !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if "data_loaded" not in st.session_state:
        raw_batch = generate_batch_telemetry(num_days=7, runs_per_day=3)
        processed = clean_and_allocate(raw_batch)
        write_telemetry_batch(processed)
        st.session_state["data_loaded"] = True
        st.session_state["last_updated"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")


def main():
    init_session_state()

    # Sidebar Controls
    st.sidebar.image("https://img.icons8.com/isometric-line/96/factory.png", width=56)
    st.sidebar.title("🏭 Factory Operations")
    st.sidebar.caption("IoT Telemetry & Cost Intelligence")
    st.sidebar.markdown("---")

    st.sidebar.subheader("📍 Line Filter")
    line_options = ["All Lines"] + config.PRODUCTION_LINES
    selected_line = st.sidebar.selectbox("Select Line:", options=line_options)

    st.sidebar.markdown("---")
    st.sidebar.subheader("🕹️ Simulation Controls")

    if st.sidebar.button("⚡ Inject Live Telemetry Tick", use_container_width=True):
        live_raw = generate_live_telemetry_event()
        live_processed = clean_and_allocate(live_raw)
        write_telemetry_batch(live_processed)
        st.session_state["last_updated"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        st.toast("New live telemetry tick injected!", icon="⚡")

    if st.sidebar.button("🔄 Reseed 7-Day Dataset", use_container_width=True):
        raw_batch = generate_batch_telemetry(num_days=7, runs_per_day=3)
        processed = clean_and_allocate(raw_batch)
        write_telemetry_batch(processed)
        st.session_state["last_updated"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        st.toast("7-day dataset reseeded!", icon="🔄")

    st.sidebar.markdown("---")
    st.sidebar.info(f"⏱️ **Last Stream Tick:** {st.session_state.get('last_updated', 'N/A')}")
    st.sidebar.caption("AWS Serverless & DynamoDB Storage Active")

    # Header
    st.title("🏭 Factory Intelligence Command Center")
    st.caption("Real-Time IoT Telemetry Streaming, Dynamic Machine Health, Automated Email Notifications, and Cost Allocation Intelligence")

    # Fetch Data
    runs_data = get_recent_production_runs(limit=3000)
    qc_data = get_quality_defect_logs(limit=3000)
    production_df = pd.DataFrame(runs_data)
    qc_df = pd.DataFrame(qc_data)

    # Line Filter Application
    active_line_str = "all" if selected_line == "All Lines" else selected_line
    if not production_df.empty and active_line_str != "all":
        production_df = production_df[production_df["line_id"] == active_line_str]
    if not qc_df.empty and active_line_str != "all":
        qc_df = qc_df[qc_df["line_id"] == active_line_str]

    # Calculate Top Executive KPIs
    total_units = int(production_df["units_produced"].sum()) if not production_df.empty else 0
    total_defects = int(production_df["defect_count"].sum()) if not production_df.empty else 0
    defect_rate = round((total_defects / total_units * 100.0) if total_units > 0 else 0.0, 2)
    downtime_hours = round(production_df["downtime_minutes"].sum() / 60.0, 1) if not production_df.empty else 0.0
    total_cost = production_df["allocated_total_cost"].sum() if not production_df.empty else 0.0
    unit_cost = round((total_cost / total_units), 2) if total_units > 0 else 0.0

    # 1. Top Executive KPI Row (4 Metric Cards)
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">📈 Total Output</div>
            <div class="kpi-value">{total_units:,}</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        d_color = "#10B981" if defect_rate < 2.0 else ("#F59E0B" if defect_rate <= 5.0 else "#EF4444")
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">🎯 Defect Rate</div>
            <div class="kpi-value" style="color: {d_color};">{defect_rate}%</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">⏱️ Total Downtime</div>
            <div class="kpi-value">{downtime_hours:,.1f} hrs</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">💰 Unit Cost Efficiency</div>
            <div class="kpi-value">${unit_cost:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Dynamic Equipment Health Monitor (Filtered by Selected Line + Email Dispatch Badges)
    st.subheader("⚙️ Live Equipment Health & Maintenance Monitor")
    all_machines = get_all_machines()

    if active_line_str != "all":
        machines = [m for m in all_machines if m.get("line_id") == active_line_str]
    else:
        machines = all_machines

    if machines:
        m_cols = st.columns(len(machines))

        for idx, m in enumerate(machines):
            status_code = m.get("health_status", "NORMAL")
            status_cls = (
                "status-critical" if status_code == "CRITICAL"
                else ("status-warning" if status_code == "WARNING" else "status-normal")
            )
            alerts_list = m.get("active_alerts", [])
            alerts_html = "".join([f"<li style='font-size:0.78rem; color:#FF4D4D; font-weight:600; margin-bottom:2px;'>{a}</li>" for a in alerts_list]) if alerts_list else "<span style='font-size:0.78rem; color:#10B981; font-weight:600;'>All metrics optimal</span>"

            # Email notification callout
            email_badge_html = ""
            if status_code == "CRITICAL":
                email_badge_html = """
                <div style="margin-top: 8px; padding: 6px 10px; background: rgba(239, 68, 68, 0.2); border-left: 3px solid #EF4444; border-radius: 4px; font-size: 0.72rem; color: #FCA5A5;">
                    📧 <strong>Alert Email Dispatched</strong> to manager@factory.com
                </div>
                """

            with m_cols[idx]:
                st.markdown(f"""
                <div class="machine-card {status_cls}">
                    <div style="font-weight: 700; font-size: 0.98rem; color: #FFFFFF; margin-bottom: 4px;">{m['machine_code']}: {m['machine_name']}</div>
                    <div style="font-size: 0.82rem; color: #94A3B8; margin-bottom: 6px;">Line: <span style="color: #00F0FF; font-weight: 600;">{m['line_id']}</span></div>
                    <div style="font-size: 0.88rem; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">{m.get('status_badge', 'NORMAL 🟢')}</div>
                    <hr style="margin: 8px 0; border-color: rgba(255,255,255,0.2);">
                    <div style="font-size: 0.78rem; color: #E2E8F0; font-weight: 600; margin-bottom: 4px;">Active Alerts:</div>
                    <ul style="padding-left: 16px; margin: 0;">{alerts_html}</ul>
                    {email_badge_html}
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No machine assets found for the selected production line.")

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Clean Interactive Analytics Hub
    st.subheader("📊 Operational Analytics Hub")
    tab_prod, tab_qual, tab_cost = st.tabs([
        "📈 Production Volume Output",
        "🎯 Quality & Defect Breakdown",
        "💵 Operating Cost Breakdown"
    ])

    # =========================================================================
    # TAB 1: PRODUCTION VOLUME OUTPUT
    # =========================================================================
    with tab_prod:
        col_p1, col_p2 = st.columns([1.6, 1.0])
        with col_p1:
            if not production_df.empty:
                fig_prod = create_production_timeline_chart(production_df)
                st.plotly_chart(fig_prod, use_container_width=True)

        with col_p2:
            if not production_df.empty:
                fig_dt = create_downtime_shift_chart(production_df)
                st.plotly_chart(fig_dt, use_container_width=True)

        st.markdown("""
        <div class="insight-callout">
            <strong>💡 Production Summary:</strong> Track daily unit output across 
            <strong>Power-Transformer-Line</strong>, <strong>Distribution-Transformer-Line</strong>, and <strong>Switchgear-Line</strong>. 
            Night-shift downtime directly correlates with production volume drops.
        </div>
        """, unsafe_allow_html=True)

    # =========================================================================
    # TAB 2: QUALITY & DEFECT BREAKDOWN
    # =========================================================================
    with tab_qual:
        col_q1, col_q2 = st.columns([1.3, 1.0])
        with col_q1:
            if not production_df.empty:
                fig_m_def = create_defect_rate_by_machine_chart(production_df)
                st.plotly_chart(fig_m_def, use_container_width=True)

        with col_q2:
            if not qc_df.empty:
                fig_donut = create_defect_type_donut_chart(qc_df)
                st.plotly_chart(fig_donut, use_container_width=True)

        st.markdown("""
        <div class="insight-callout">
            <strong>💡 Quality Summary:</strong> Defect rates above 5.0% are highlighted in RED (such as M03 Vacuum Drying). 
            Defect categories track Insulation Faults, Dimension Errors, Electrical Faults, and Winding Misalignments.
        </div>
        """, unsafe_allow_html=True)

    # =========================================================================
    # TAB 3: OPERATING COST BREAKDOWN
    # =========================================================================
    with tab_cost:
        if not production_df.empty:
            fig_cost = create_cost_breakdown_chart(production_df)
            st.plotly_chart(fig_cost, use_container_width=True)

        st.markdown("""
        <div class="insight-callout">
            <strong>💡 Cost Allocation Rule:</strong> Daily line operating costs (Material, Labor, Overhead) are allocated to individual machine shift runs 
            proportional to unit volume output (<strong>Allocation Ratio = Shift Units / Line Daily Total Units</strong>), completely eliminating BI double-counting.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Productive What-If Operational Decision Support System (What-If Simulator)
    st.subheader("⚡ Executive Decision Support System (What-If Simulator)")
    st.caption("Model operational improvements to forecast financial savings and unit cost reductions.")

    st.markdown('<div class="sim-card">', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)

    with s1:
        m03_target = st.slider("🎯 Target Defect Rate (%)", min_value=1.0, max_value=10.0, value=2.0, step=0.5)
    with s2:
        mat_discount = st.slider("🤝 Material Price Negotiation (%)", min_value=-15.0, max_value=15.0, value=-5.0, step=1.0)
    with s3:
        maint_opt = st.checkbox("⚡ Optimize Preventive Maintenance Loops", value=True)

    proj_defect = min(defect_rate, round(m03_target, 2))
    proj_unit_cost = round(unit_cost * (1.0 + mat_discount / 100.0), 2)
    unit_cost_delta = round(proj_unit_cost - unit_cost, 2)
    proj_savings = max(0, int((unit_cost - proj_unit_cost) * total_units))

    r1, r2, r3 = st.columns(3)
    with r1:
        st.metric(
            label="Projected Defect Rate",
            value=f"{proj_defect}%",
            delta=f"{proj_defect - defect_rate:.2f}%"
        )
    with r2:
        st.metric(
            label="Projected Unit Cost",
            value=f"${proj_unit_cost:.2f}",
            delta=f"${unit_cost_delta:.2f}"
        )
    with r3:
        st.metric(
            label="Estimated Financial Savings",
            value=f"${proj_savings:,}"
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # 5. Interactive Emergency Email Alert Inspector Drawer
    with st.expander("📧 Inspection Drawer: Automated Email Emergency Dispatch Payload", expanded=False):
        critical_m = next((m for m in machines if m.get("health_status") == "CRITICAL"), None)
        if critical_m:
            email_payload = build_critical_alert_email(critical_m)
            st.markdown(f"**Target Recipient:** `manager@factory.com` (Plant Operations Manager)")
            st.markdown(f"**Email Subject:** `{email_payload['subject']}`")
            st.code(email_payload["body"], language="text")
        else:
            st.info("No CRITICAL machines detected in the current filter range. All equipment operating normally.")


if __name__ == "__main__":
    main()
