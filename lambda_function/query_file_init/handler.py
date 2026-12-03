"""
fn-query-file-init - POST /query/file/init
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Returns a presigned S3 PUT URL for a query file.

Env (injected by Terraform): BUCKET_NAME
Status codes: 200
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
