if __name__ != "__main__":
    import pytest
    pytest.skip("Manual backend demo; run directly to execute it.", allow_module_level=True)

import os
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from driftguard import DriftGuard
import time

API_KEY = os.getenv("DRIFTGUARD_API_KEY")
if not API_KEY:
    raise SystemExit("Set DRIFTGUARD_API_KEY before running this authenticated demo.")

MODEL_ID = f"FRESH_MODEL_{int(time.time())}"

print("MODEL:", MODEL_ID)

X, y = make_classification(
    n_samples=1500,
    n_features=5,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X, y)

dg = DriftGuard(
    model_id=MODEL_ID,
    api_url="http://localhost:8000",
    api_key=API_KEY,
    project_id=21,
    drift_threshold=0.25,
    auto_retrain=False
)

wrapped = dg.wrap(model)

print("Sending normal traffic...")

for row in X[:150]:
    wrapped.predict([row])

print("Sending drift traffic...")

X_drift = (X[:250] * 25) + 250

for row in X_drift:
    wrapped.predict([row])

print("DONE")
print("MODEL_ID =", MODEL_ID)