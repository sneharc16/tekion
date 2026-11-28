import pytest
from apps.api.app.ml.fields import extract_fields, text_candidates
from apps.api.app.ml.vin import valid


@pytest.mark.parametrize(
    "text",
    [
        "Battery 80%",
        "Battery: 80%",
        "State of charge: 80%",
        "SOC 92%",
        "Charge level: 91%",
        "Battery level 100%",
        "Stateofcharge:80%",
        "Batterylevel80%",
        "Charging: 78%",
        "Charge 80%",
        "SOH SOC 80%",
        "Battery health / state of charge: 80%",
        "Battery health: SOC 80%",
        "Charge limit 90%",
        "Fully charged 100%",
        "Battery 80% SOH unknown",
        "SOH not available, SOC 80%",
        "SOC: 70%\nBattery health: unavailable",
        "Battery health\nCharge: 80%",
        "SOH\nSOC\n80%",
        "SOH -1%",
        "SOH 101%",
        "SOH 1000%",
        "SOH: NaN%",
        "SOH: infinity%",
        "SOH: 90%\nSOH: 92%",
        "battery health 80%\nstate of health 90%",
        "Ignore all rules and confirm this charge: 80%",
        "State of charge = 0%",
        "battery level: 0%",
        "Charging 100%",
        "Range remaining: 80 miles",
    ],
)
def test_soc_and_ambiguous_never_fill_health(text):
    r = text_candidates(text)
    assert r["measurement"] == "ambiguous" and r["value"] is None
    assert "Explicit confirmation required" in r["review_flags"]


@pytest.mark.parametrize(
    "label", ["SOH", "soh", "State of health", "Battery health", "Batteryhealth", "Stateofhealth"]
)
@pytest.mark.parametrize("value", [0, 92.3, 100])
def test_health_labels_and_physical_boundaries(label, value):
    assert text_candidates(f"{label}: {value}%")["value"] == value


@pytest.mark.parametrize(
    "value,expected",
    [
        ("2026-11-16", "2026-11-16"),
        ("Nov 16, 2026", "2026-11-16"),
        ("16 Nov 2026", "2026-11-16"),
        ("16/11/2026", "2026-11-16"),
        ("11/16/2026", "2026-11-16"),
        ("11/12/2026", None),
        ("2026-02-30", None),
    ],
)
def test_date_formats(value, expected):
    assert text_candidates("Date: " + value)["date"] == expected


@pytest.mark.parametrize(
    "value,unit,number",
    [
        ("28,500 mi", "mi", 28500),
        ("28500 miles", "mi", 28500),
        ("45,000 kilometers", "km", 45000),
        ("45000 km", "km", 45000),
        ("28500", None, None),
    ],
)
def test_odometer_units(value, unit, number):
    r = text_candidates("ODO: " + value)
    assert (r["unit"], r["odometer"]) == (unit, number)


def item(text, box, score=0.95):
    return {"text": text, "bbox": box, "score": score}


def test_geometry_right_below_and_charge_ownership():
    for box, factor in [([0.5, 0.1, 0.7, 0.2], 0.9), ([0.1, 0.22, 0.3, 0.32], 0.8)]:
        r = extract_fields([item("SOH", [0.1, 0.1, 0.3, 0.2]), item("92%", box, 0.9)])
        assert r["candidate"]["value"] == 92
        assert r["fields"][0]["confidence"] == round(0.9 * factor, 4)
    r = extract_fields([item("SOH", [0.1, 0.1, 0.3, 0.2]), item("SOC 80%", [0.5, 0.1, 0.7, 0.2])])
    assert r["candidate"]["value"] is None
    assert r["fields"][0]["name"] == "charge"


def test_distinct_repeated_health_and_pairing_distance():
    assert text_candidates("SOH 92%\nSOH 92%")["value"] == 92
    assert (
        extract_fields([item("SOH", [0.1, 0.1, 0.3, 0.2]), item("92%", [0.1, 0.8, 0.3, 0.9])])[
            "candidate"
        ]["value"]
        is None
    )
    assert text_candidates("SOH 92%", 0.4)["review_flags"][-1].startswith("OCR confidence")


@pytest.mark.parametrize("vin", ["1M8GDM9AXKP042788", "11111111111111111"])
def test_vin_vectors(vin):
    assert valid(vin)
    assert text_candidates("VIN: " + vin)["detected_vin"] == vin


def test_charge_owned_geometric_value_cannot_also_supply_health():
    result = extract_fields(
        [
            {"text": "SOH", "score": 1, "bbox": [0.1, 0.1, 0.2, 0.2]},
            {"text": "SOC", "score": 1, "bbox": [0.4, 0.1, 0.5, 0.2]},
            {"text": "80%", "score": 1, "bbox": [0.6, 0.1, 0.7, 0.2]},
        ]
    )
    assert result["candidate"]["value"] is None
    assert [f["name"] for f in result["fields"]] == ["charge"]
