"""
AWS Lambda Serverless Handler for Factory Monitoring System.
Ingests cleaned, cost-allocated telemetry payloads and persists them into DynamoDB tables.
"""

import json
import logging
from typing import Dict, Any

from database.dynamodb import write_telemetry_batch

logger = logging.getLogger("factory_monitoring_lambda")
logger.setLevel(logging.INFO)


def lambda_handler(event: Dict[str, Any], context: Any = None) -> Dict[str, Any]:
    """
    AWS Lambda handler function. Receives API Gateway request or direct payload.
    """
    try:
        # Parse payload body if received via API Gateway HTTP event
        if "body" in event:
            if isinstance(event["body"], str):
                payload = json.loads(event["body"])
            else:
                payload = event["body"]
        else:
            payload = event

        if not payload:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Empty payload received"})
            }

        # Persist telemetry batch to DynamoDB storage engine
        write_result = write_telemetry_batch(payload)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "message": "Telemetry successfully ingested to DynamoDB",
                "written_counts": write_result,
                "status": "SUCCESS"
            })
        }

    except Exception as e:
        logger.error(f"Error processing telemetry in Lambda: {str(e)}", exc_info=True)
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "error": "Internal Server Error",
                "details": str(e)
            })
        }
