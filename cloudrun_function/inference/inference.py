"""
GCP Cloud Run inference service - POST /predict, GET /healthz
Author: A (teammate). The ML implementation (MegaDetector v5a + fine-tuned
SpeciesNet, 46 Australian species) has been removed from this public
repository; only the HTTP interface is kept.

POST /predict
  Request:  {"file_url": "<S3 presigned GET URL>", "file_type": "image" | "video"}
  Response 200: {"tags": {"<species>": <count>}, "file_type", "model_versions",
                 "frames_processed", "processing_time_ms"}
  Response 400 / 500: {"error": "..."}

Env (set by Terraform): MODEL_BUCKET, DETECTOR_VERSION, CLASSIFIER_VERSION
Auth: Cloud Run IAM (--no-allow-unauthenticated); callers send a Google ID token.
"""

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({"status": "ok"}), 200


@app.route("/predict", methods=["POST"])
def predict():
    return jsonify({"error": "Implementation omitted from this repository."}), 501
