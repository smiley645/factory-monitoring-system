"""
Live Telemetry & Historical Data Generator for Factory Monitoring System (FactoryPulse).
Implements exact machine metadata and defect rates (M03 Vacuum Drying crisis asset).
"""

import uuid
import random
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any, Optional

import config


def generate_machines() -> List[Dict[str, Any]]:
    """
    Returns master equipment dimension list for the 5 factory machines.
    """
    return [dict(machine) for machine in config.MASTER_MACHINES]


def generate_cost_entry(date_str: str, line_id: str) -> Dict[str, Any]:
    """
    Generates daily operating costs for a specific production line.
    """
    material_cost = round(random.uniform(15000.0, 35000.0), 2)
    labor_cost = round(random.uniform(8000.0, 18000.0), 2)
    overhead_cost = round(random.uniform(4000.0, 9000.0), 2)

    return {
        "cost_id": str(uuid.uuid4()),
        "date": date_str,
        "line_id": line_id,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "overhead_cost": overhead_cost
    }


def generate_production_run(
    machine: Dict[str, Any],
    now_dt: datetime,
    shift: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generates a single shift-level production run.
    M03 (Vacuum Drying & Oil Impregnation 1) is programmed with ~10.52% defect rate.
    """
    date_str = now_dt.strftime("%Y-%m-%d")
    selected_shift = shift if shift else random.choice(config.SHIFTS)
    product_code = random.choice(config.PRODUCT_CODES)
    operator_id = f"OP-{random.randint(101, 115)}"

    m_code = machine.get("machine_code", "M01")

    # Shift Downtime Logic
    if m_code == "M04":
        downtime_minutes = random.randint(35, 80)
    elif selected_shift == "Night":
        downtime_minutes = random.randint(25, 55)
    else:
        downtime_minutes = random.randint(5, 25)

    base_units = random.randint(450, 850)
    units_produced = int(base_units * max(0.4, (1.0 - downtime_minutes / 200.0)))

    # Defect Rate Logic
    if m_code == "M03":
        defect_rate = random.uniform(0.09, 0.12)  # ~10.52% average for M03
    elif m_code == "M04":
        defect_rate = random.uniform(0.02, 0.04)
    else:
        defect_rate = random.uniform(0.008, 0.022)

    defect_count = int(units_produced * defect_rate)
    defect_count = max(0, min(defect_count, units_produced))

    production_id = str(uuid.uuid4())

    return {
        "production_id": production_id,
        "timestamp": now_dt.isoformat(),
        "date": date_str,
        "shift": selected_shift,
        "line_id": machine["line_id"],
        "machine_id": machine["machine_id"],
        "machine_code": m_code,
        "machine_name": machine["machine_name"],
        "product_code": product_code,
        "units_produced": units_produced,
        "defect_count": defect_count,
        "downtime_minutes": downtime_minutes,
        "operator_id": operator_id
    }


def generate_quality_checks_for_run(production_run: Dict[str, Any], now_dt: datetime) -> List[Dict[str, Any]]:
    """
    Generates quality control log events linked to defects.
    """
    defect_count = production_run["defect_count"]
    if defect_count <= 0:
        return []

    num_qc_logs = min(defect_count, random.randint(1, 3))
    qc_logs = []

    for _ in range(num_qc_logs):
        log_dt = now_dt + timedelta(minutes=random.randint(1, 60))
        qc_logs.append({
            "check_id": str(uuid.uuid4()),
            "production_id": production_run["production_id"],
            "defect_type": random.choice(config.DEFECT_TYPES),
            "severity": random.choice(config.DEFECT_SEVERITIES),
            "inspector_id": f"QC-{random.randint(201, 210)}",
            "timestamp": log_dt.isoformat(),
            "line_id": production_run["line_id"],
            "machine_id": production_run["machine_id"]
        })

    return qc_logs


def generate_live_telemetry_event(
    date_str: Optional[str] = None,
    shift: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generates single live stream telemetry tick across all 5 machines.
    """
    now_dt = datetime.now(timezone.utc)
    current_date_str = date_str if date_str else now_dt.strftime("%Y-%m-%d")
    machines = generate_machines()

    production_runs = []
    quality_checks = []
    for m in machines:
        run = generate_production_run(m, now_dt, shift=shift)
        production_runs.append(run)
        qc_logs = generate_quality_checks_for_run(run, now_dt)
        quality_checks.extend(qc_logs)

    cost_data = [generate_cost_entry(current_date_str, line_id) for line_id in config.PRODUCTION_LINES]

    return {
        "machines": machines,
        "production": production_runs,
        "quality_checks": quality_checks,
        "cost_data": cost_data,
        "generated_at": now_dt.isoformat()
    }


def generate_batch_telemetry(num_days: int = 7, runs_per_day: int = 3) -> Dict[str, Any]:
    """
    Generates historical multi-day telemetry dataset.
    """
    machines = generate_machines()
    all_production = []
    all_quality_checks = []
    all_costs = []

    base_dt = datetime.now(timezone.utc) - timedelta(days=num_days)

    for day_idx in range(num_days):
        current_dt = base_dt + timedelta(days=day_idx)
        date_str = current_dt.strftime("%Y-%m-%d")

        for line_id in config.PRODUCTION_LINES:
            all_costs.append(generate_cost_entry(date_str, line_id))

        for run_idx in range(runs_per_day):
            shift = config.SHIFTS[run_idx % len(config.SHIFTS)]
            run_dt = current_dt + timedelta(hours=run_idx * 8)
            for m in machines:
                run = generate_production_run(m, run_dt, shift=shift)
                all_production.append(run)
                qc_logs = generate_quality_checks_for_run(run, run_dt)
                all_quality_checks.extend(qc_logs)

    return {
        "machines": machines,
        "production": all_production,
        "quality_checks": all_quality_checks,
        "cost_data": all_costs,
        "generated_at": datetime.now(timezone.utc).isoformat()
    }


if __name__ == "__main__":
    event = generate_live_telemetry_event()
    print(f"Generated Live Event for FactoryPulse.")
