"""
fn-thumbnail - S3 ObjectCreated on original/
Author: A (teammate). The implementation has been removed from this
public repository; only the interface contract is kept.

Generates a thumbnail, calls the GCP Cloud Run inference service, stores detected tags in DynamoDB and publishes SNS notifications.

Env (injected by Terraform): BUCKET_NAME, TABLE_NAME, INFERENCE_URL, GCP_SA_SECRET_ARN, SNS_TOPIC_ARN
"""


def lambda_handler(event, context):
    raise NotImplementedError("Implementation omitted from this repository.")
