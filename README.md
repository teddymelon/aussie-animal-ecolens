# Aussie EcoLens

A multi-cloud, serverless wildlife observation platform. Users upload camera-trap images and
videos; an ML pipeline detects and classifies Australian species, and the results become
searchable by species, tag counts, thumbnail or by uploading a query file. Users can subscribe
to email notifications for species they care about.

The whole platform spans **AWS** (API, auth, storage, compute) and **GCP** (ML inference and
frontend hosting), and is provisioned end-to-end with **Terraform**.

> Built as a university team project.
> This repository focuses on the **cloud architecture and infrastructure**, which was my part
> of the project. Code written by teammates has been replaced with interface stubs; see
> [Team & Contributions](#team--contributions).

---

## Architecture

![Aussie EcoLens architecture](docs/architecture.png)

### Upload and inference flow

1. The frontend calls `POST /upload` with the file checksum. The Lambda rejects duplicates
   (`409`), creates a DynamoDB record and returns a **presigned S3 PUT URL**.
2. The browser uploads directly to `s3://<bucket>/original/`, so large files never pass
   through API Gateway or Lambda.
3. The S3 `ObjectCreated` event triggers `fn-thumbnail`, which generates a thumbnail, then
   calls the GCP inference service with a presigned GET URL.
4. Inference returns species counts; the Lambda writes them to DynamoDB and publishes an
   SNS notification to users subscribed to the detected species.
5. The frontend polls `GET /show_process` until the result is ready.

---

## Key Design Decisions

**Cross-cloud authentication without long-lived secrets in code.**
Terraform creates a dedicated GCP service account (`lambda_caller`) whose key is written
straight into AWS Secrets Manager. Lambdas fetch the key at runtime, mint a Google ID token
and call Cloud Run. The inference service is not publicly invokable: only that service
account holds `roles/run.invoker`.

**Least-privilege IAM per function group.**
Instead of one shared Lambda role, there are seven roles scoped by DynamoDB action, S3 key
prefix and SNS action (see [IAM roles](#aws-iam-roles)). For example, only the two
functions that call GCP can read the secret, and SNS publish and subscribe permissions are
split between different roles.

**Authentication at the edge.**
API Gateway uses a Cognito JWT authorizer, so every Lambda receives a validated
`requestContext.authorizer.jwt.claims.sub` and never handles token verification itself.

**Model versioning without rebuilding images.**
Model files live in GCS under versioned paths
(`models/classifier/speciesnet-<version>.pt`). Changing `classifier_version` in
`terraform.tfvars` and running `terraform apply` rolls out a new model revision.

**Staged, modular Terraform.**
The infrastructure is split into three modules that can be applied independently as team
members delivered their parts:

| Module | Contents | Depends on |
|---|---|---|
| `foundation` | GCP APIs, GCS, Artifact Registry, service accounts, Secrets Manager, IAM roles, S3, DynamoDB, SNS, Cognito, API Gateway + JWT authorizer | - |
| `cloudrun` | Inference and frontend Cloud Run services, invoker IAM | Docker images in Artifact Registry |
| `lambda` | Lambda layer (built from `lambda_layer/requirements.txt`), 15 functions, API routes, S3 trigger | `foundation`, `cloudrun` |

**Delivery: single infrastructure owner now, CI/CD as the project grows.**
Team members committed application code to the shared GitLab repository and pushed
container images to Artifact Registry; as infrastructure owner, I pulled the latest code
and deployed through Terraform. For a four-person project this kept feedback fast without
the overhead of a full pipeline.

At larger scale this would move to GitLab CI with Git as the single source of truth:

- **Remote state with locking** (S3 + DynamoDB or GCS) instead of local state, so the
  pipeline and people can't apply concurrently. This is what currently limits deploys
  to one person.
- **Plan on merge request, apply on merge**: `terraform fmt`, `validate` and `plan` run on
  every MR with the plan posted for review; after merge, the saved plan is applied behind
  a manual approval.
- **No long-lived CI credentials**: GitLab OIDC federated into an AWS IAM role and GCP
  Workload Identity Federation.
- **Immutable image tags** (commit SHA instead of `:latest`) so every deployment is
  traceable and can be rolled back.

---

## Scaling Considerations

The current design targets a course-scale MVP. These are the known trade-offs and how I
would address them for production:

| Area | Current | Production direction |
|---|---|---|
| Cross-cloud auth | GCP service account key, stored in Secrets Manager (long-lived) | GCP Workload Identity Federation trusting the Lambda IAM roles directly, so no key exists at all |
| Query performance | Tag queries and duplicate checks use DynamoDB `Scan` | GSIs (e.g. on `checksum`) and a separate tag index table, so queries stay constant-time as data grows |
| Inference pipeline | `fn-thumbnail` calls Cloud Run synchronously from the S3 event (300 s timeout), with no retry path | S3 -> SQS -> Lambda with a dead-letter queue, so failed inferences are retried and traceable |
| Inference cost | `min_instance_count = 1`, 4 vCPU / 8 GiB, always-on CPU to avoid model cold starts during demos | Scale to zero or schedule minimum instances; consider GPU or batch inference based on traffic |
| Build reproducibility | Lambda layer built with `pip install` via `local-exec` during `terraform apply` | Build the layer and images in CI, then pass versioned artifacts to Terraform |
| Environments | Single environment | Separate dev / prod via per-environment state and tfvars |
| Observability | Default CloudWatch and Cloud Run logs | Alarms on Lambda errors, API 5xx and inference latency; structured logs and dashboards |
| API exposure | API Gateway CORS allows `*` | Restrict origins to the frontend domain |

---

## API

All routes except the S3 trigger require `Authorization: Bearer <Cognito ID token>`.

| Method | Path | Function | Description |
|---|---|---|---|
| POST | `/upload` | fn-upload | Presigned upload URL with checksum dedup |
| GET | `/show_process` | fn-show-process | Poll inference status |
| POST | `/query/tags` | fn-query-tags | Files matching species with minimum counts |
| POST | `/query/species` | fn-query-species | Files containing a species |
| POST | `/query/thumbnail` | fn-query-thumbnail | Full-size file from a thumbnail URL |
| POST | `/query/file/init` | fn-query-file-init | Presigned upload URL for a query file |
| POST | `/query/file` | fn-query-file | Run inference on a query file and return matches |
| POST | `/tags/modify` | fn-tags-modify | Add or remove tags |
| DELETE | `/files` | fn-delete | Delete files from S3 and DynamoDB |
| POST | `/notify/subscribe` | fn-notify-subscribe | Subscribe to species notifications |
| POST | `/notify/unsubscribe` | fn-notify-unsubscribe | Unsubscribe |
| GET | `/files` | fn-list-files | List visible files |
| GET | `/files/mine` | fn-list-mine | List the caller's files |
| GET | `/tags` | fn-list-tags | List unique tags |
| POST | `/files/visibility` | fn-set-visibility | Set a file to personal or public |
| S3 event | `original/*` | fn-thumbnail | Thumbnail + inference + notification |

---

## AWS IAM Roles

| Role | Assigned to | DynamoDB | S3 | Other |
|---|---|---|---|---|
| `ecolens-lambda-read-query` | query-tags, query-species, query-thumbnail, list-files, list-mine, list-tags, show-process | GetItem, Scan, Query | GetObject on `original/*`, `thumbnails/*` | - |
| `ecolens-lambda-upload` | upload | PutItem, Scan | PutObject on `original/*` | - |
| `ecolens-lambda-thumbnail` | thumbnail | UpdateItem | GetObject `original/*`, PutObject `thumbnails/*` | SNS Publish, Secrets Manager read |
| `ecolens-lambda-query-file` | query-file-init, query-file | Scan | Get/Put/Delete on `tmp/*`, GetObject `original/*`, `thumbnails/*` | Secrets Manager read |
| `ecolens-lambda-tags-modify` | tags-modify, set-visibility | GetItem, UpdateItem | - | - |
| `ecolens-lambda-notify` | notify-subscribe, notify-unsubscribe | - | - | SNS subscription management |
| `ecolens-lambda-delete` | delete | GetItem, DeleteItem, Scan | DeleteObject on `original/*`, `thumbnails/*` | - |

## Data Model

DynamoDB table `ecolens-files` (on-demand billing, partition key `file_id`):

| Attribute | Type | Description |
|---|---|---|
| `file_id` | String (PK) | UUID |
| `checksum` | String | SHA-256, used for duplicate detection |
| `file_url` / `thumbnail_url` | String | S3 locations |
| `file_type` | String | `image` or `video` |
| `tags` | Map | Species counts, e.g. `{"koala": 2}` |
| `uploaded_at` | String | ISO 8601 |
| `owner` | String | Cognito `sub` |
| `isPersonal` | Boolean | Visible only to the owner when `true` |

S3 layout: `original/` (uploads), `thumbnails/` (generated), `tmp/` (query files, deleted
after inference).

---

## Repository Structure

```
docs/architecture.png               # architecture diagram
terraform/
  main.tf, variables.tf, outputs.tf, versions.tf
  modules/
    foundation/        # shared AWS + GCP resources, IAM, auth, API Gateway
    cloudrun/          # Cloud Run services
    lambda/            # Lambda layer, functions, routes, S3 trigger
lambda_function/<name>/handler.py   # interface stubs (teammates' implementations removed)
lambda_layer/requirements.txt       # shared Python dependencies for all Lambdas
cloudrun_function/
  inference/           # Cloud Run inference service (interface stub + Dockerfile)
  frontend/            # Vite/nginx deployment setup (placeholder app)
```

---

## Deploying

Prerequisites: Terraform, AWS CLI and `gcloud` authenticated, Docker, `pip3` (used to build the Lambda layer).

Create `terraform/terraform.tfvars` (git-ignored):

```hcl
gcp_project_id        = "<your-gcp-project-id>"
cognito_domain_prefix = "<globally-unique-prefix>"
s3_bucket_name        = "<globally-unique-bucket-name>"
api_gateway_url       = ""   # fill in after step 1
frontend_url          = ""   # fill in after step 2
```

Then apply in stages:

```bash
cd terraform
terraform init

# 1. Shared infrastructure
terraform apply -target=module.foundation

# 2. Build and push images, then deploy Cloud Run
docker build -t <region>-docker.pkg.dev/<gcp-project-id>/ecolens/inference:latest ../cloudrun_function/inference
docker build -t <region>-docker.pkg.dev/<gcp-project-id>/ecolens/frontend:latest ../cloudrun_function/frontend
docker push ...   # both images
terraform apply -target=module.cloudrun

# 3. Lambda functions, routes and S3 trigger
terraform apply -target=module.lambda

# Copy frontend_url into terraform.tfvars and re-apply foundation
# to register the Cognito callback URL.
terraform apply -target=module.foundation
```

Because teammates' implementations are stubbed out, a deployment of this repository
provisions the full infrastructure, but the API endpoints return `501 Not Implemented`.

---

## Team & Contributions

| Member | Contribution |
|---|---|
| **Teddy Wu** (me) | Overall architecture; all Terraform (AWS + GCP); API Gateway and Cognito; IAM design; cross-cloud authentication; SNS; S3/DynamoDB design; Lambda layer and deployment pipeline |
| A | ML inference service (Cloud Run), `fn-upload`, `fn-thumbnail`, `fn-show-process` |
| Q | Query and listing Lambdas: `fn-query-*`, `fn-list-*`, `fn-set-visibility` |
| J | React frontend, `fn-tags-modify`, `fn-delete`, `fn-notify-subscribe`, `fn-notify-unsubscribe` |

The implementations by A, Q and J are their own work and are not published
here. Each stub keeps the function's route, environment variables and response contract
so the architecture remains readable.
