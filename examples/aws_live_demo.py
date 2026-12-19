"""Controlled synthetic-data demo for the DriftGuard AWS Winter Hacks."""

import os
import sys
import uuid
from pathlib import Path

import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from driftguard import DriftGuard


BACKEND_URL = "http://127.0.0.1:8000"
DRIFT_THRESHOLD = 0.90
BASELINE_PREDICTION_COUNT = 8
DRIFT_SHIFT_STANDARD_DEVIATIONS = 30.0


def main():
    api_key = os.environ.get("DRIFTGUARD_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "DRIFTGUARD_API_KEY is required. Set it in the current shell; "
            "the key is never printed by this script."
        )

    print("DriftGuard AWS Winter Hacks demo")
    print("Data classification: synthetic demonstration data")

    features, labels = make_classification(
        n_samples=800,
        n_features=6,
        n_informative=4,
        n_redundant=0,
        n_clusters_per_class=1,
        class_sep=1.2,
        random_state=42,
    )
    train_features, validation_features, train_labels, validation_labels = (
        train_test_split(
            features,
            labels,
            test_size=0.2,
            random_state=42,
            stratify=labels,
        )
    )

    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(train_features, train_labels)
    validation_accuracy = accuracy_score(
        validation_labels,
        model.predict(validation_features),
    )

    model_id = f"aws-winter-synthetic-demo-{uuid.uuid4().hex[:12]}"
    tracker = None

    try:
        tracker = DriftGuard(
            model_id=model_id,
            api_url=BACKEND_URL,
            api_key=api_key,
            drift_threshold=DRIFT_THRESHOLD,
            auto_retrain=False,
            accuracy=validation_accuracy,
        )
        tracker.set_validation_data(train_features, train_labels)
        monitored_model = tracker.wrap(model)

        print(f"Registered demo model: {model_id}")
        print(f"Backend: {BACKEND_URL}")
        print(f"Validation accuracy: {validation_accuracy:.2%}")
        print(
            f"Configured drift threshold: "
            f"{tracker.drift_threshold:.6f} (automatic retraining disabled)"
        )

        reference_mean = np.mean(train_features, axis=0)
        reference_std = np.std(train_features, axis=0)
        safe_std = np.where(reference_std > 0, reference_std, 1.0)
        validation_distances = np.abs(
            (validation_features - reference_mean) / safe_std
        )
        typical_rows = np.flatnonzero(
            np.all(validation_distances <= 2.5, axis=1)
        )
        if typical_rows.size < BASELINE_PREDICTION_COUNT:
            typical_rows = np.argsort(
                np.max(validation_distances, axis=1)
            )[:BASELINE_PREDICTION_COUNT]
        else:
            typical_rows = typical_rows[:BASELINE_PREDICTION_COUNT]

        print("\nHealthy stage: synthetic samples from the validation distribution")
        for sample_number, row_index in enumerate(typical_rows, start=1):
            prediction = monitored_model.predict(
                validation_features[row_index : row_index + 1]
            )
            status = tracker.drift_detector.get_status()
            print(
                f"  Sample {sample_number}: prediction={prediction[0]}, "
                f"measured drift score={status['global_drift_score']:.6f}, "
                f"threshold={tracker.drift_threshold:.6f}"
            )

        input(
            "\nHealthy baseline sent. Inspect the dashboard, then press Enter "
            "to send one synthetic drift sample..."
        )

        shifted_features = (
            validation_features[-1:]
            + DRIFT_SHIFT_STANDARD_DEVIATIONS * safe_std
        )
        drift_prediction = monitored_model.predict(shifted_features)
        drift_status = tracker.drift_detector.get_status()
        measured_score = drift_status["global_drift_score"]
        threshold = tracker.drift_threshold

        print("\nDrift stage: one clearly labeled, synthetic distribution shift")
        print(f"  Prediction: {drift_prediction[0]}")
        print(f"  Measured drift score: {measured_score:.6f}")
        print(f"  Configured threshold: {threshold:.6f}")
        if measured_score > threshold:
            print(
                "  Threshold exceeded. The authenticated backend will handle "
                "its configured S3 report and SNS notification workflow."
            )
        else:
            print(
                "  No threshold breach was measured; no drift report or alert "
                "is expected for this sample."
            )
    finally:
        if tracker is not None:
            tracker.shutdown(timeout=30.0)
            print(
                "\nTelemetry flush complete: "
                f"sent={tracker.telemetry_sent}, "
                f"failed={tracker.telemetry_failed}"
            )


if __name__ == "__main__":
    main()
