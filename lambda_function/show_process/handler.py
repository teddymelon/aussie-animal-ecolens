"""
fn-show-process - GET /show_process
Author: A (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Returns the inference status of an uploaded file.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200 (ready), 202 (processing), 400
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
