"""
AWS Dispatcher Bridge for Factory Monitoring System.
Sends cleaned telemetry payloads to AWS API Gateway or invokes AWS Lambda handler directly.
Supports local mock execution when USE_LOCAL_MOCK is True.
"""

import json
import logging
from typing import Dict, Any

import config
from aws.lambda_function import lambda_handler

logger = logging.getLogger("factory_monitoring")


def send_telemetry_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Dispatches preprocessed telemetry payload to AWS or local mock handler.
    """
    if config.USE_LOCAL_MOCK:
        logger.info("[AWS Bridge] Operating in Local Mock Mode. Invoking serverless lambda_handler directly.")
        response = lambda_handler(payload)
        return response

    # Standard AWS API Gateway dispatch
    try:
        import urllib.request
        api_url = config.API_GATEWAY_URL
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            api_url,
            data=data_bytes,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp_body = resp.read().decode("utf-8")
            return {
                "statusCode": resp.status,
                "body": resp_body
            }
    except Exception as e:
        logger.warning(f"[AWS Bridge] HTTP request to API Gateway failed ({e}). Falling back to local handler.")
        return lambda_handler(payload)
