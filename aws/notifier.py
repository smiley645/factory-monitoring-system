"""
Automated Email & AWS SNS Alert Dispatcher for Factory Monitoring System.
Dispatches critical email notifications to plant managers when machine assets fail.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Any, Optional

import config


def build_critical_alert_email(machine_info: Dict[str, Any]) -> Dict[str, str]:
    """
    Constructs a structured email subject and body for a critical machine alert.
    """
    machine_code = machine_info.get("machine_code", "UNKNOWN")
    machine_name = machine_info.get("machine_name", "Unknown Asset")
    line_id = machine_info.get("line_id", "General Line")
    alerts = machine_info.get("active_alerts", [])
    alerts_str = "\n  • ".join(alerts) if alerts else "Unspecified operational anomaly"

    subject = f"🚨 [CRITICAL FACTORY ALERT] {machine_code} Halted on {line_id}"

    body = f"""====================================================================
🏭 FACTORY MONITORING SYSTEM — AUTOMATED EMERGENCY ALERT DISPATCH
====================================================================

ATTENTION PLANT MANAGER ({config.MANAGER_EMAIL}),

A machine asset has triggered a CRITICAL operational alert status.

--------------------------------------------------------------------
📌 ASSET DETAILS:
  • Machine Code: {machine_code}
  • Asset Name:   {machine_name}
  • Line ID:      {line_id}
  • Status:       CRITICAL 🔴
--------------------------------------------------------------------
🚨 ACTIVE DIAGNOSTIC ALERTS:
  • {alerts_str}
--------------------------------------------------------------------

🔧 RECOMMENDED MAINTENANCE ACTION:
  1. Immediately dispatch shift maintenance engineers to station {machine_code}.
  2. Inspect primary drive components, oil seals, and calibration sensors.
  3. Log incident response in the Factory Intelligence Command Center.

--------------------------------------------------------------------
Automated Alert System — AWS Lambda & DynamoDB Engine
===================================================================="""

    return {"subject": subject, "body": body}


def send_email_alert(
    machine_info: Dict[str, Any],
    to_email: Optional[str] = None,
    smtp_server: Optional[str] = None,
    smtp_port: int = 587,
    sender_email: Optional[str] = None,
    sender_password: Optional[str] = None
) -> Dict[str, Any]:
    """
    Dispatches critical email alert to target manager email.
    """
    to_email = to_email or config.MANAGER_EMAIL
    email_content = build_critical_alert_email(machine_info)
    subject = email_content["subject"]
    body = email_content["body"]

    # Check environment variables or config for live SMTP credentials
    smtp_server = smtp_server or os.getenv("SMTP_SERVER")
    sender_email = sender_email or os.getenv("SENDER_EMAIL")
    sender_password = sender_password or os.getenv("SENDER_PASSWORD")

    if smtp_server and sender_email and sender_password:
        try:
            msg = MIMEMultipart()
            msg["From"] = sender_email
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, to_email, msg.as_string())

            return {
                "status": "SENT",
                "mode": "LIVE_SMTP",
                "to": to_email,
                "subject": subject,
                "body": body
            }
        except Exception as e:
            return {
                "status": "FAILED",
                "error": str(e),
                "mode": "SMTP_ERROR",
                "to": to_email,
                "subject": subject,
                "body": body
            }

    # Simulation / Mock Mode when running without live SMTP credentials
    return {
        "status": "DISPATCHED_MOCK",
        "mode": "SIMULATION",
        "to": to_email,
        "subject": subject,
        "body": body
    }
