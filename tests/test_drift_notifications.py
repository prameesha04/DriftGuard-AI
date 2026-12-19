from unittest.mock import MagicMock, patch

from driftguard.drift_notifications import persist_and_notify_drift_report


def test_report_workflow_passes_s3_uri_to_sns_when_upload_succeeds():
    report = {"model": {"id": "test-model"}}
    storage = MagicMock()
    storage.bucket_name = "test-bucket"
    storage.upload.return_value = "reports/test-model/report.json"

    with patch(
        "driftguard.drift_notifications.S3DriftReportStorage",
        return_value=storage,
    ), patch(
        "driftguard.sns_notifications.publish_drift_notification",
        return_value=True,
    ) as publish:
        result = persist_and_notify_drift_report(report)

    expected_uri = "s3://test-bucket/reports/test-model/report.json"
    publish.assert_called_once_with(report, s3_report_uri=expected_uri)
    assert result == {"s3_report_uri": expected_uri, "sns_published": True}


def test_report_workflow_still_notifies_when_s3_upload_fails():
    report = {"model": {"id": "test-model"}}
    storage = MagicMock()
    storage.bucket_name = "test-bucket"
    storage.upload.return_value = None

    with patch(
        "driftguard.drift_notifications.S3DriftReportStorage",
        return_value=storage,
    ), patch(
        "driftguard.sns_notifications.publish_drift_notification",
        return_value=True,
    ) as publish:
        result = persist_and_notify_drift_report(report)

    publish.assert_called_once_with(report, s3_report_uri=None)
    assert result == {"s3_report_uri": None, "sns_published": True}
