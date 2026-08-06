"""
Preprocessing & Cost Allocation Engine for Factory Monitoring System.
Performs data validation, sanitization, cost allocation calculations, dynamic machine health evaluations,
and dispatches automated email alerts when machine assets hit CRITICAL status.
"""

from datetime import datetime, timezone
from typing import Dict, List, Any, Tuple, Optional
import logging

import config
from aws.notifier import send_email_alert

logger = logging.getLogger("factory_monitoring")


def clean_production_runs(production_runs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Sanitizes production run payloads, ensuring numerical bounds and non-null values.
    """
    cleaned_runs = []
    for run in production_runs:
        run_copy = dict(run)

        raw_units = run_copy.get("units_produced", 0)
        units_produced = max(0, int(raw_units)) if raw_units is not None else 0
        run_copy["units_produced"] = units_produced

        raw_defects = run_copy.get("defect_count", 0)
        defects = max(0, int(raw_defects)) if raw_defects is not None else 0
        run_copy["defect_count"] = min(defects, units_produced)

        raw_downtime = run_copy.get("downtime_minutes", 0)
        run_copy["downtime_minutes"] = max(0, int(raw_downtime)) if raw_downtime is not None else 0

        run_copy["shift"] = run_copy.get("shift", "Morning")
        run_copy["line_id"] = run_copy.get("line_id", config.PRODUCTION_LINES[0])
        run_copy["product_code"] = run_copy.get("product_code", "PRD-101")
        run_copy["operator_id"] = run_copy.get("operator_id", "OP-100")

        run_copy["defect_rate_pct"] = round(
            (run_copy["defect_count"] / run_copy["units_produced"] * 100.0) if units_produced > 0 else 0.0, 2
        )

        cleaned_runs.append(run_copy)

    return cleaned_runs


def clean_quality_checks(quality_checks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Sanitizes quality control defect logs.
    """
    cleaned_checks = []
    for check in quality_checks:
        c_copy = dict(check)
        c_copy["defect_type"] = c_copy.get("defect_type", "Scratch")
        c_copy["severity"] = c_copy.get("severity", "Medium")
        c_copy["inspector_id"] = c_copy.get("inspector_id", "QC-200")
        c_copy["line_id"] = c_copy.get("line_id", config.PRODUCTION_LINES[0])
        cleaned_checks.append(c_copy)
    return cleaned_checks


def clean_cost_data(cost_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Sanitizes daily financial cost records.
    """
    cleaned_costs = []
    for cost in cost_data:
        c_copy = dict(cost)
        c_copy["material_cost"] = max(0.0, float(c_copy.get("material_cost", 0.0)))
        c_copy["labor_cost"] = max(0.0, float(c_copy.get("labor_cost", 0.0)))
        c_copy["overhead_cost"] = max(0.0, float(c_copy.get("overhead_cost", 0.0)))
        c_copy["total_line_cost"] = round(
            c_copy["material_cost"] + c_copy["labor_cost"] + c_copy["overhead_cost"], 2
        )
        cleaned_costs.append(c_copy)
    return cleaned_costs


def calculate_cost_allocation(
    production_runs: List[Dict[str, Any]],
    cost_data: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Allocates daily line operating costs to individual production runs to prevent BI double-counting.
    Formula: Shift Allocated Cost = Daily Line Cost * (Shift Units / Total Line Daily Units)
    """
    cost_lookup = {}
    for cost in cost_data:
        key = (cost["date"], cost["line_id"])
        cost_lookup[key] = cost

    line_daily_units: Dict[Tuple[str, str], int] = {}
    for run in production_runs:
        key = (run["date"], run["line_id"])
        line_daily_units[key] = line_daily_units.get(key, 0) + run["units_produced"]

    allocated_runs = []
    for run in production_runs:
        run_copy = dict(run)
        key = (run["date"], run["line_id"])
        total_units_for_line_date = line_daily_units.get(key, 0)

        alloc_mat, alloc_lab, alloc_over, alloc_total, ratio = 0.0, 0.0, 0.0, 0.0, 0.0

        if total_units_for_line_date > 0 and key in cost_lookup:
            ratio = run["units_produced"] / float(total_units_for_line_date)
            line_cost = cost_lookup[key]

            alloc_mat = round(line_cost["material_cost"] * ratio, 2)
            alloc_lab = round(line_cost["labor_cost"] * ratio, 2)
            alloc_over = round(line_cost["overhead_cost"] * ratio, 2)
            alloc_total = round(alloc_mat + alloc_lab + alloc_over, 2)

        run_copy["allocation_ratio"] = round(ratio, 4)
        run_copy["allocated_material_cost"] = alloc_mat
        run_copy["allocated_labor_cost"] = alloc_lab
        run_copy["allocated_overhead_cost"] = alloc_over
        run_copy["allocated_total_cost"] = alloc_total

        allocated_runs.append(run_copy)

    return allocated_runs


def evaluate_machine_health(
    machines: List[Dict[str, Any]],
    production_runs: List[Dict[str, Any]],
    current_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Evaluates dynamic live machine health & maintenance alerts:
    - Maintenance Overdue Alert: (current_date - last_maintenance_date) > 180 days
    - Defect Rate Alert: Defect Rate > 5.0%
    - Downtime Spike Alert: Downtime > 30 minutes in a single run

    Dispatches automated email alerts whenever a machine hits CRITICAL status.
    """
    ref_dt = datetime.now(timezone.utc)
    if current_date:
        try:
            ref_dt = datetime.strptime(current_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            pass

    evaluated_machines = []

    machine_runs: Dict[int, List[Dict[str, Any]]] = {}
    for run in production_runs:
        m_id = run["machine_id"]
        if m_id not in machine_runs:
            machine_runs[m_id] = []
        machine_runs[m_id].append(run)

    for machine in machines:
        m_copy = dict(machine)
        m_id = m_copy["machine_id"]
        m_code = m_copy.get("machine_code", f"M{m_id:02d}")
        m_copy["machine_code"] = m_code

        last_maint_str = m_copy.get("last_maintenance_date", "2026-01-01")

        maint_days = 0
        try:
            last_maint_dt = datetime.strptime(last_maint_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            maint_days = (ref_dt - last_maint_dt).days
        except ValueError:
            maint_days = 0

        maint_overdue = maint_days > 180

        runs = machine_runs.get(m_id, [])
        total_units = sum(r["units_produced"] for r in runs)
        total_defects = sum(r["defect_count"] for r in runs)
        max_downtime = max((r["downtime_minutes"] for r in runs), default=0)

        defect_rate_pct = (total_defects / total_units * 100.0) if total_units > 0 else 0.0
        defect_alert = defect_rate_pct > 5.0
        downtime_alert = max_downtime > 30

        if maint_overdue or (defect_alert and downtime_alert):
            status_code = "CRITICAL"
            status_badge = "CRITICAL / MAINTENANCE OVERDUE 🔴"
        elif defect_alert or downtime_alert:
            status_code = "WARNING"
            status_badge = "ATTENTION NEEDED 🟡"
        else:
            status_code = "NORMAL"
            status_badge = "NORMAL 🟢"

        alerts = []
        if maint_overdue:
            alerts.append(f"Maintenance Overdue ({maint_days} days since service)")
        if defect_alert:
            alerts.append(f"High Defect Rate ({defect_rate_pct:.1f}% > 5.0%)")
        if downtime_alert:
            alerts.append(f"Downtime Spike ({max_downtime} mins > 30 mins)")

        m_copy["maintenance_days"] = maint_days
        m_copy["maintenance_overdue"] = maint_overdue
        m_copy["defect_rate_pct"] = round(defect_rate_pct, 2)
        m_copy["max_downtime_minutes"] = max_downtime
        m_copy["defect_alert"] = defect_alert
        m_copy["downtime_alert"] = downtime_alert
        m_copy["health_status"] = status_code
        m_copy["status_badge"] = status_badge
        m_copy["active_alerts"] = alerts

        # Dispatch automated email alert if CRITICAL
        if status_code == "CRITICAL":
            email_res = send_email_alert(m_copy)
            m_copy["email_alert_dispatched"] = True
            m_copy["email_alert_status"] = email_res.get("status", "DISPATCHED")
            m_copy["email_alert_subject"] = email_res.get("subject", "")
            logger.warning(f"CRITICAL Machine Alert Dispatched: {m_code} -> {email_res.get('status')}")

        evaluated_machines.append(m_copy)

    return evaluated_machines


def clean_and_allocate(raw_payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main orchestration function to clean raw telemetry payload, compute cost allocation,
    and evaluate machine health alerts with automated email dispatch.
    """
    raw_machines = raw_payload.get("machines", config.MASTER_MACHINES)
    raw_production = raw_payload.get("production", [])
    raw_quality = raw_payload.get("quality_checks", [])
    raw_costs = raw_payload.get("cost_data", [])

    cleaned_runs = clean_production_runs(raw_production)
    cleaned_qc = clean_quality_checks(raw_quality)
    cleaned_costs = clean_cost_data(raw_costs)

    allocated_runs = calculate_cost_allocation(cleaned_runs, cleaned_costs)
    evaluated_machines = evaluate_machine_health(raw_machines, allocated_runs)

    total_units = sum(r["units_produced"] for r in allocated_runs)
    total_defects = sum(r["defect_count"] for r in allocated_runs)
    total_downtime = sum(r["downtime_minutes"] for r in allocated_runs)
    total_allocated_cost = sum(r["allocated_total_cost"] for r in allocated_runs)
    factory_defect_rate = round((total_defects / total_units * 100.0) if total_units > 0 else 0.0, 2)

    return {
        "machines": evaluated_machines,
        "production": allocated_runs,
        "quality_checks": cleaned_qc,
        "cost_data": cleaned_costs,
        "summary": {
            "total_units_produced": total_units,
            "total_defect_count": total_defects,
            "factory_defect_rate_pct": factory_defect_rate,
            "total_downtime_minutes": total_downtime,
            "total_allocated_cost": round(total_allocated_cost, 2),
            "total_runs": len(allocated_runs),
            "total_qc_logs": len(cleaned_qc)
        },
        "processed_at": datetime.now(timezone.utc).isoformat()
    }


if __name__ == "__main__":
    from generator.data_generator import generate_live_telemetry_event
    raw = generate_live_telemetry_event()
    result = clean_and_allocate(raw)
    print("Preprocessing Summary:", result["summary"])
