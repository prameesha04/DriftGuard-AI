import os
from datetime import datetime, timezone

import pytest

from driftguard.s3_storage import S3DriftReportStorage


pytestmark = pytest.mark.skipif(
    os.getenv("DRIFTGUARD_RUN_S3_INTEGRATION_TESTS") != "1",
    reason="Set DRIFTGUARD_RUN_S3_INTEGRATION_TESTS=1 to write a test object to S3.",
)


def test_real_s3_upload_writes_explicitly_synthetic_integration_report():
    report = {
        "report_type": "s3_storage_integration_test",
        "source": "explicit_synthetic_integration_test",
        "data_classification": "synthetic integration test data",
        "model": {"id": "synthetic-s3-integration-test"},
        "detection_timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

    object_key = S3DriftReportStorage().upload(report)

    assert object_key is not None
    assert object_key.startswith("reports/synthetic-s3-integration-test/")
