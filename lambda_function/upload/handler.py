"""
fn-upload - POST /upload
Author: A (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Checks the file checksum for duplicates, creates a DynamoDB record and returns a presigned S3 PUT URL.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200, 400, 401, 409
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
