"""Private detector review flags. These never change measurement eligibility."""

import math
from pydantic import BaseModel, Field, ConfigDict

VERSION = "cluster-review-v1"
LAMPS = {
    "anti_lock_braking": "Anti-lock braking",
    "braking_system_issue": "Braking system warning",
    "charging_system_issue": "Charging system warning",
    "check_engine": "Check engine",
    "esp": "Stability control",
    "engine_overheating": "Engine overheating warning",
    "low_engine_oil": "Low engine oil warning",
    "low_tire_pressure": "Low tire pressure warning",
    "master_warning": "Master warning",
    "srs_airbag": "Airbag warning",
    "ev_system_warning": "EV system warning",
    "reduced_power": "Reduced power warning",
    "hv_battery_temperature": "High-voltage battery temperature warning",
}
EV_LAMPS = {"ev_system_warning", "reduced_power", "hv_battery_temperature"}


class Detection(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="ignore")
    label: str = Field(max_length=80)
    score: float = Field(ge=0, le=1)
    bbox: list[float] = Field(min_length=4, max_length=4)


def validated_task(value):
    if not isinstance(value, dict):
        raise ValueError("Invalid detector result")
    status = value.get("status", "model_not_installed")
    if status not in {"review", "not_found", "model_not_installed", "unavailable"}:
        raise ValueError("Invalid detector status")
    rows = value.get("detections", [])
    if not isinstance(rows, list) or len(rows) > 100:
        raise ValueError("Too many detector proposals")
    detections = []
    for row in rows:
        item = Detection.model_validate(row).model_dump()
        x0, y0, x1, y1 = item["bbox"]
        if not all(math.isfinite(x) and 0 <= x <= 1 for x in item["bbox"]) or not (
            x0 < x1 and y0 < y1
        ):
            raise ValueError("Invalid detector box")
        detections.append(item)
    result = {"status": status, "detections": detections}
    if value.get("synthetic") is True:
        result["synthetic"] = True
        result["message"] = (
            "Synthetic-trained prototype; real-photo accuracy has not been evaluated."
        )
    if value.get("value") is not None:
        number = value["value"]
        if (
            not isinstance(number, (float, int))
            or not math.isfinite(number)
            or not 0 <= number <= 2000000
        ):
            raise ValueError("Invalid detector odometer")
        result.update(
            value=number, unit=value.get("unit") if value.get("unit") in {"mi", "km"} else None
        )
    if isinstance(value.get("provenance"), dict):
        result["provenance"] = value["provenance"]
    return result


def review_flags(run, draft, readings):
    flags = []
    for item in run.get("lamps", {}).get("detections", []):
        if item["label"] not in LAMPS:
            continue
        message = f"{LAMPS[item['label']]} lamp may be visible in the cluster photo. Inspect before appraisal."
        if item["label"] in EV_LAMPS:
            message += " Arrange a qualified EV diagnostic inspection."
        flags.append(
            {
                "code": "lamp_visible",
                "message": message,
                "provenance": run.get("lamps", {}).get("provenance"),
            }
        )
    odo = run.get("odometer", {})
    if odo.get("value") is not None:
        if odo.get("unit") not in {"mi", "km"}:
            flags.append(
                {
                    "code": "cluster_unit",
                    "message": "Cluster distance unit not visible; verify the unit",
                }
            )
        else:
            miles = odo["value"] * (0.621371192237334 if odo["unit"] == "km" else 1)
            highest = max(
                (r.get("miles", 0) for r in readings if r.get("state") == "confirmed"), default=0
            )
            if miles < highest:
                flags.append(
                    {
                        "code": "cluster_history",
                        "message": "Photo odometer is below this vehicle's highest confirmed odometer",
                    }
                )
            typed = draft.get("odometer")
            if typed is not None and draft.get("unit") in {"mi", "km"}:
                typed *= 0.621371192237334 if draft["unit"] == "km" else 1
                if abs(miles - typed) > max(100, abs(typed) * 0.01):
                    flags.append(
                        {
                            "code": "cluster_typed",
                            "message": "Photo odometer differs from the entered odometer; check both values",
                        }
                    )
    if run.get("lamps", {}).get("synthetic") or run.get("odometer", {}).get("synthetic"):
        for flag in flags:
            flag["message"] = "Synthetic-trained prototype: " + flag["message"]
    return flags
