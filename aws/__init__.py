"""
AWS Integration package for Factory Monitoring System.
"""
from .send_to_aws import send_telemetry_payload
from .lambda_function import lambda_handler

__all__ = [
    "send_telemetry_payload",
    "lambda_handler"
]
