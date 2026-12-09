"""Optional actual CPU model integration; no network/GPU/real-data requirements."""

from pathlib import Path
import pytest
from apps.vision.synthetic import artifact
from apps.vision.pipeline import MODEL_DIR, analyze_bytes, healthz, ready

pytestmark = pytest.mark.vision


def test_actual_synthetic_cpu_heads_are_advisory_and_charge_safe(monkeypatch):
    pytest.importorskip("numpy")
    pytest.importorskip("cv2")
    monkeypatch.setenv("VISION_SYNTHETIC_MODELS", "true")
    if not artifact(MODEL_DIR) or not ready():
        pytest.skip(
            "Run prepare_ocr.py and build_synthetic_prototype.py for local prototype integration"
        )
    import requests

    monkeypatch.setattr(
        requests, "get", lambda *a, **kw: (_ for _ in ()).throw(AssertionError("No network"))
    )
    cluster = analyze_bytes(Path("data/seed/prototype/instrument_cluster.jpg").read_bytes())
    assert cluster["scene"]["synthetic"]
    assert cluster["scene"]["label"] == "instrument_cluster"
    assert cluster["candidate"]["value"] is None
    assert cluster["odometer"]["synthetic"] and cluster["lamps"]["synthetic"]
    assert cluster["odometer"]["provenance"]["artifact_sha256"] == artifact(MODEL_DIR)[1]
    charge = analyze_bytes(Path("data/seed/prototype/charge_screen.jpg").read_bytes())
    assert charge["candidate"]["value"] is None
    assert charge["scene"]["label"] == "charge_screen"
    assert all(
        m.get("synthetic") for m in healthz()["models"] if m["id"] in {"scene", "lamps", "odometer"}
    )
    monkeypatch.setenv("VISION_SYNTHETIC_MODELS", "false")
    assert artifact(MODEL_DIR) is None
