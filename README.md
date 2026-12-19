<div align="center">
  <h1>🛡️ DriftGuard AI</h1>
  <p><strong>Self-Healing MLOps & Autonomous Retraining Platform</strong></p>
  
  [![PyPI version](https://badge.fury.io/py/driftguard-ai-sdk.svg)](https://badge.fury.io/py/driftguard-ai-sdk)
</div>

<br />

DriftGuard is a production-grade observability platform that detects **data drift**, **concept drift**, and **model degradation** in real-time, automatically triggering CI/CD retraining loops (like Apache Airflow) to heal your AI pipelines with zero human intervention.

## 🌟 Features

- **Real-Time Telemetry:** Asynchronous, non-blocking telemetry logging that adds zero latency to your inference APIs.
- **Enterprise Dashboard:** A stunning, Vercel-inspired observability dashboard to monitor your entire fleet of models in real-time.
- **Self-Healing Webhooks:** Automatically fire POST payloads to your orchestrator (Airflow, Kubeflow, SageMaker) when SLA thresholds are breached.
- **Multi-Tenant Security:** Securely isolate telemetry data by project using hashed API keys.

---

## 🚀 Quickstart: Bring Your Own Server

You can run the entire DriftGuard platform on your own infrastructure for free using Docker.

### 1. Start the Platform
Clone this repository and spin up the backend and frontend simultaneously using our highly optimized, pre-built Docker Hub images:
```bash
git clone https://github.com/prameesha04/DriftGuard-AI.git
cd DriftGuard-AI
```

The production Compose file requires `POSTGRES_PASSWORD` and
`GRAFANA_ADMIN_PASSWORD` to be supplied by your deployment environment or
secret manager before it starts. Set them in an untracked environment file or
your deployment platform; do not commit them. Optionally set
`DRIFTGUARD_DEFAULT_API_KEY` from a secret manager to seed the default
administrator. If it is unset, startup does not create that account; use the
dashboard registration flow instead.

```bash
docker compose -f infra/docker-compose.prod.yml up -d
```

Your dashboard is now live at **http://localhost:3000**! Go create your first API key.

### Local development configuration

`infra/docker-compose.yml` is for local development only and also requires
`POSTGRES_PASSWORD` and `GRAFANA_ADMIN_PASSWORD`. Copy `.env.example` to an
untracked `.env` file and provide local-only values there. The template does
not include default passwords or AWS access keys. Do not use development
credentials in production.

### 2. Install the SDK
Install the lightweight Python SDK into your inference environment:
```bash
pip install driftguard-ai-sdk
```

### 3. Wrap your Model
Import the SDK and initialize it in your FastAPI/Flask app:

```python
from fastapi import FastAPI
from driftguard import DriftGuard

# 1. Initialize DriftGuard
dg = DriftGuard(
    model_id="fraud-detector-v1",
    api_key="dg-your-secret-key",
    drift_threshold=0.15,
    expected_features=["amount", "location_score", "velocity"]
)

app = FastAPI()

@app.post("/predict")
def predict(features: list[float]):
    prediction = model.predict([features])
    
    # 2. Log telemetry asynchronously (Non-blocking)
    dg.log_prediction(
        features=features,
        prediction=prediction
    )
    
    return {"fraud_probability": prediction}
```

---

## 🏗 Architecture

```text
                     +---------------------------------------+
                     |          Client Application           |
                     +-------------------+-------------------+
                                         |
                                (Predict Telemetry)
                                         v
                     +-------------------+-------------------+
                     |          DriftGuard SDK               |
                     |  - Wrapper pattern intercept          |
                     |  - River ADWIN concept drift checks   |
                     +-------------------+-------------------+
                                         |
                                 (HTTP Telemetry)
                                         v
                     +-------------------+-------------------+
                     |       DriftGuard FastAPI Core API     | <---+ NextJS Dashboard (:3000)
                     |       - /register, /predict, /drift   | <---+ Grafana (:3001)
                     |       - Prom metrics /metrics (:8000) |
                     +-------------------+-------------------+
                                         |
                        (SLA Drift Breach Trigger)
                                         v
                     +-------------------+-------------------+
                     |      Prefect Orchestration Server     |
                     |      - drift_detection_flow (:4200)   |
                     +-------------------+-------------------+
                                         |
                                 (Runs steps)
                                         v
                     +-------------------+-------------------+
                     |      ZenML Step Training Pipelines    |
                     |  - Step 1: Great Expectations Validate|
                     |  - Step 2: Feast Feature Store Check  |
                     |  - Step 3: Train & Track (MLflow/W&B) |
                     |  - Step 4: Validate (>1% boost check) |
                     |  - Step 5: Canary Progressive Deploy  |
                     |  - Step 6: Immutable JSON Ledger & PDF|
                     +-------------------+-------------------+
                                         |
                            (Progressive Split Promotes)
                                         v
                     +-------------------+-------------------+
                     |       BentoML & Ray Serve Fleet       |
                     |       - canary_router: 10%->100%      |
                     |       - SLA Monitoring & Rollbacks    |
                     +---------------------------------------+
```

DriftGuard is composed of three main components:
1. **The Python SDK (`driftguard/`)**: A lightweight client that intercepts inferences and streams telemetry.
2. **The FastAPI Engine (`main.py`)**: A high-concurrency event processor backed by PostgreSQL for state management.
3. **The Obsidian Dashboard (`dashboard/`)**: A Next.js (React) front-end providing a breathtaking developer experience.

### Amazon S3 drift reports

```text
SDK ADWIN telemetry ─┐
                     ├─> DriftGuard detection/reporting ─> S3 JSON report ─┐
Evidently monitor ───┘                                                     ├─> SNS email alert
                                                                          └─ (includes S3 URI when upload succeeds)
```

When the API records a detected SDK/ADWIN drift event, DriftGuard uploads a JSON
report to `reports/<model-id>/` in S3. Reports use unique UTC timestamped object
names and include the model ID/version, the measured drift score and detector
metrics, detection status and time, and available retraining metadata. The
sliding-window Evidently monitor also uploads genuine results when it has a
configured reference dataset and real metric output; it skips synthetic
baselines and mock/parser-fallback metrics rather than presenting them as
production detections. S3 upload errors are logged and do not interrupt drift
detection or alerting.

Configure storage with environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| `DRIFTGUARD_S3_BUCKET` | `driftguard-ai-model-storage` | Destination bucket |
| `DRIFTGUARD_AWS_REGION` | `ap-south-1` | AWS region (falls back to `AWS_REGION`) |
| `DRIFTGUARD_AWS_PROFILE` | unset | Optional local AWS CLI profile (falls back to `AWS_PROFILE`) |

For the local `driftguard` CLI profile in PowerShell:

```powershell
$env:DRIFTGUARD_AWS_PROFILE = "driftguard"
```

Leave the profile unset in deployments that use IAM roles.

With no profile configured, Boto3 uses its standard credential provider chain,
including environment/ shared configuration credentials and IAM roles. Do not
put AWS access keys in DriftGuard configuration; grant the running identity the
minimum required `s3:PutObject` permission on the reports prefix.

Boto3 is included in the root requirements and SDK dependencies. Test the
integration without AWS access:

```bash
pytest tests/test_s3_storage.py tests/test_telemetry_s3.py
```

An opt-in live AWS test is available separately. It writes one explicitly
synthetic integration-test object to the configured bucket and does not delete
it. Set `DRIFTGUARD_RUN_S3_INTEGRATION_TESTS=1` only when you intend to create
that object and have the AWS profile/IAM permissions configured:

```bash
DRIFTGUARD_RUN_S3_INTEGRATION_TESTS=1 pytest tests/integration/test_s3_storage_integration.py
```

### Amazon SNS drift alerts

When the SDK/ADWIN telemetry endpoint or the sliding-window monitor confirms
drift, DriftGuard uploads the report to S3 and then publishes an SNS message.
The email uses the subject **DriftGuard AI - Model Drift Detected** and contains
the model ID/version, measured score, configured threshold, UTC detection time,
drift status, retraining information, and S3 URI when the upload succeeded.
SNS is disabled when `DRIFTGUARD_SNS_TOPIC_ARN` is unset. SNS and S3 failures
are logged without failing detection; an SNS notification is still attempted
if the report could not be uploaded.

| Variable | Default | Description |
| --- | --- | --- |
| `DRIFTGUARD_SNS_TOPIC_ARN` | unset | SNS topic to publish alerts to |
| `DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS` | `900` | Minimum time between alerts per model |
| `DRIFTGUARD_AWS_REGION` | `ap-south-1` | AWS region shared by S3 and SNS |
| `DRIFTGUARD_AWS_PROFILE` | unset | Optional local CLI profile; otherwise Boto3 uses its credential provider chain |

Cooldown/deduplication state is held in process memory and is applied only
after a successful publish. It prevents repeated alerts per model within one
process; separate application workers have independent cooldown state. For
multi-worker deployments, use one alerting worker or add a shared deduplication
store before scaling notification delivery.

Automated SNS tests use mocked Boto3 calls and never send email:

```powershell
python -m pytest -q tests/test_sns_notifications.py tests/test_drift_notifications.py tests/test_telemetry_s3.py
```

The opt-in end-to-end test uses synthetic controlled inputs, writes one S3
report, and sends one real SNS message to the topic's confirmed subscribers.
Run it only when that email is intentional; the test prints the S3 URI for
cleanup:

```powershell
$env:DRIFTGUARD_AWS_PROFILE = "driftguard"
$env:DRIFTGUARD_AWS_REGION = "ap-south-1"
$env:DRIFTGUARD_S3_BUCKET = "driftguard-ai-model-storage"
$env:DRIFTGUARD_SNS_TOPIC_ARN = "arn:aws:sns:ap-south-1:<AWS_ACCOUNT_ID>:<TOPIC_NAME>"
$env:DRIFTGUARD_RUN_SNS_E2E_TESTS = "1"
python -m pytest -q -s tests/integration/test_sns_drift_pipeline.py
```

The application and SNS test do not create topics, subscriptions, or other AWS
resources. The end-to-end test leaves its S3 report in place; remove only the
printed object if cleanup is desired:

```powershell
aws s3 rm "s3://driftguard-ai-model-storage/<printed-report-key>" --profile driftguard --region ap-south-1
```

Do not delete the configured SNS topic or its confirmed subscriptions as test
cleanup; they are existing shared resources.

## 🤝 Contributing
We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details on how to set up your local development environment.

## Project origin and licensing

The reference project is [Yugenjr/DriftGuard-AI-Sdk](https://github.com/Yugenjr/DriftGuard-AI-Sdk).
No applicable license file was identified for this repository or the reference
project during the security review. This repository does not claim MIT or any
other license. Confirm permission and applicable attribution requirements with
the upstream maintainer before redistributing reused code.
