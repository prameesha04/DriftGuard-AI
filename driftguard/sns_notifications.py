"""Amazon SNS notifications for DriftGuard model drift alerts."""
import json
import logging
import math
import os
import threading
import time
from typing import Any, Callable, Dict, Mapping, Optional, Set

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger("DriftGuard.SNSNotification")

SNS_ALERT_SUBJECT = "DriftGuard AI - Model Drift Detected"
DEFAULT_ALERT_COOLDOWN_SECONDS = 900.0


class SNSDriftNotifier:
    """Publishes drift alerts to a configured SNS topic with per-model cooldown."""

    def __init__(
        self,
        topic_arn: Optional[str] = None,
        region_name: Optional[str] = None,
        profile_name: Optional[str] = None,
        cooldown_seconds: Optional[float] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.topic_arn = topic_arn or os.getenv("DRIFTGUARD_SNS_TOPIC_ARN")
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
        self._clock = clock
        self._client = None
        self._last_published_at: Dict[str, float] = {}
        self._in_flight: Set[str] = set()
        self._lock = threading.Lock()

        raw_cooldown = (
            cooldown_seconds
            if cooldown_seconds is not None
            else os.getenv(
                "DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS",
                str(DEFAULT_ALERT_COOLDOWN_SECONDS),
            )
        )
        try:
            self.cooldown_seconds = float(raw_cooldown)
            if not math.isfinite(self.cooldown_seconds) or self.cooldown_seconds < 0:
                raise ValueError
            self._valid_configuration = True
        except (TypeError, ValueError):
            self.cooldown_seconds = DEFAULT_ALERT_COOLDOWN_SECONDS
            self._valid_configuration = False
            logger.error(
                "Invalid DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS; SNS notifications are disabled."
            )

    def publish(
        self,
        report: Mapping[str, Any],
        s3_report_uri: Optional[str] = None,
    ) -> bool:
        """Publish one alert unless disabled, malformed, or in the cooldown window."""
        if not self.topic_arn:
            logger.debug("SNS topic is not configured; skipping drift notification.")
            return False
        if not self._valid_configuration:
            return False

        model = report.get("model")
        if not isinstance(model, Mapping) or not model.get("id"):
            logger.warning("SNS drift alert skipped because the report has no model ID.")
            return False
        model_id = str(model["id"])
        deduplication_key = f"{self.topic_arn}:{model_id}"
        now = self._clock()
        with self._lock:
            previous = self._last_published_at.get(deduplication_key)
            if previous is not None and now - previous < self.cooldown_seconds:
                logger.info(
                    "SNS drift alert for model '%s' suppressed by cooldown.",
                    model_id,
                )
                return False
            if deduplication_key in self._in_flight:
                logger.info(
                    "Concurrent SNS drift alert for model '%s' suppressed.",
                    model_id,
                )
                return False
            self._in_flight.add(deduplication_key)

        published = False
        try:
            payload = self._build_message(report, model_id, s3_report_uri)
            self._get_client().publish(
                TopicArn=self.topic_arn,
                Subject=SNS_ALERT_SUBJECT,
                Message=json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2),
            )
            published = True
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code", "Unknown")
            logger.warning(
                "SNS drift notification failed (%s); detection pipeline will continue.",
                error_code,
            )
        except (BotoCoreError, TypeError, ValueError) as exc:
            logger.warning(
                "SNS drift notification failed (%s); detection pipeline will continue.",
                type(exc).__name__,
            )
        except Exception as exc:
            logger.warning(
                "Unexpected SNS drift notification failure (%s); detection pipeline will continue.",
                type(exc).__name__,
            )
        finally:
            with self._lock:
                self._in_flight.discard(deduplication_key)
                if published:
                    finished_at = self._clock()
                    self._last_published_at[deduplication_key] = finished_at
                    cutoff = finished_at - max(self.cooldown_seconds, 3600.0)
                    self._last_published_at = {
                        key: published_at
                        for key, published_at in self._last_published_at.items()
                        if published_at >= cutoff
                    }

        if published:
            logger.info("Published SNS drift alert for model '%s'.", model_id)
        return published

    def _get_client(self):
        with self._lock:
            if self._client is None:
                session_args = {"region_name": self.region_name}
                if self.profile_name:
                    session_args["profile_name"] = self.profile_name
                self._client = boto3.Session(**session_args).client(
                    "sns",
                    config=Config(
                        connect_timeout=3,
                        read_timeout=10,
                        retries={"max_attempts": 2, "mode": "standard"},
                    ),
                )
            return self._client

    @staticmethod
    def _build_message(
        report: Mapping[str, Any],
        model_id: str,
        s3_report_uri: Optional[str],
    ) -> Dict[str, Any]:
        metrics = report.get("metrics")
        threshold = (
            metrics.get("detection_threshold")
            if isinstance(metrics, Mapping)
            else None
        )
        payload = {
            "event": "model_drift_detected",
            "model_id": model_id,
            "model_version": (
                report.get("model", {}).get("version")
                if isinstance(report.get("model"), Mapping)
                else None
            ),
            "drift_score": report.get("drift_score"),
            "threshold": threshold,
            "detection_timestamp_utc": report.get("detection_timestamp_utc"),
            "drift_status": report.get("drift_status"),
            "retraining": report.get("retraining", {}),
            "source": report.get("source"),
        }
        if s3_report_uri:
            payload["s3_report_uri"] = s3_report_uri
        if report.get("data_classification"):
            payload["data_classification"] = report["data_classification"]
        return payload


_default_notifier: Optional[SNSDriftNotifier] = None
_default_notifier_config: Optional[tuple] = None
_default_notifier_lock = threading.Lock()


def publish_drift_notification(
    report: Mapping[str, Any],
    s3_report_uri: Optional[str] = None,
) -> bool:
    """Publish using current environment configuration and persistent process cooldown."""
    global _default_notifier, _default_notifier_config
    config = (
        os.getenv("DRIFTGUARD_SNS_TOPIC_ARN"),
        os.getenv("DRIFTGUARD_AWS_REGION"),
        os.getenv("AWS_REGION"),
        os.getenv("DRIFTGUARD_AWS_PROFILE"),
        os.getenv("AWS_PROFILE"),
        os.getenv("DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS"),
    )
    with _default_notifier_lock:
        if _default_notifier is None or config != _default_notifier_config:
            _default_notifier = SNSDriftNotifier()
            _default_notifier_config = config
        notifier = _default_notifier
    return notifier.publish(report, s3_report_uri=s3_report_uri)
