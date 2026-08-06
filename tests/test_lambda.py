"""
Unit tests for AWS Lambda function handler and API Gateway dispatcher bridge.
"""

import json
from aws.lambda_function import lambda_handler
from aws.send_to_aws import send_telemetry_payload
from generator.data_generator import generate_live_telemetry_event
from preprocessing.preprocess import clean_and_allocate


def test_lambda_handler_direct_event():
    raw_payload = generate_live_telemetry_event()
    processed_payload = clean_and_allocate(raw_payload)

    response = lambda_handler(processed_payload)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == "SUCCESS"
    assert body["written_counts"]["machines"] == 5
    assert body["written_counts"]["production"] == 5


def test_lambda_handler_api_gateway_event():
    raw_payload = generate_live_telemetry_event()
    processed_payload = clean_and_allocate(raw_payload)

    event = {
        "body": json.dumps(processed_payload)
    }

    response = lambda_handler(event)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == "SUCCESS"


def test_send_telemetry_payload_local_mock():
    raw_payload = generate_live_telemetry_event()
    processed_payload = clean_and_allocate(raw_payload)

    response = send_telemetry_payload(processed_payload)

    assert response["statusCode"] == 200
