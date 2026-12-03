"""
fn-notify-subscribe - POST /notify/subscribe
Author: J (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Subscribes an email to species notifications (SNS).

Env (injected by Terraform): SNS_TOPIC_ARN
Status codes: 200, 400, 500
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
