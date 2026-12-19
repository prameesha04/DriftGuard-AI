<div align="center">

# 🛡️ DriftGuard AI

### Intelligent MLOps Monitoring & AWS-Powered Drift Detection

**Detect Drift. Protect Model Performance. Enable Reliable AI.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-232F3E?style=for-the-badge&logo=amazonwebservices&logoColor=white)
![Amazon S3](https://img.shields.io/badge/Amazon_S3-569A31?style=for-the-badge&logo=amazons3&logoColor=white)
![Amazon SNS](https://img.shields.io/badge/Amazon_SNS-E7157B?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

**AWS Winter Hacks 2026**

</div>

---

## 📌 Project Overview

DriftGuard AI is an intelligent Machine Learning Operations (MLOps) platform designed to continuously monitor machine learning models, detect changes in data distributions, identify model degradation, and provide actionable insights through a centralized observability dashboard.

By integrating **Amazon S3, Amazon SNS, and AWS IAM**, DriftGuard AI extends model monitoring with cloud-based drift report storage and automated notifications, enabling developers and organizations to respond proactively to changing model behavior.

The platform combines lightweight SDK-based telemetry, intelligent drift detection, model lifecycle management, and AWS-powered alerting into a unified monitoring ecosystem.

---

## 🎯 Problem Statement

Machine learning models are typically trained on historical datasets. However, real-world data distributions continuously evolve due to changing customer behavior, seasonal demand, environmental conditions, and market dynamics.

These changes can lead to:

- Data and concept drift.
- Reduced model reliability.
- Inaccurate predictions.
- Delayed identification of model degradation.
- Increased operational and business risks.
- Expensive manual monitoring and maintenance.

Traditional monitoring systems often focus on infrastructure availability rather than the reliability of machine learning predictions.

DriftGuard AI addresses this challenge by continuously monitoring model behavior and providing automated, cloud-powered drift reporting and alerting.

---

## 💡 Our Solution

DriftGuard AI provides an end-to-end monitoring workflow that connects machine learning models with an intelligent observability platform.

1. Integrate a machine learning model using the DriftGuard Python SDK.
2. Collect prediction telemetry asynchronously.
3. Analyze incoming data using drift detection algorithms.
4. Monitor model health through an interactive dashboard.
5. Identify drift when configured thresholds are exceeded.
6. Automatically store structured drift reports in Amazon S3.
7. Publish drift notifications through Amazon SNS.
8. Support investigation, retraining orchestration, and model rollback where configured.

This approach enables developers to move from reactive troubleshooting toward proactive machine learning monitoring.

---

## 🌟 Key Features

| Feature | Description |
|---|---|
| Intelligent Drift Detection | Detect changes in model input distributions using drift detection algorithms. |
| Asynchronous Telemetry | Collect prediction data through background telemetry processing. |
| Centralized Dashboard | Monitor registered models, drift scores, model versions, and health status. |
| AWS S3 Integration | Automatically store structured JSON drift reports in cloud storage. |
| Amazon SNS Integration | Deliver automated email notifications when drift is detected. |
| Model Health Monitoring | Identify transitions between healthy and degraded model states. |
| Secure Authentication | Protect model telemetry and dashboard operations using API-key authentication. |
| Multi-Tenant Architecture | Organize monitoring data across projects and models. |
| Retraining Webhooks | Support integration with external retraining orchestrators. |
| Model Version Management | Track model versions and support rollback workflows. |
| Notification Cooldown | Reduce repeated alerts using configurable per-model cooldowns. |
| Fault-Tolerant Reporting | Handle cloud reporting failures without interrupting drift detection. |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["Machine Learning Model"] --> B["DriftGuard Python SDK"]
    B --> C["Asynchronous Telemetry"]
    C --> D["FastAPI Backend"]

    D --> E["Drift Detection Engine"]
    D <--> F["Metadata Database"]
    D <--> G["Next.js Monitoring Dashboard"]

    E --> H{"Drift Threshold Exceeded?"}

    H -->|No| I["Continue Monitoring"]
    H -->|Yes| J["Generate Drift Event"]

    I --> D
    J --> K["Update Model Health"]
    K --> G

    J --> L["AWS S3 Report Storage"]
    L --> M["Amazon SNS"]
    M --> N["Automated Email Notification"]

    J -.-> O["Optional Retraining Webhook"]
    O -.-> P["External ML Orchestration"]

    Q["AWS IAM"] -.-> L
    Q -.-> M

    style L fill:#569A31,color:#ffffff
    style M fill:#E7157B,color:#ffffff
    style Q fill:#DD344C,color:#ffffff
    style D fill:#009688,color:#ffffff
    style G fill:#2563EB,color:#ffffff
    style J fill:#F59E0B,color:#ffffff
```

### Core Components

**1. DriftGuard Python SDK**

A lightweight integration layer that captures model predictions, feature data, and drift telemetry from machine learning applications.

**2. FastAPI Backend**

Processes authenticated telemetry, manages model metadata, coordinates drift reporting, and exposes APIs for dashboard operations.

**3. Drift Detection Engine**

Analyzes incoming feature distributions and model behavior using River ADWIN and supported Evidently monitoring workflows.

**4. Monitoring Dashboard**

A Next.js-based interface for visualizing model health, drift history, registered models, and lifecycle information.

**5. AWS Cloud Integration**

Amazon S3 provides persistent drift report storage, while Amazon SNS delivers automated notifications. AWS IAM controls access to cloud resources.

**6. Model Lifecycle Management**

Supports configurable retraining webhooks, model version tracking, and rollback workflows through the existing MLOps infrastructure.

---

## ☁️ AWS Cloud Integration

AWS integration is a key enhancement of DriftGuard AI, transforming local model monitoring into a cloud-connected observability workflow.

### 🪣 Amazon S3 — Intelligent Drift Report Storage

Whenever a supported detection workflow confirms model drift, DriftGuard AI generates and uploads a structured JSON report to Amazon S3.

Each report contains:

- Model ID and version.
- Detected drift score.
- Configured drift threshold.
- UTC detection timestamp.
- Feature-level drift scores when available.
- Drift detection status.
- Detection source.
- Available retraining metadata.

Reports are organized using unique timestamped object keys.

```text
S3 Bucket
│
├── datasets/
├── models/
└── reports/
    └── model-id/
        └── timestamp_unique-id.json
```

Benefits include:

- Persistent cloud-based report storage.
- Historical drift analysis.
- Traceable monitoring events.
- Centralized access to diagnostic reports.
- Improved auditability.

### 🔔 Amazon SNS — Automated Drift Notifications

Amazon Simple Notification Service delivers automated email notifications when a model exceeds its configured drift threshold.

The notification includes:

- Affected model ID.
- Model version.
- Detected drift score.
- Configured threshold.
- Detection timestamp.
- Current drift status.
- Available retraining information.
- S3 report URI when the upload succeeds.

**Notification subject:**

```text
DriftGuard AI - Model Drift Detected
```

The alerting workflow uses a configurable cooldown to reduce duplicate notifications.

The default cooldown is 900 seconds, or 15 minutes, per model within an application process.

### 🔐 AWS IAM — Secure Cloud Access

AWS Identity and Access Management controls access to the configured S3 bucket and SNS topic.

The integration follows the principle of least privilege:

| AWS Service | Required Runtime Permission |
|---|---|
| Amazon S3 | `s3:PutObject` on the configured reports prefix |
| Amazon SNS | `sns:Publish` on the configured topic |

Additional read permissions may be granted separately for authorized report verification.

AWS credentials are managed through the standard Boto3 credential provider chain, local AWS CLI profiles, or IAM roles.

Credentials must never be hardcoded or committed to GitHub.

### AWS Integration Workflow

```mermaid
sequenceDiagram
    participant ML as ML Model
    participant SDK as DriftGuard SDK
    participant API as FastAPI Backend
    participant S3 as Amazon S3
    participant SNS as Amazon SNS
    participant User as Developer

    ML->>SDK: Prediction and feature telemetry
    SDK->>API: Authenticated telemetry
    API->>API: Evaluate drift threshold

    alt Drift detected
        API->>S3: Upload JSON drift report
        S3-->>API: Report URI
        API->>SNS: Publish drift notification
        SNS-->>User: Automated email alert
    else No drift
        API->>API: Continue monitoring
    end
```

If an S3 upload fails, the system logs the failure and still attempts SNS notification. Cloud integration failures do not interrupt the core drift detection workflow.

---

## 📊 Live Demonstration & Results

DriftGuard AI was validated through a controlled end-to-end demonstration using a Logistic Regression model trained on synthetic data.

The demonstration introduced a deliberate feature-distribution shift to verify that the monitoring system could detect drift and trigger the integrated AWS workflow.

### Verified Results

| Evaluation Metric | Result |
|---|---|
| Machine Learning Model | Logistic Regression |
| Validation Accuracy | 91.88% |
| Configured Drift Threshold | 0.90 |
| Detected Drift Score | 0.935554 |
| Telemetry Records Transmitted | 9 |
| Failed Telemetry Records | 0 |
| Initial Model Status | Healthy |
| Final Model Status | Degraded |
| Amazon S3 Report Upload | Successful |
| Amazon SNS Email Delivery | Successful |

### Model Health Transition

```mermaid
flowchart LR
    A["Healthy Model"] --> B["Feature Distribution Shift"]
    B --> C["Drift Score: 0.935554"]
    C --> D["Threshold: 0.90 Exceeded"]
    D --> E["Degraded Model"]
    E --> F["S3 Report"]
    E --> G["SNS Email Alert"]

    style A fill:#16A34A,color:#ffffff
    style E fill:#DC2626,color:#ffffff
    style F fill:#569A31,color:#ffffff
    style G fill:#E7157B,color:#ffffff
```

### Example Drift Report

```json
{
  "report_type": "drift_detection",
  "model_id": "aws-winter-synthetic-demo",
  "model_version": "1.0.0",
  "source": "sdk_adwin_telemetry",
  "drift_score": 0.935554,
  "threshold": 0.9,
  "drift_detected": true,
  "drift_status": "detected",
  "retraining_status": "not_requested_by_telemetry_endpoint",
  "webhook_configured": false
}
```

The JSON above is a simplified illustration of the verified report, with a generalized model identifier.

The live demonstration confirmed the complete monitoring, detection, reporting, and notification workflow using real AWS S3 and SNS services.

These results represent a controlled synthetic-data experiment, not a production workload. The reported accuracy is the model's validation accuracy, not its measured accuracy after drift. Automatic retraining was not enabled during this demonstration.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | Next.js, React, Tailwind CSS, Recharts |
| Backend | Python, FastAPI, Uvicorn |
| Machine Learning | Scikit-learn, NumPy, Pandas |
| Drift Detection | River ADWIN, Evidently |
| Database | SQLite, PostgreSQL |
| Cloud Services | Amazon S3, Amazon SNS, AWS IAM |
| AWS Integration | Boto3, AWS CLI |
| Monitoring | Prometheus, Grafana |
| ML Orchestration | Prefect, ZenML |
| Experiment Tracking | MLflow, Weights & Biases |
| Model Serving Components | BentoML, Ray Serve |
| Feature Management | Feast |
| Infrastructure | Docker, Docker Compose |
| Testing | Pytest, Dashboard Smoke Tests |
| Version Control | Git, GitHub |

The repository contains additional MLOps infrastructure components beyond the AWS monitoring workflow demonstrated during the hackathon.

---

## 📂 Project Structure

```text
DriftGuard-AI/
│
├── dashboard/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   ├── pages/
│   ├── styles/
│   └── tests/
│
├── driftguard/
│   ├── tracker.py
│   ├── config.py
│   ├── s3_storage.py
│   ├── sns_notifications.py
│   └── drift_notifications.py
│
├── monitoring/
│   └── drift_monitor.py
│
├── routers/
│   └── telemetry.py
│
├── examples/
│   ├── basic.py
│   └── aws_live_demo.py
│
├── tests/
│   ├── integration/
│   ├── test_s3_storage.py
│   ├── test_sns_notifications.py
│   ├── test_drift_notifications.py
│   └── test_telemetry_s3.py
│
├── pipeline/
├── governance/
├── serving/
├── validation/
├── feature_repo/
├── infra/
├── docs/
├── main.py
├── aws_s3_test.py
├── requirements.txt
├── setup.py
├── Dockerfile
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python
- Node.js compatible with the installed Next.js version
- npm
- Git
- AWS CLI
- AWS account for optional cloud integration
- Docker for optional containerized deployment

### Step 1 — Clone the Repository

```bash
git clone https://github.com/prameesha04/DriftGuard-AI.git

cd DriftGuard-AI
```

### Step 2 — Install Python Dependencies

```bash
python -m pip install -r requirements.txt
```

Install the local SDK:

```bash
python -m pip install -e .
```

### Step 3 — Configure AWS Resources

For cloud-enabled monitoring:

1. Create a private Amazon S3 bucket.
2. Create an Amazon SNS Standard topic.
3. Create an email subscription for the SNS topic.
4. Confirm the email subscription.
5. Configure an IAM identity with the required permissions.
6. Configure the AWS CLI profile.

```bash
aws configure --profile driftguard
```

Verify authorized S3 access:

```bash
aws s3 ls --profile driftguard
```

Do not publish AWS access keys or secret access keys.

### Step 4 — Configure Environment Variables

The following example uses Windows PowerShell:

```powershell
$env:DRIFTGUARD_AWS_PROFILE = "driftguard"

$env:DRIFTGUARD_AWS_REGION = "ap-south-1"

$env:DRIFTGUARD_S3_BUCKET = "your-s3-bucket-name"

$env:DRIFTGUARD_SNS_TOPIC_ARN = "arn:aws:sns:ap-south-1:<AWS_ACCOUNT_ID>:<TOPIC_NAME>"

$env:DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS = "900"
```

| Environment Variable | Purpose |
|---|---|
| `DRIFTGUARD_AWS_PROFILE` | Optional local AWS CLI profile |
| `DRIFTGUARD_AWS_REGION` | AWS region |
| `DRIFTGUARD_S3_BUCKET` | S3 report storage bucket |
| `DRIFTGUARD_SNS_TOPIC_ARN` | SNS notification topic |
| `DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS` | Notification cooldown |
| `DRIFTGUARD_API_KEY` | SDK authentication key |

Use `.env.example` as a configuration reference.

Keep actual environment files and credentials outside version control.

### Step 5 — Start the FastAPI Backend

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Backend:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### Step 6 — Start the Dashboard

Open a separate terminal:

```bash
cd dashboard

npm install

npm run dev
```

Access the dashboard:

```text
http://localhost:3000
```

### Step 7 — Register and Obtain an API Key

1. Open the DriftGuard AI dashboard.
2. Register an account.
3. Obtain the generated API key.
4. Configure the key securely in the SDK environment.
5. Begin monitoring machine learning models.

---

## 🧠 Integrate Your Machine Learning Model

DriftGuard AI provides a Python SDK for integrating model telemetry into existing ML applications.

```python
import os

from driftguard import DriftGuard

dg = DriftGuard(
    model_id="fraud-detector-v1",
    api_key=os.environ["DRIFTGUARD_API_KEY"],
    drift_threshold=0.15,
    expected_features=[
        "amount",
        "location_score",
        "velocity"
    ]
)
```

After generating a prediction using your trained model:

```python
dg.log_prediction(
    features=features,
    prediction=prediction
)
```

The SDK processes telemetry asynchronously and communicates with the monitoring backend.

Refer to `examples/basic.py` and `examples/aws_live_demo.py` for complete implementation examples.

---

## 🧪 Run the AWS Live Demonstration

Ensure the FastAPI backend is running with AWS environment variables configured and the dashboard is available.

From the project root, configure your dashboard-generated API key securely.

For PowerShell:

```powershell
$secureKey = Read-Host "DriftGuard API key" -AsSecureString

$keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)

try {
    $env:DRIFTGUARD_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)

    python .\examples\aws_live_demo.py
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)

    Remove-Item Env:\DRIFTGUARD_API_KEY -ErrorAction SilentlyContinue
}
```

### Demonstration Workflow

1. Train a Logistic Regression model using synthetic data.
2. Register the model with DriftGuard AI.
3. Generate baseline prediction telemetry.
4. Observe the healthy model state in the dashboard.
5. Introduce a controlled feature-distribution shift.
6. Detect drift using the monitoring engine.
7. Observe the degraded model state.
8. Verify the generated JSON report in Amazon S3.
9. Verify the automated Amazon SNS email notification.

The live demonstration creates a real S3 report and sends an actual SNS notification to confirmed subscribers.

---

## 🐳 Docker Deployment

The repository includes Docker Compose configurations for containerized deployment.

Configure the required environment secrets before starting the platform:

- `POSTGRES_PASSWORD`
- `GRAFANA_ADMIN_PASSWORD`
- Optional `DRIFTGUARD_DEFAULT_API_KEY`

Then run:

```bash
docker compose -f infra/docker-compose.yml up -d
```

The production Compose configuration is available at:

```text
infra/docker-compose.prod.yml
```

Review image sources, deployment configuration, network exposure, and secret management before using the production configuration.

The verified hackathon demonstration uses a locally hosted backend and dashboard connected to real AWS cloud services.

---

## 🧪 Testing & Validation

DriftGuard AI includes unit tests, integration tests, dashboard smoke tests, and opt-in live AWS validation.

### Python Tests

```bash
python -m pytest -q --ignore=tests/sample
```

### AWS Integration Unit Tests

```bash
python -m pytest -q tests/test_s3_storage.py tests/test_sns_notifications.py tests/test_drift_notifications.py tests/test_telemetry_s3.py
```

### Dashboard Tests

```bash
cd dashboard

npm test

npm run build
```

### Validation Summary

| Test Category | Verified Result |
|---|---|
| Offline Python Tests | 55 Passed, 4 Skipped |
| Dashboard Smoke Tests | 13 Assertions Passed |
| Dashboard Production Build | Successful |
| NPM Dependency Audit | 0 Reported Vulnerabilities at Validation |
| Live S3 Integration | Passed |
| Live SNS Drift Pipeline | Passed |
| End-to-End Monitoring Demo | Successful |

Live AWS tests are opt-in because they create cloud objects and may deliver real email notifications.

---

## 🔒 Security & Reliability

DriftGuard AI incorporates security-conscious development practices across the monitoring workflow.

- API-key-based authentication.
- Environment-based credential management.
- AWS IAM least-privilege access.
- Private S3 report storage.
- Configurable SNS notification cooldown.
- Graceful handling of AWS service failures.
- Secure configuration templates.
- Exclusion of local databases, credentials, and generated artifacts from new commits.
- Dependency vulnerability auditing.
- Automated regression testing.

Notification deduplication currently operates in process memory. A shared deduplication store is recommended for multi-worker production deployments.

Previously exposed credentials must be revoked and replaced independently of current-source security fixes.

---

## 🌍 Real-World Applications

### Seasonal Demand Forecasting

Detect changes in retail demand and customer purchasing behavior during seasonal events, winter sales, and holiday periods.

### Financial Services

Monitor fraud detection and credit risk models as transaction patterns evolve.

### Predictive Maintenance

Identify changing equipment sensor distributions before monitoring models become unreliable.

### Healthcare AI

Monitor shifts in input data distributions for clinical ML systems, subject to appropriate validation and regulatory safeguards.

### E-Commerce

Track recommendation models and detect changes in customer preferences.

### Enterprise MLOps

Provide centralized model monitoring, historical drift reports, and automated cloud notifications across multiple machine learning applications.

---

## 🚀 Future Roadmap

- Production deployment using AWS-managed compute services.
- Advanced model performance and drift analytics.
- Persistent distributed notification deduplication.
- Automated retraining orchestration using Amazon SageMaker.
- Cloud-based model artifact lifecycle management.
- Amazon CloudWatch integration.
- Multi-channel notification support.
- Advanced role-based access control.
- Scalable enterprise monitoring infrastructure.
- Expanded seasonal forecasting demonstrations.

---

## 🏆 Project Impact

DriftGuard AI demonstrates how intelligent machine learning monitoring can be combined with AWS cloud services to improve model reliability, operational visibility, and responsiveness to changing data.

By connecting continuous telemetry, drift detection, centralized visualization, cloud report storage, and automated notifications, the platform establishes a foundation for more dependable and maintainable AI systems.

The AWS-powered monitoring workflow enables developers to identify emerging model risks and investigate them using traceable cloud-based evidence.

---

## 📚 Project Foundation

The AWS-enhanced monitoring implementation builds upon the existing [DriftGuard SDK project](https://github.com/Yugenjr/DriftGuard-AI-Sdk), extending its MLOps capabilities with Amazon S3 report storage, Amazon SNS notifications, dashboard improvements, security hardening, and end-to-end AWS validation.

---

<div align="center">

## 🛡️ DriftGuard AI

**Monitor Intelligently. Detect Proactively. Build Reliable AI.**

**AWS Winter Hacks 2026**

[Explore Repository](https://github.com/prameesha04/DriftGuard-AI)

</div>
