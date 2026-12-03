"""
fn-query-thumbnail - POST /query/thumbnail
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Resolves a thumbnail URL to the full-size file record.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200, 400, 404
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
