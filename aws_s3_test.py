import json
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError, ProfileNotFound


AWS_PROFILE = "driftguard"
AWS_REGION = "ap-south-1"
S3_BUCKET = "driftguard-ai-model-storage"
S3_KEY = "reports/drift_test_report.json"


def create_synthetic_report() -> dict:
    return {
        "data_type": "synthetic test data",
        "project_name": "DriftGuard AI",
        "model_name": "synthetic-drift-model",
        "drift_score": 0.42,
        "drift_status": "DRIFT_DETECTED",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        ).replace("+00:00", "Z"),
    }


def main() -> None:
    try:
        session = boto3.Session(
            profile_name=AWS_PROFILE,
            region_name=AWS_REGION,
        )
        s3_client = session.client("s3")
        report = create_synthetic_report()

        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=S3_KEY,
            Body=json.dumps(report, indent=2).encode("utf-8"),
            ContentType="application/json",
        )

        print(
            f"Success: Synthetic drift report uploaded to "
            f"s3://{S3_BUCKET}/{S3_KEY}"
        )
    except ProfileNotFound as exc:
        print(f"Error: AWS CLI profile '{AWS_PROFILE}' was not found.")
    except ClientError as exc:
        error_code = exc.response.get("Error", {}).get("Code", "Unknown")
        print(f"Error: AWS S3 request failed ({error_code}).")
    except BotoCoreError as exc:
        print(f"Error: AWS SDK failed to complete the request ({type(exc).__name__}).")
    except Exception as exc:
        print(f"Error: Unexpected upload failure ({type(exc).__name__}).")


if __name__ == "__main__":
    main()
