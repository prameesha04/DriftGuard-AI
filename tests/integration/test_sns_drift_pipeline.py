import json
import os
import uuid
from unittest.mock import patch

import boto3
import numpy as np
import pytest

from driftguard.config import settings
from driftguard.sns_notifications import SNSDriftNotifier


_LIVE_TOPIC_ARN = os.getenv("DRIFTGUARD_SNS_TOPIC_ARN")
pytestmark = pytest.mark.skipif(
    os.getenv("DRIFTGUARD_RUN_SNS_E2E_TESTS") != "1" or not _LIVE_TOPIC_ARN,
    reason=(
        "Set DRIFTGUARD_RUN_SNS_E2E_TESTS=1 and DRIFTGUARD_SNS_TOPIC_ARN "
        "to send one test email and upload one test report."
    ),
)


def test_controlled_sdk_drift_uploads_report_and_publishes_sns_alert(
    client, monkeypatch, tmp_path
):
    import routers.telemetry as telemetry
    from driftguard import sns_notifications
    from driftguard.drift_notifications import persist_and_notify_drift_report
    from driftguard.s3_storage import build_drift_report
    from driftguard.tracker import DriftGuard

    monkeypatch.setattr(settings, "ARTIFACT_ROOT", str(tmp_path / "artifacts"))

    class LocalClientAdapter:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def post(self, *args, **kwargs):
            return client.post(*args, **kwargs)

        def close(self):
            pass

    class TestPredictor:
        num_features = 2

        def predict(self, features):
            return [0]

    model_id = f"synthetic-sns-e2e-{uuid.uuid4().hex[:8]}"
    notifier = SNSDriftNotifier(
        topic_arn=_LIVE_TOPIC_ARN,
        region_name=(
            os.getenv("DRIFTGUARD_AWS_REGION")
            or os.getenv("AWS_REGION")
            or "ap-south-1"
        ),
        profile_name=(
            os.getenv("DRIFTGUARD_AWS_PROFILE") or os.getenv("AWS_PROFILE")
        ),
    )
    outcomes = []
    original_build = telemetry.build_drift_report

    def build_labeled_test_report(**kwargs):
        report = original_build(**kwargs)
        report["data_classification"] = (
            "synthetic controlled end-to-end test data; not a production detection"
        )
        return report

    def persist_and_capture(report):
        result = persist_and_notify_drift_report(report)
        outcomes.append((report, result))
        return result

    tracker = None
    with patch("routers.telemetry.send_alert"), patch(
        "routers.telemetry.build_drift_report",
        side_effect=build_labeled_test_report,
    ), patch(
        "routers.telemetry.persist_and_notify_drift_report",
        side_effect=persist_and_capture,
    ), patch(
        "driftguard.sns_notifications.publish_drift_notification",
        side_effect=notifier.publish,
    ), patch(
        "driftguard.tracker.httpx.Client",
        return_value=LocalClientAdapter(),
    ):
        try:
            tracker = DriftGuard(
                model_id=model_id,
                api_url="http://testserver",
                api_key="dg-default-key",
                drift_threshold=0.1,
                auto_retrain=False,
            )
            tracker.set_validation_data(np.zeros((30, 2)), np.zeros(30))
            wrapped = tracker.wrap(TestPredictor())
            wrapped.predict([[0.0, 0.0]])
            wrapped.predict([[10.0, 10.0]])
            measured = tracker.drift_detector.get_status()
            tracker.shutdown(timeout=10.0)
        finally:
            if tracker is not None:
                tracker.shutdown(timeout=10.0)

    assert measured["global_drift_score"] > 0.1
    assert tracker.telemetry_failed == 0
    assert outcomes, "The API did not run the S3/SNS background workflow."
    report, result = outcomes[-1]
    assert result["sns_published"] is True
    assert result["s3_report_uri"]
    assert report["data_classification"].startswith("synthetic controlled")

    object_key = result["s3_report_uri"].split("/", 3)[-1]
    s3 = boto3.Session(
        profile_name=(
            os.getenv("DRIFTGUARD_AWS_PROFILE") or os.getenv("AWS_PROFILE")
        ),
        region_name=(
            os.getenv("DRIFTGUARD_AWS_REGION")
            or os.getenv("AWS_REGION")
            or "ap-south-1"
        ),
    ).client("s3")
    head = s3.head_object(
        Bucket=os.getenv("DRIFTGUARD_S3_BUCKET", "driftguard-ai-model-storage"),
        Key=object_key,
    )
    stored_report = json.loads(
        s3.get_object(
            Bucket=os.getenv("DRIFTGUARD_S3_BUCKET", "driftguard-ai-model-storage"),
            Key=object_key,
        )["Body"].read().decode("utf-8")
    )
    assert stored_report["model"]["id"] == model_id
    assert stored_report["drift_score"] == pytest.approx(measured["global_drift_score"])
    assert stored_report["data_classification"] == report["data_classification"]

    print(
        json.dumps(
            {
                "result": "PASS",
                "model_id": model_id,
                "measured_drift_score": measured["global_drift_score"],
                "s3_report_uri": result["s3_report_uri"],
                "sns_published": result["sns_published"],
                "s3_content_type": head["ContentType"],
                "s3_content_length": head["ContentLength"],
                "data_classification": report["data_classification"],
            },
            indent=2,
        )
    )
