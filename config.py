"""
Global Configuration Settings for Factory Monitoring System (FactoryPulse)
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE_PATH = str(LOG_DIR / "app.log")

# AWS & DynamoDB Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DYNAMODB_TABLE_PREFIX = os.getenv("DYNAMODB_TABLE_PREFIX", "Factory")
API_GATEWAY_URL = os.getenv("API_GATEWAY_URL", "https://api.factory-monitoring.internal/v1/telemetry")
USE_LOCAL_MOCK = os.getenv("USE_LOCAL_MOCK", "True").lower() in ("true", "1", "yes")

# Manager Alert Notification Email
MANAGER_EMAIL = os.getenv("MANAGER_EMAIL", "peddiboinaanjan@gmail.com")

# Data Simulation Settings
UPDATE_INTERVAL_SECONDS = 5

# Exact Production Lines Configuration from FactoryPulse
PRODUCTION_LINES = [
    "Power-Transformer-Line",
    "Distribution-Transformer-Line",
    "Switchgear-Line"
]

# Shift Configuration
SHIFTS = ["Morning", "Evening", "Night"]

# Products
PRODUCT_CODES = ["PRD-101", "PRD-202", "PRD-303"]

# Defect Types and Severities
DEFECT_TYPES = ["Dimension Error", "Insulation Fault", "Electrical Fault", "Winding Misalignment"]
DEFECT_SEVERITIES = ["Low", "Medium", "High"]

# Exact Machine Metadata (M01 - M05)
MASTER_MACHINES = [
    {
        "machine_id": 1,
        "machine_code": "M01",
        "machine_name": "Core Winding Station 1",
        "line_id": "Power-Transformer-Line",
        "install_date": "2022-03-15",
        "last_maintenance_date": "2026-05-10"
    },
    {
        "machine_id": 2,
        "machine_code": "M02",
        "machine_name": "Tank Fabrication & Welding 1",
        "line_id": "Power-Transformer-Line",
        "install_date": "2021-11-20",
        "last_maintenance_date": "2026-06-01"
    },
    {
        "machine_id": 3,
        "machine_code": "M03",
        "machine_name": "Vacuum Drying & Oil Impregnation 1",
        "line_id": "Distribution-Transformer-Line",
        "install_date": "2020-08-05",
        "last_maintenance_date": "2025-02-10"  # M03 Crisis Asset (Overdue)
    },
    {
        "machine_id": 4,
        "machine_code": "M04",
        "machine_name": "Vacuum Interrupter Assembly 1",
        "line_id": "Switchgear-Line",
        "install_date": "2023-01-10",
        "last_maintenance_date": "2026-05-15"
    },
    {
        "machine_id": 5,
        "machine_code": "M05",
        "machine_name": "High-Voltage Test Bench 1",
        "line_id": "Switchgear-Line",
        "install_date": "2022-09-01",
        "last_maintenance_date": "2026-07-01"
    }
]
