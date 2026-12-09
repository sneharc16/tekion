import pytest

pytestmark = pytest.mark.vision


def test_decode_uses_sigmoid_excludes_background_and_gates_ev():
    np = pytest.importorskip("numpy", reason="Vision NumPy not installed")
    from apps.vision.detectors import decode

    data = {"classes": ["master_warning", "ev_system_warning", "low_tire_pressure"]}
    boxes = np.array([[0.5, 0.5, 0.2, 0.2], [0.5, 0.5, 0.2, 0.2]])
    # Four classes slots plus boxes last dimension 4: shape-based inference would collide.
    logits = np.array([[4, -4, -4, 10], [-4, 5, -4, -4]])
    result = decode(boxes, logits, data)
    assert len(result) == 1 and result[0]["label"] == "master_warning"
    assert result[0]["bbox"] == pytest.approx([0.4, 0.4, 0.6, 0.6])
    with pytest.raises(ValueError):
        decode(boxes, np.ones((2, 3)), data)
