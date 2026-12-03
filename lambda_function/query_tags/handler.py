"""
fn-query-tags - POST /query/tags
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Finds files matching species tags with minimum counts (AND query).

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME
Status codes: 200, 400
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
