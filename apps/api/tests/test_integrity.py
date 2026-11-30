import io
import json
import random
import time
import uuid
from datetime import date
import pytest
from PIL import Image, ImageDraw
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from apps.api.app.main import app, _sign_session
from apps.api.app.store import engine, get, put, seed_vision_example, all_records
from apps.api.app.ml.integrity import fingerprints, capture_time, distance, review
from apps.api.app.ml.vin import valid
from apps.api.app.adapters.files import images


def picture(seed=173):
    im = Image.new("RGB", (600, 400), "white")
    rng = random.Random(seed)
    draw = ImageDraw.Draw(im)
    for _ in range(80):
        x, y = rng.randrange(550), rng.randrange(350)
        draw.rectangle((x, y, x + 40, y + 35), fill=tuple(rng.randrange(220) for _ in range(3)))
    return im


def encoded(im, quality=90, exif=None):
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=quality, **({"exif": exif} if exif else {}))
    return b.getvalue()


def test_hash_survives_resize_recompression_but_separates_different_images():
    im = picture()
    first = fingerprints(im)
    second = fingerprints(Image.open(io.BytesIO(encoded(im.resize((900, 600)), 55))))
    assert distance(first["dhash"], second["dhash"]) <= 6
    assert distance(first["dhash"], fingerprints(picture(28))["dhash"]) > 10
    assert len(first["ahash"]) == 16
    assert distance("bad", first["dhash"]) is None


def client(role="manager"):
    c = TestClient(app)
    assert c.post("/api/session", json={"role": role}).status_code == 200
    return c


def vehicle_pair():
    ids = ["integrity-" + uuid.uuid4().hex for _ in range(2)]
    with Session(engine) as s:
        for i, key in enumerate(ids):
            v = dict(
                get(s, "vehicle", "1"),
                id=key,
                stock="TEST-" + key[-6:],
                pack="original",
                miles=10000,
            )
            put(s, "vehicle", key, v)
            put(
                s,
                "visit",
                key,
                {"id": key, "vehicle": key, "ro": "TEST", "state": "Inspection open"},
            )
        s.commit()
    return ids


def upload(c, content):
    response = c.post("/api/uploads", files={"file": ("sample.jpg", content, "image/jpeg")})
    assert response.status_code == 200, response.text
    return response.json()["id"]


def draft(c, vehicle, attachment, when="2026-11-16"):
    return c.post(
        "/api/service-visits/" + vehicle + "/capture-drafts",
        json={
            "value": 92,
            "measurement": "health",
            "date": when,
            "odometer": 12000,
            "unit": "mi",
            "source": "OEM diagnostic tool",
            "pack": "original",
            "attachment": attachment,
        },
    )


def test_cross_vehicle_recompressed_image_requires_manager_reason_and_stays_private():
    c = client()
    first, second = vehicle_pair()
    im = picture(329)
    a = upload(c, encoded(im))
    b = upload(c, encoded(im, 50))
    assert a != b
    assert draft(c, first, a).status_code == 200
    d = draft(c, second, b).json()
    assert any(f["code"] == "cross_vehicle_image" for f in d["integrity"]["flags"])
    url = "/api/capture-drafts/" + d["id"] + "/confirm"
    blocked = c.post(url)
    assert (
        blocked.status_code == 409 and blocked.json()["detail"]["code"] == "possible_reused_image"
    )
    c.post("/api/session", json={"role": "technician"})
    assert (
        c.post(
            url, json={"override_reason": "Reviewed both images and corrected the source."}
        ).status_code
        == 403
    )
    c.post("/api/session", json={"role": "manager"})
    assert c.post(url, json={"override_reason": "short"}).status_code == 422
    assert c.post(url, json={"override_reason": " " * 12}).status_code == 422
    accepted = c.post(
        url,
        json={"override_reason": "Reviewed synthetic matching evidence for this demonstration."},
    )
    assert accepted.status_code == 200, accepted.text
    reading = accepted.json()["reading"]
    assert reading["integrity"]["manager_override"]["actor"] == "manager"
    assert reading["integrity"]["provenance"]["input_id"] == b
    assert c.post(url).json()["status"] == "already confirmed"
    c.post("/api/session", json={"role": "sales"})
    summary = c.get("/api/vehicles/" + second).json()
    assert '"integrity":' not in json.dumps(summary)
    assert "manager_override" not in str(summary)
    assert (
        c.get(
            f"/api/attachments/{b}/integrity?visit_id={second}&reading_date=2026-11-16"
        ).status_code
        == 403
    )


def test_confirmation_rechecks_matches_created_after_the_draft():
    c = client()
    first, second = vehicle_pair()
    a = upload(c, encoded(picture(337)))
    d = draft(c, first, a).json()
    assert not d["integrity"]["flags"]
    assert draft(c, second, a).status_code == 200
    assert c.post("/api/capture-drafts/" + d["id"] + "/confirm").status_code == 409


@pytest.mark.parametrize(
    "captured,code",
    [
        (None, None),
        ("2026-11-16T12:00:00", None),
        ("2026-11-15T12:00:00", None),
        ("2026-11-14T12:00:00", "photo_predates"),
        ("2026-12-16T12:00:00", None),
        ("2026-12-17T12:00:00", "photo_after"),
    ],
)
def test_capture_time_boundaries(captured, code):
    r = review(
        {"captured_at": captured}, {"date": "2026-11-16", "vehicle": "v"}, [], {}, {}, "input"
    )
    assert [f["code"] for f in r["flags"]] == ([code] if code else [])
    if not captured:
        assert r["capture_time_note"] == "No camera capture time available"


def test_exif_timestamp_kept_but_gps_and_maker_notes_not_stored():
    exif = Image.Exif()
    exif[0x8769] = {36867: "2026:11:12 13:14:15", 37500: b"private serial maker data"}
    exif[0x8825] = {1: "N", 2: (1.0, 2.0, 3.0)}
    im = picture(747)
    content = encoded(im, exif=exif)
    assert capture_time(Image.open(io.BytesIO(content))) == "2026-11-12T13:14:15"
    c = client()
    key = upload(c, content)
    with Session(engine) as s:
        saved = get(s, "attachment", key)
    assert saved["captured_at"] == "2026-11-12T13:14:15"
    assert set(saved) == {"id", "created_at", "dhash", "ahash", "captured_at"}
    assert not Image.open(images.path(key)).getexif()
    # Idempotent re-upload must retain extraction and original upload time.
    with Session(engine) as s:
        saved["extraction"] = {"detected_vin": "11111111111111111"}
        put(s, "attachment", key, saved)
        s.commit()
    assert upload(c, content) == key
    with Session(engine) as s:
        assert get(s, "attachment", key)["extraction"] == saved["extraction"]


def test_invalid_check_digit_warns_while_valid_mismatched_vin_blocks():
    c = client()
    first, _ = vehicle_pair()
    key = upload(c, encoded(picture(909)))
    with Session(engine) as s:
        a = get(s, "attachment", key)
        a["extraction"] = {"detected_vin": "1M8GDM9A0KP042788"}
        put(s, "attachment", key, a)
        s.commit()
    d = draft(c, first, key)
    assert d.status_code == 200
    assert any(f["code"] == "uncertain_vin" for f in d.json()["integrity"]["flags"])
    with Session(engine) as s:
        a["extraction"]["detected_vin"] = "1M8GDM9AXKP042788"
        put(s, "attachment", key, a)
        s.commit()
    assert draft(c, first, key).json()["detail"]["code"] == "vehicle_mismatch"
    assert (
        c.post("/api/capture-drafts/" + d.json()["id"] + "/confirm").json()["detail"]["code"]
        == "vehicle_mismatch"
    )


def test_same_vehicle_other_date_is_review_only_and_dealer_scope_is_enforced():
    c = client()
    first, _ = vehicle_pair()
    key = upload(c, encoded(picture(713)))
    assert draft(c, first, key, "2026-11-14").status_code == 200
    d = draft(c, first, key).json()
    assert [f["code"] for f in d["integrity"]["flags"]] == ["prior_date_image"]
    assert c.post("/api/capture-drafts/" + d["id"] + "/confirm").status_code == 200
    other = TestClient(app)
    other.cookies.set(
        "bt_session",
        _sign_session({"role": "manager", "dealer": "other", "expires_at": time.time() + 100}),
    )
    assert (
        other.get(
            f"/api/attachments/{key}/integrity?visit_id={first}&reading_date=2026-11-16"
        ).status_code
        == 404
    )
    assert other.post("/api/capture-drafts/" + d["id"] + "/confirm").status_code == 404


def test_additive_vin_seed_is_valid_synthetic_and_does_not_overwrite():
    with Session(engine) as s:
        before = get(s, "vehicle", "vision-27")
        count = len(all_records(s, "vehicle"))
    assert before["vin"].startswith("SYNTH") and valid(before["vin"])
    assert before["stock"] == "EV-2427" and before["provenance"] == "Demo fixture"
    assert date.fromisoformat(before["in_service"]) < date(2026, 11, 16)
    seed_vision_example()
    with Session(engine) as s:
        assert get(s, "vehicle", "vision-27") == before
        assert len(all_records(s, "vehicle")) == count


def test_cluster_flags_persist_without_blocking_confirmation_or_leaking_to_sales():
    c = client()
    first, _ = vehicle_pair()
    attachment = upload(c, encoded(picture(3813)))
    with Session(engine) as s:
        source = get(s, "attachment", attachment)
        source["latest_analysis"] = "cluster-test-run"
        put(s, "attachment", attachment, source)
        put(
            s,
            "vision_run",
            "cluster-test-run",
            {
                "attachment": attachment,
                "provider": "synthetic-test",
                "candidate": {},
                "provenance": {"rule_version": "test-only"},
                "lamps": {
                    "detections": [
                        {"label": "master_warning", "score": 0.9, "bbox": [0, 0, 0.1, 0.1]}
                    ],
                    "provenance": {"rule_version": "synthetic-test"},
                },
                "odometer": {"value": 100, "unit": "mi"},
            },
        )
        s.commit()
    proposed = draft(c, first, attachment).json()
    assert {f["code"] for f in proposed["integrity"]["flags"]} == {"lamp_visible", "cluster_typed"}
    saved = c.post("/api/capture-drafts/" + proposed["id"] + "/confirm")
    assert saved.status_code == 200, saved.text
    assert saved.json()["reading"]["integrity"]["flags"] == proposed["integrity"]["flags"]
    c.post("/api/session", json={"role": "sales"})
    assert "lamp_visible" not in c.get("/api/vehicles/" + first).text
