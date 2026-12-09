import json
import pytest
from PIL import Image
from apps.api.app.ml.cluster import review_flags, validated_task
from apps.vision.detectors import artifact, enabled
from ml.detectors.eval_detector import evaluate
from ml.detectors.convert_roboflow import convert
from scripts.ml.fetch_models import fetch


def test_detector_schema_rejects_nonfinite_and_wrong_geometry():
    for box in [[0, 0, float("nan"), 1], [1, 0, 0, 1], [-1, 0, 1, 1]]:
        with pytest.raises(ValueError):
            validated_task(
                {
                    "status": "review",
                    "detections": [{"label": "master_warning", "score": 0.9, "bbox": box}],
                }
            )
    with pytest.raises(ValueError):
        validated_task({"status": "review", "value": float("inf")})
    assert validated_task({"status": "model_not_installed"})["detections"] == []


def test_cluster_flags_are_advisory_and_convert_units():
    run = {
        "lamps": {"detections": [{"label": "master_warning"}]},
        "odometer": {"value": 10000, "unit": "km"},
    }
    draft = {"odometer": 10000, "unit": "mi"}
    flags = review_flags(run, draft, [{"state": "confirmed", "miles": 8000}])
    assert {f["code"] for f in flags} == {"lamp_visible", "cluster_history", "cluster_typed"}
    assert draft == {"odometer": 10000, "unit": "mi"}
    run["odometer"]["unit"] = None
    assert any(f["code"] == "cluster_unit" for f in review_flags(run, draft, []))


def test_ev_classes_require_recorded_heldout_evaluation_and_weights(tmp_path):
    assert artifact(tmp_path, "lamps") is None
    assert not enabled("ev_system_warning", {})
    gate = {"labelled_images": 60, "heldout_images": 10, "recall": 0.7, "eval_sha256": "a" * 64}
    assert enabled("ev_system_warning", {"evaluation": {"ev_system_warning": gate}})
    gate["labelled_images"] = 59
    assert not enabled("ev_system_warning", {"evaluation": {"ev_system_warning": gate}})
    assert enabled("master_warning", {})


def test_heldout_metrics_count_duplicates_and_missing_predictions():
    truth = [
        {"id": "a", "detections": [{"label": "odometer", "bbox": [0, 0, 1, 1]}], "odometer": 123},
        {"id": "b", "detections": []},
    ]
    pred = [
        {
            "id": "a",
            "detections": [
                {"label": "odometer", "bbox": [0, 0, 1, 1], "score": 0.9},
                {"label": "odometer", "bbox": [0, 0, 1, 1], "score": 0.8},
            ],
            "odometer": 123,
        },
        {"id": "b", "detections": [{"label": "odometer", "bbox": [0, 0, 1, 1], "score": 0.95}]},
    ]
    out = evaluate(truth, pred)
    assert out["per_class"]["odometer"]["precision"] == pytest.approx(1 / 3)
    assert out["per_class"]["odometer"]["recall"] == 1
    assert out["mAP50"] == 0.5 and out["odometer_exact_match"] == 1
    with pytest.raises(ValueError):
        evaluate(truth, pred[:1])


def test_coco_conversion_blocks_path_traversal_and_split_leakage(tmp_path):
    source = tmp_path / "input"
    for i, split in enumerate(["train", "valid", "test"]):
        folder = source / split
        folder.mkdir(parents=True)
        Image.new("RGB", (20, 20), (i * 50, 0, 0)).save(folder / "a.png")
        (folder / "_annotations.coco.json").write_text(
            json.dumps(
                {
                    "images": [{"id": 1, "file_name": "a.png", "width": 20, "height": 20}],
                    "annotations": [{"image_id": 1, "category_id": 4, "bbox": [0, 0, 10, 10]}],
                    "categories": [{"id": 4, "name": "odometer"}],
                }
            )
        )
    out = convert(source, tmp_path / "converted")
    assert out["classes"] == ["odometer"]
    data = json.loads((tmp_path / "converted/train/_annotations.coco.json").read_text())
    assert data["annotations"][0]["category_id"] == 0
    (source / "valid/a.png").write_bytes((source / "train/a.png").read_bytes())
    with pytest.raises(ValueError, match="leaks"):
        convert(source, tmp_path / "leaked")
    path = source / "train/_annotations.coco.json"
    data = json.loads(path.read_text())
    data["images"][0]["file_name"] = "../escape.png"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Unsafe"):
        convert(source, tmp_path / "unsafe")


def test_weight_fetch_fixture_never_networks(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_MODE", "fixture")

    class NoNetwork:
        def stream(self, *a, **k):
            raise AssertionError("No network allowed")

    with pytest.raises(ValueError, match="Fixture mode"):
        fetch({"file": "odometer.onnx", "sha256": "0" * 64}, tmp_path, NoNetwork())
