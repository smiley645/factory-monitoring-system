"""
Unit tests for Automated Email Alert Dispatcher (aws/notifier.py).
"""

import pytest
from aws.notifier import build_critical_alert_email, send_email_alert


def test_build_critical_alert_email():
    machine_info = {
        "machine_code": "M03",
        "machine_name": "Vacuum Drying & Oil Impregnation 1",
        "line_id": "Distribution-Transformer-Line",
        "health_status": "CRITICAL",
        "active_alerts": [
            "Maintenance Overdue (541 days since service)",
            "High Defect Rate (10.5% > 5.0%)",
            "Downtime Spike (55 mins > 30 mins)"
        ]
    }

    email_content = build_critical_alert_email(machine_info)
    assert "🚨 [CRITICAL FACTORY ALERT] M03 Halted on Distribution-Transformer-Line" in email_content["subject"]
    assert "Vacuum Drying & Oil Impregnation 1" in email_content["body"]
    assert "Maintenance Overdue (541 days since service)" in email_content["body"]
    assert "High Defect Rate" in email_content["body"]
    assert "Downtime Spike" in email_content["body"]


def test_send_email_alert_mock_mode():
    machine_info = {
        "machine_code": "M01",
        "machine_name": "Core Winding Station 1",
        "line_id": "Power-Transformer-Line",
        "health_status": "CRITICAL",
        "active_alerts": ["Downtime Spike (45 mins > 30 mins)"]
    }

    result = send_email_alert(machine_info, to_email="manager@factory.com")
    assert result["status"] == "DISPATCHED_MOCK"
    assert result["to"] == "manager@factory.com"
    assert "M01 Halted" in result["subject"]
