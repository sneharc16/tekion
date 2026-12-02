"""Prototype governance tests require no heavy dependencies or model weights."""

import hashlib
import json
from apps.vision.synthetic import artifact, VERSION
from apps.api.app.ml.cluster import validated_task, review_flags
from apps.api.app.ml.registry import model_ledger
from ml.synthetic.dataset import draw, SCENES


def fake_model(directory):
    # Contract fixture only, never presented as learned/performance output.
    classes = {
        "scene": list(SCENES),
        "lamps": ["master_warning", "charging_system_issue", "low_tire_pressure", "background"],
        "odometer": ["odometer", "background"],
    }
    model = {
        "version": VERSION,
        "training": "synthetic",
        "heads": {
            task: {
                "classes": values,
                "weights": [[0] * len(values) for _ in range(769 if task == "scene" else 402)],
            }
            for task, values in classes.items()
        },
    }
    content = json.dumps(model).encode()
    (directory / "model.json").write_bytes(content)
    (directory / "synthetic.lock.json").write_text(
        json.dumps({"file": "model.json", "sha256": hashlib.sha256(content).hexdigest()})
    )


def test_prototype_is_opt_in_and_checks_weight_content_each_time(tmp_path, monkeypatch):
    fake_model(tmp_path)
    monkeypatch.delenv("VISION_SYNTHETIC_MODELS", raising=False)
    assert artifact(tmp_path) is None
    monkeypatch.setenv("VISION_SYNTHETIC_MODELS", "true")
    assert artifact(tmp_path)
    # Changing just weights must invalidate, even when the manifest mtime is unchanged.
    (tmp_path / "model.json").write_text("{}")
    assert artifact(tmp_path) is None
    (tmp_path / "synthetic.lock.json").write_text(json.dumps({"file": "../outside", "sha256": "x"}))
    assert artifact(tmp_path) is None


def test_synthetic_disclosure_survives_validation_and_advisory_flags():
    task = validated_task(
        {
            "status": "review",
            "synthetic": True,
            "message": "arbitrary provider text",
            "detections": [{"label": "master_warning", "score": 0.8, "bbox": [0.1, 0.1, 0.3, 0.3]}],
        }
    )
    assert task["synthetic"] and "real-photo accuracy" in task["message"]
    assert "arbitrary" not in task["message"]
    flags = review_flags({"lamps": task}, {}, [])
    assert flags[0]["message"].startswith("Synthetic-trained prototype:")
    assert flags[0]["code"] == "lamp_visible"


def test_original_drawings_repeat_but_train_test_seeds_differ():
    a, labels = draw(1, 23)
    b, other = draw(1, 23)
    c, _ = draw(1, 100014)
    assert a.tobytes() == b.tobytes() and labels == other
    assert a.tobytes() != c.tobytes()
    assert labels["scene"] == "instrument_cluster"
    assert all(
        item["label"] not in {"ev_system_warning", "reduced_power", "hv_battery_temperature"}
        for item in labels["objects"]
    )


def test_ledger_does_not_attribute_synthetic_metrics_to_another_model(monkeypatch):
    import httpx

    monkeypatch.setenv("DATA_MODE", "live")
    monkeypatch.setenv("VISION_PROVIDER", "service")
    monkeypatch.setenv("VISION_SERVICE_URL", "https://team.test")
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)
    health = {
        "tasks": {"scene": "experimental"},
        "models": [
            {"id": "scene", "synthetic": True, "version": VERSION, "artifact_sha256": "f" * 64}
        ],
    }
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json=health))
    ) as client:
        scene = next(m for m in model_ledger(client)["models"] if m["id"] == "scene")
    assert scene["synthetic"]
    assert "Original synthetic" in scene["data"]
    assert scene["evaluation"]["label"] == "Not yet evaluated"
