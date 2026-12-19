import json
import re
from unittest.mock import MagicMock, patch

from botocore.exceptions import ClientError

from driftguard.s3_storage import S3DriftReportStorage, build_drift_report


def test_upload_uses_configured_profile_and_writes_unique_timestamped_report(monkeypatch):
    monkeypatch.setenv("DRIFTGUARD_S3_BUCKET", "test-drift-reports")
    monkeypatch.setenv("DRIFTGUARD_AWS_REGION", "ap-south-1")
    monkeypatch.setenv("DRIFTGUARD_AWS_PROFILE", "driftguard")
    report = build_drift_report(
        model_id="fraud-detector",
        model_version="2.1",
        drift_score=0.73,
        drift_status="detected",
        metrics={
            "overall_drift_score": 0.73,
            "feature_scores": [0.2, 0.73],
        },
        source="sdk_adwin_telemetry",
    )
    client = MagicMock()
    session = MagicMock()
    session.client.return_value = client

    with patch("driftguard.s3_storage.boto3.Session", return_value=session) as session_factory:
        key = S3DriftReportStorage().upload(report)

    assert key is not None
    assert re.fullmatch(
        r"reports/fraud-detector/\d{8}T\d{6}\d+Z_[0-9a-f]{32}\.json",
        key,
    )
    session_factory.assert_called_once()
    assert session_factory.call_args.kwargs == {
        "region_name": "ap-south-1",
        "profile_name": "driftguard",
    }
    session.client.assert_called_once()
    call = client.put_object.call_args.kwargs
    assert call["Bucket"] == "test-drift-reports"
    assert call["Key"] == key
    assert call["ContentType"] == "application/json"
    assert json.loads(call["Body"]) == report


def test_upload_uses_default_credential_chain_when_profile_is_unset(monkeypatch):
    monkeypatch.delenv("DRIFTGUARD_AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.setenv("DRIFTGUARD_AWS_REGION", "ap-south-1")
    session = MagicMock()
    session.client.return_value = MagicMock()
    report = build_drift_report(
        model_id="model",
        drift_score=0.51,
        drift_status="detected",
        metrics={"overall_drift_score": 0.51},
        source="test",
    )

    with patch("driftguard.s3_storage.boto3.Session", return_value=session) as session_factory:
        result = S3DriftReportStorage().upload(report)

    assert result is not None
    session_factory.assert_called_once_with(region_name="ap-south-1")


def test_aws_upload_failure_returns_none_without_raising(monkeypatch):
    monkeypatch.setenv("DRIFTGUARD_AWS_PROFILE", "driftguard")
    client = MagicMock()
    client.put_object.side_effect = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "Denied"}},
        "PutObject",
    )
    session = MagicMock()
    session.client.return_value = client
    report = build_drift_report(
        model_id="model",
        drift_score=0.8,
        drift_status="detected",
        metrics={"overall_drift_score": 0.8},
        source="test",
    )

    with patch("driftguard.s3_storage.boto3.Session", return_value=session):
        assert S3DriftReportStorage().upload(report) is None
