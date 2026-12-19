import json
from unittest.mock import MagicMock, patch

from botocore.exceptions import ClientError

from driftguard.sns_notifications import SNS_ALERT_SUBJECT, SNSDriftNotifier


def _report():
    return {
        "report_type": "drift_detection",
        "source": "sdk_adwin_telemetry",
        "model": {"id": "test-model", "version": "1.2.0"},
        "drift_score": 0.72,
        "drift_status": "detected",
        "detection_timestamp_utc": "2026-12-19T06:00:00+00:00",
        "metrics": {"detection_threshold": 0.2},
        "retraining": {"status": "trigger_requested"},
    }


def test_publish_uses_environment_configuration_and_includes_report_location(monkeypatch):
    monkeypatch.setenv(
        "DRIFTGUARD_SNS_TOPIC_ARN",
        "arn:aws:sns:ap-south-1:123456789012:test-topic",
    )
    monkeypatch.setenv("DRIFTGUARD_AWS_REGION", "ap-south-1")
    monkeypatch.setenv("DRIFTGUARD_AWS_PROFILE", "driftguard")
    monkeypatch.setenv("DRIFTGUARD_SNS_ALERT_COOLDOWN_SECONDS", "600")
    client = MagicMock()
    session = MagicMock()
    session.client.return_value = client

    with patch("driftguard.sns_notifications.boto3.Session", return_value=session) as factory:
        notifier = SNSDriftNotifier()
        published = notifier.publish(
            _report(),
            s3_report_uri="s3://driftguard-ai-model-storage/reports/test-model/report.json",
        )

    assert published is True
    factory.assert_called_once_with(
        profile_name="driftguard",
        region_name="ap-south-1",
    )
    call = client.publish.call_args.kwargs
    assert call["TopicArn"] == "arn:aws:sns:ap-south-1:123456789012:test-topic"
    assert call["Subject"] == SNS_ALERT_SUBJECT
    message = json.loads(call["Message"])
    assert message["model_id"] == "test-model"
    assert message["drift_score"] == 0.72
    assert message["threshold"] == 0.2
    assert message["detection_timestamp_utc"] == "2026-12-19T06:00:00+00:00"
    assert message["drift_status"] == "detected"
    assert message["retraining"] == {"status": "trigger_requested"}
    assert message["s3_report_uri"].startswith("s3://")


def test_unconfigured_topic_disables_notifications_without_creating_client(monkeypatch):
    monkeypatch.delenv("DRIFTGUARD_SNS_TOPIC_ARN", raising=False)
    with patch("driftguard.sns_notifications.boto3.Session") as factory:
        assert SNSDriftNotifier().publish(_report()) is False
    factory.assert_not_called()


def test_sns_failure_is_swallowed_and_does_not_raise():
    client = MagicMock()
    client.publish.side_effect = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "Denied"}},
        "Publish",
    )
    session = MagicMock()
    session.client.return_value = client
    notifier = SNSDriftNotifier(
        topic_arn="arn:aws:sns:ap-south-1:123456789012:test-topic",
        region_name="ap-south-1",
        cooldown_seconds=300,
    )

    with patch("driftguard.sns_notifications.boto3.Session", return_value=session):
        assert notifier.publish(_report()) is False
        assert notifier.publish(_report()) is False

    assert client.publish.call_count == 2

def test_duplicate_alerts_are_suppressed_until_cooldown_expires():
    current_time = [100.0]
    client = MagicMock()
    session = MagicMock()
    session.client.return_value = client
    notifier = SNSDriftNotifier(
        topic_arn="arn:aws:sns:ap-south-1:123456789012:test-topic",
        region_name="ap-south-1",
        cooldown_seconds=60,
        clock=lambda: current_time[0],
    )

    with patch("driftguard.sns_notifications.boto3.Session", return_value=session):
        assert notifier.publish(_report()) is True
        assert notifier.publish(_report()) is False
        current_time[0] += 60
        assert notifier.publish(_report()) is True

    assert client.publish.call_count == 2


def test_invalid_cooldown_disables_notifications():
    client = MagicMock()
    session = MagicMock()
    session.client.return_value = client
    notifier = SNSDriftNotifier(
        topic_arn="arn:aws:sns:ap-south-1:123456789012:test-topic",
        cooldown_seconds=-1,
    )

    with patch("driftguard.sns_notifications.boto3.Session", return_value=session):
        assert notifier.publish(_report()) is False

    client.publish.assert_not_called()
