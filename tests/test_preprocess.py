"""
Unit tests for preprocessing & cost allocation engine.
"""

from preprocessing.preprocess import (
    clean_production_runs,
    calculate_cost_allocation,
    evaluate_machine_health,
    clean_and_allocate
)
from generator.data_generator import generate_live_telemetry_event


def test_clean_production_runs_bounds():
    raw_runs = [
        {
            "production_id": "test-1",
            "units_produced": 100,
            "defect_count": 150,  # Defect count > units_produced (invalid)
            "downtime_minutes": -10,  # Negative downtime (invalid)
        }
    ]
    cleaned = clean_production_runs(raw_runs)
    assert cleaned[0]["units_produced"] == 100
    assert cleaned[0]["defect_count"] == 100  # Clamped to units_produced
    assert cleaned[0]["downtime_minutes"] == 0  # Clamped to non-negative


def test_calculate_cost_allocation():
    runs = [
        {
            "production_id": "p1",
            "date": "2026-08-05",
            "line_id": "Line A",
            "units_produced": 300,
            "defect_count": 5
        },
        {
            "production_id": "p2",
            "date": "2026-08-05",
            "line_id": "Line A",
            "units_produced": 100,
            "defect_count": 2
        }
    ]
    costs = [
        {
            "date": "2026-08-05",
            "line_id": "Line A",
            "material_cost": 3000.0,
            "labor_cost": 1000.0,
            "overhead_cost": 400.0
        }
    ]

    allocated = calculate_cost_allocation(runs, costs)

    # Total units = 400. p1 ratio = 300/400 = 0.75. p2 ratio = 100/400 = 0.25.
    assert allocated[0]["allocation_ratio"] == 0.75
    assert allocated[0]["allocated_material_cost"] == 2250.0
    assert allocated[0]["allocated_labor_cost"] == 750.0
    assert allocated[0]["allocated_overhead_cost"] == 300.0
    assert allocated[0]["allocated_total_cost"] == 3300.0

    assert allocated[1]["allocation_ratio"] == 0.25
    assert allocated[1]["allocated_total_cost"] == 1100.0


def test_evaluate_machine_health():
    machines = [
        {
            "machine_id": 4,
            "machine_name": "Assembly Robot AR-501",
            "line_id": "Line B",
            "install_date": "2023-01-10",
            "last_maintenance_date": "2025-11-15"  # Maintenance > 180 days ago
        }
    ]
    runs = [
        {
            "machine_id": 4,
            "units_produced": 100,
            "defect_count": 10,  # 10% defect rate > 5%
            "downtime_minutes": 40  # Downtime spike > 30 mins
        }
    ]

    evaluated = evaluate_machine_health(machines, runs, current_date="2026-08-05")
    m4 = evaluated[0]
    assert m4["health_status"] == "CRITICAL"
    assert m4["maintenance_overdue"] is True
    assert m4["defect_alert"] is True
    assert m4["downtime_alert"] is True


def test_clean_and_allocate_pipeline():
    raw_payload = generate_live_telemetry_event()
    result = clean_and_allocate(raw_payload)

    assert "summary" in result
    assert result["summary"]["total_units_produced"] > 0
    assert result["summary"]["factory_defect_rate_pct"] >= 0.0
    assert len(result["machines"]) == 5
    assert len(result["production"]) == 5
