"""
fn-list-files - GET /files
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Lists all visible files with presigned URLs.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
