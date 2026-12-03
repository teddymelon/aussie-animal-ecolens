# Inference Service (GCP Cloud Run)

The ML inference service was developed by **A** (teammate). Its implementation has
been removed from this public repository; `inference.py` keeps only the HTTP interface.

Original pipeline:

1. **MegaDetector v5a** - detects animals and returns bounding boxes
2. **SpeciesNet (fine-tuned)** - classifies each crop into one of 46 Australian species

## API

`POST /predict` (Google ID token required, validated by Cloud Run IAM)

```json
{ "file_url": "<S3 presigned GET URL>", "file_type": "image" }
```

Response `200`:

```json
{
  "tags": {"common wombat": 2, "eastern grey kangaroo": 1},
  "file_type": "image",
  "model_versions": {"detector": "v1", "classifier": "v3"},
  "frames_processed": 1,
  "processing_time_ms": 4200
}
```

`GET /healthz` returns `{"status": "ok"}`.

## Deployment (Terraform-managed)

| Variable | Description |
|---|---|
| `MODEL_BUCKET` | GCS bucket holding the `.pt` model files |
| `DETECTOR_VERSION` | Blob path `models/detector/mdv5a-<version>.pt` |
| `CLASSIFIER_VERSION` | Blob path `models/classifier/speciesnet-<version>.pt` |

Cloud Run settings (see `terraform/modules/cloudrun`): 4 vCPU, 8 GiB, always-on CPU,
1-5 instances, timeout 300 s, invoker restricted to the Lambda caller service account. Models are versioned in GCS, so a new model can be
rolled out by changing `CLASSIFIER_VERSION` without rebuilding the image.
