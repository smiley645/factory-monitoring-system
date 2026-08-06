"""
Unit tests for data generator module.
"""

from generator.data_generator import (
    generate_machines,
    generate_cost_entry,
    generate_production_run,
    generate_live_telemetry_event,
    generate_batch_telemetry
)
from datetime import datetime, timezone


def test_generate_machines():
    machines = generate_machines()
    assert len(machines) == 5
    assert machines[0]["machine_name"] == "Core Winding Station 1"
    assert machines[0]["line_id"] == "Power-Transformer-Line"
    assert machines[3]["machine_id"] == 4


def test_generate_cost_entry():
    cost = generate_cost_entry("2026-08-05", "Power-Transformer-Line")
    assert cost["date"] == "2026-08-05"
    assert cost["line_id"] == "Power-Transformer-Line"
    assert cost["material_cost"] > 0
    assert cost["labor_cost"] > 0
    assert cost["overhead_cost"] > 0


def test_generate_production_run():
    machine = {"machine_id": 1, "machine_code": "M01", "machine_name": "Core Winding Station 1", "line_id": "Power-Transformer-Line"}
    now_dt = datetime.now(timezone.utc)
    run = generate_production_run(machine, now_dt, shift="Morning")

    assert run["machine_id"] == 1
    assert run["line_id"] == "Power-Transformer-Line"
    assert run["shift"] == "Morning"
    assert run["units_produced"] >= 0
    assert 0 <= run["defect_count"] <= run["units_produced"]


def test_generate_live_telemetry_event():
    event = generate_live_telemetry_event()
    assert "machines" in event
    assert "production" in event
    assert "quality_checks" in event
    assert "cost_data" in event
    assert len(event["machines"]) == 5
    assert len(event["production"]) == 5
    assert len(event["cost_data"]) == 3


def test_generate_batch_telemetry():
    batch = generate_batch_telemetry(num_days=2, runs_per_day=3)
    # 2 days * 3 shifts/runs per day * 5 machines = 30 runs
    assert len(batch["production"]) == 30
    # 2 days * 3 lines = 6 cost records
    assert len(batch["cost_data"]) == 6
