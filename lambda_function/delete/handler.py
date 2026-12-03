"""
fn-delete - DELETE /files
Author: J (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Deletes files from S3 and DynamoDB.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200, 400, 401, 500
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
