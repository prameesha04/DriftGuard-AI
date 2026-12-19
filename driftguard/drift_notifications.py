"""Coordinates S3 persistence and SNS notification for drift reports."""
from typing import Any, Dict

from driftguard.s3_storage import S3DriftReportStorage
from driftguard import sns_notifications


def persist_and_notify_drift_report(
    report: Dict[str, Any],
) -> Dict[str, Any]:
    """Persist a drift report, then notify SNS with its location when available."""
    storage = S3DriftReportStorage()
    object_key = storage.upload(report)
    s3_report_uri = (
        f"s3://{storage.bucket_name}/{object_key}"
        if object_key
        else None
    )
    published = sns_notifications.publish_drift_notification(
        report,
        s3_report_uri=s3_report_uri,
    )
    return {
        "s3_report_uri": s3_report_uri,
        "sns_published": published,
    }
