"""
fn-list-tags - GET /tags
Author: Q (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Lists all unique tag names in the database.

Env (injected by Terraform): TABLE_NAME
Status codes: 200
"""
import json


def lambda_handler(event, context):
    return {
        "statusCode": 501,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"message": "Implementation omitted from this repository."}),
    }
