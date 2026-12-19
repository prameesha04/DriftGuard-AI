from unittest.mock import patch


def test_detected_telemetry_uploads_genuine_metrics_without_breaking_response(client):
    with patch(
        "routers.telemetry.persist_and_notify_drift_report",
        return_value={"s3_report_uri": None, "sns_published": False},
    ) as upload, patch(
        "routers.telemetry.send_alert"
    ):
        registration = client.post(
            "/register",
            json={
                "model_id": "s3-telemetry-model",
                "drift_threshold": 0.2,
                "version": "1.2.3",
                "features": ["amount", "velocity"],
            },
        )
        assert registration.status_code == 200

        response = client.post(
            "/predict/s3-telemetry-model",
            json={
                "features": [100.0, 3.0],
                "prediction": [1],
                "drift_score": 0.65,
                "drift_metrics": {
                    "global_drift_score": 0.65,
                    "feature_scores": [0.4, 0.65],
                },
            },
        )

    assert response.status_code == 200
    upload.assert_called_once()
    report = upload.call_args.args[0]
    assert report["model"] == {"id": "s3-telemetry-model", "version": "1.2.3"}
    assert report["drift_status"] == "detected"
    assert report["drift_score"] == 0.65
    assert report["metrics"]["overall_drift_score"] == 0.65
    assert report["metrics"]["detector_metrics"]["feature_scores"] == [0.4, 0.65]
    assert report["source"] == "sdk_adwin_telemetry"
    assert report["retraining"]["webhook_configured"] is False


def test_non_drift_telemetry_does_not_upload_report(client):
    with patch("routers.telemetry.persist_and_notify_drift_report") as upload:
        client.post(
            "/register",
            json={
                "model_id": "s3-no-drift-model",
                "drift_threshold": 0.2,
                "features": ["amount"],
            },
        )
        response = client.post(
            "/predict/s3-no-drift-model",
            json={"features": [1.0], "prediction": [0], "drift_score": 0.1},
        )

    assert response.status_code == 200
    upload.assert_not_called()
