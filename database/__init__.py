"""
Database storage package for Factory Monitoring System.
"""
from .dynamodb import (
    write_telemetry_batch,
    get_all_machines,
    get_recent_production_runs,
    get_quality_defect_logs,
    get_cost_records,
    get_kpi_summary
)

__all__ = [
    "write_telemetry_batch",
    "get_all_machines",
    "get_recent_production_runs",
    "get_quality_defect_logs",
    "get_cost_records",
    "get_kpi_summary"
]
