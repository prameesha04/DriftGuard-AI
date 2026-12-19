"""Optional S3 persistence for genuine DriftGuard detection reports."""
import json
import logging
import os
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Mapping, Optional

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger("DriftGuard.S3Storage")


def build_drift_report(
    *,
    model_id: str,
    drift_score: float,
    drift_status: str,
    metrics: Mapping[str, Any],
    source: str,
    model_version: Optional[str] = None,
    retraining: Optional[Mapping[str, Any]] = None,
    detected_at: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Build a report using only metrics and metadata supplied by detection."""
    timestamp = detected_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return {
        "report_type": "drift_detection",
        "source": source,
        "model": {
            "id": model_id,
            "version": model_version,
        },
        "drift_status": drift_status,
        "drift_score": drift_score,
        "metrics": dict(metrics),
        "detection_timestamp_utc": timestamp.astimezone(timezone.utc).isoformat(),
        "retraining": dict(retraining or {}),
    }


class S3DriftReportStorage:
    """Writes timestamped JSON drift reports to an S3 bucket."""

    def __init__(
        self,
        bucket_name: Optional[str] = None,
        region_name: Optional[str] = None,
        profile_name: Optional[str] = None,
    ) -> None:
        self.bucket_name = (
            bucket_name
            or os.getenv("DRIFTGUARD_S3_BUCKET")
            or "driftguard-ai-model-storage"
        )
        self.region_name = (
            region_name
            or os.getenv("DRIFTGUARD_AWS_REGION")
            or os.getenv("AWS_REGION")
            or "ap-south-1"
        )
        self.profile_name = (
            profile_name
            or os.getenv("DRIFTGUARD_AWS_PROFILE")
            or os.getenv("AWS_PROFILE")
        )

    def upload(self, report: Mapping[str, Any]) -> Optional[str]:
        """Upload a report, returning its S3 key or None when AWS is unavailable."""
        timestamp = report.get("detection_timestamp_utc")
        if not isinstance(timestamp, str) or not timestamp:
            timestamp = datetime.now(timezone.utc).isoformat()
        timestamp = re.sub(r"[^0-9TZ]", "", timestamp.replace("+00:00", "Z"))
        model = report.get("model")
        model_id = model.get("id", "unknown") if isinstance(model, Mapping) else "unknown"
        safe_model_id = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(model_id)).strip(".-")
        safe_model_id = safe_model_id or "unknown"
        object_key = (
            f"reports/{safe_model_id}/{timestamp}_{uuid.uuid4().hex}.json"
        )

        try:
            session_args = {"region_name": self.region_name}
            if self.profile_name:
                session_args["profile_name"] = self.profile_name
            client = boto3.Session(**session_args).client(
                "s3",
                config=Config(
                    connect_timeout=3,
                    read_timeout=10,
                    retries={"max_attempts": 2, "mode": "standard"},
                ),
            )
            body = json.dumps(report, ensure_ascii=False, allow_nan=False).encode("utf-8")
            client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=body,
                ContentType="application/json",
            )
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code", "Unknown")
            logger.warning(
                "S3 drift report upload failed (%s); detection pipeline will continue.",
                error_code,
            )
            return None
        except (BotoCoreError, ValueError, TypeError) as exc:
            logger.warning(
                "S3 drift report upload failed (%s); detection pipeline will continue.",
                type(exc).__name__,
            )
            return None
        except Exception as exc:
            logger.warning(
                "Unexpected S3 drift report failure (%s); detection pipeline will continue.",
                type(exc).__name__,
            )
            return None

        logger.info("Uploaded drift report to s3://%s/%s", self.bucket_name, object_key)
        return object_key


def upload_drift_report(report: Mapping[str, Any]) -> Optional[str]:
    """Upload one report using configuration from the current environment."""
    return S3DriftReportStorage().upload(report)
