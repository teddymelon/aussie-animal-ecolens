"""
fn-query-file - POST /query/file
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Runs inference on an uploaded query file and returns files with matching tags.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME, INFERENCE_URL, GCP_SA_SECRET_ARN
Status codes: 200, 400
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
