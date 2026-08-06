"""
Plotly Chart Builders & Dashboard KPI Renderers for Factory Monitoring System.
Ensures zero text overlap between chart titles, legend labels, and axis titles.
"""

from typing import Dict, List, Any, Tuple
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_production_timeline_chart(production_df: pd.DataFrame) -> go.Figure:
    """
    Creates a clean, smooth production volume line chart with no text collisions.
    """
    if production_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No Production Data Available")
        return fig

    # Aggregate daily units per line
    df_daily = production_df.groupby(["date", "line_id"])["units_produced"].sum().reset_index()

    fig = px.line(
        df_daily,
        x="date",
        y="units_produced",
        color="line_id",
        markers=True,
        title="📈 Daily Production Volume Output by Line",
        labels={"date": "Date", "units_produced": "Units Produced", "line_id": ""},
        color_discrete_map={
            "Power-Transformer-Line": "#00F0FF",
            "Distribution-Transformer-Line": "#A855F7",
            "Switchgear-Line": "#10B981"
        }
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=8))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#F8FAFC", size=13),
        margin=dict(l=30, r=30, t=60, b=60),
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.2,
            xanchor="center",
            x=0.5
        )
    )
    return fig


def create_downtime_shift_chart(production_df: pd.DataFrame) -> go.Figure:
    """
    Creates shift downtime comparison chart with clean text margins.
    """
    if production_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No Downtime Data Available")
        return fig

    shift_dt = production_df.groupby("shift")["downtime_minutes"].sum().reset_index()

    shift_order = {"Morning": 1, "Evening": 2, "Night": 3}
    shift_dt["sort_key"] = shift_dt["shift"].map(shift_order)
    shift_dt = shift_dt.sort_values("sort_key")

    colors = ["#38BDF8" if s != "Night" else "#EF4444" for s in shift_dt["shift"]]

    fig = go.Figure(data=[
        go.Bar(
            x=shift_dt["shift"],
            y=shift_dt["downtime_minutes"],
            marker_color=colors,
            text=[f"{v:,} mins ({(v/60):.1f}h)" for v in shift_dt["downtime_minutes"]],
            textposition="auto"
        )
    ])

    fig.update_layout(
        title="⌛ Stoppage Downtime Minutes by Shift",
        xaxis_title="Operating Shift",
        yaxis_title="Downtime (Mins)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC", size=13),
        margin=dict(l=30, r=30, t=60, b=40),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)")
    )
    return fig


def create_defect_rate_by_machine_chart(production_df: pd.DataFrame) -> go.Figure:
    """
    Creates clean bar chart of defect rate (%) per machine asset.
    """
    if production_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No Defect Data Available")
        return fig

    df_m = production_df.groupby("machine_id").agg(
        total_units=("units_produced", "sum"),
        total_defects=("defect_count", "sum")
    ).reset_index()

    m_name_map = {
        1: "M01: Core Winding",
        2: "M02: Tank Welding",
        3: "M03: Vacuum Drying ⚠️",
        4: "M04: Vacuum Interrupter",
        5: "M05: HV Test Bench"
    }
    df_m["machine_name"] = df_m["machine_id"].map(m_name_map)
    df_m["defect_rate_pct"] = (df_m["total_defects"] / df_m["total_units"] * 100.0).round(2)

    colors = ["#EF4444" if r > 5.0 else "#00F0FF" for r in df_m["defect_rate_pct"]]

    fig = go.Figure(data=[
        go.Bar(
            x=df_m["machine_name"],
            y=df_m["defect_rate_pct"],
            marker_color=colors,
            text=[f"{v:.2f}%" for v in df_m["defect_rate_pct"]],
            textposition="auto"
        )
    ])

    fig.update_layout(
        title="🎯 Machine Defect Rate (%) Comparison",
        xaxis_title="Machine Asset",
        yaxis_title="Defect Rate (%)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC", size=13),
        margin=dict(l=30, r=30, t=60, b=40),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)")
    )
    return fig


def create_defect_type_donut_chart(defects_df: pd.DataFrame) -> go.Figure:
    """
    Creates clean donut chart for defect category distribution with non-overlapping legend.
    """
    if defects_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No Defect Logged")
        return fig

    defect_counts = defects_df["defect_type"].value_counts().reset_index()
    defect_counts.columns = ["defect_type", "count"]

    fig = px.pie(
        defect_counts,
        values="count",
        names="defect_type",
        hole=0.55,
        title="🍩 Defect Type Distribution",
        color_discrete_sequence=["#F43F5E", "#00F0FF", "#A855F7", "#F59E0B"]
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC", size=13),
        margin=dict(l=30, r=30, t=60, b=60),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5
        )
    )
    return fig


def create_cost_breakdown_chart(production_df: pd.DataFrame) -> go.Figure:
    """
    Creates clean stacked bar chart of allocated costs per line without text collisions.
    """
    if production_df.empty or "allocated_total_cost" not in production_df.columns:
        fig = go.Figure()
        fig.update_layout(title="No Cost Data Available")
        return fig

    cost_summary = production_df.groupby("line_id")[
        ["allocated_material_cost", "allocated_labor_cost", "allocated_overhead_cost"]
    ].sum().reset_index()

    fig = go.Figure(data=[
        go.Bar(name="Material Cost ($)", x=cost_summary["line_id"], y=cost_summary["allocated_material_cost"], marker_color="#00F0FF"),
        go.Bar(name="Labor Wages ($)", x=cost_summary["line_id"], y=cost_summary["allocated_labor_cost"], marker_color="#A855F7"),
        go.Bar(name="Overhead Utilities ($)", x=cost_summary["line_id"], y=cost_summary["allocated_overhead_cost"], marker_color="#F59E0B")
    ])

    fig.update_layout(
        barmode="stack",
        title="💵 Allocated Operating Expenses by Production Line ($)",
        xaxis_title="Production Line",
        yaxis_title="Allocated Expense ($)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC", size=13),
        margin=dict(l=30, r=30, t=60, b=60),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)"),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.2,
            xanchor="center",
            x=0.5
        )
    )
    return fig
