"""Explicit offline-input preparation. Never called by application runtime."""

import csv
import hashlib
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import httpx

ROOT = Path(__file__).resolve().parents[2]
CITIES = {
    "mild": (37.77, -122.42, "San Francisco"),
    "hot": (33.45, -112.07, "Phoenix"),
    "cold": (44.98, -93.27, "Minneapolis"),
    "chicago": (41.88, -87.63, "Chicago"),
}


def fetch(url, params=None):
    if os.getenv("DATA_MODE") != "live":
        raise SystemExit(
            "Input download requires explicit DATA_MODE=live; fixture mode makes no network calls"
        )
    for attempt in range(3):
        try:
            response = httpx.get(url, params=params, timeout=30, follow_redirects=False)
            response.raise_for_status()
            if len(response.content) > 10 * 1024 * 1024:
                raise ValueError("Input exceeds 10 MB")
            return response
        except (httpx.TransportError, httpx.HTTPStatusError):
            if attempt == 2:
                raise
            time.sleep(0.5 * 2**attempt)


def main():
    cached = ROOT / "ml/cohort/inputs.json"
    if cached.is_file():
        manifest = json.loads(cached.read_text())
        for entry in [*manifest["climates"].values(), *manifest["profiles"].values()]:
            if hashlib.sha256((ROOT / entry["file"]).read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("Cached input changed; review before downloading replacements")
        licenses(manifest)
        print("Reused hash-verified cached cohort inputs")
        return
    manifest = {
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "climates": {},
        "profiles": {},
    }
    directory = ROOT / "ml/cohort"
    for key, (lat, lon, city) in CITIES.items():
        path = directory / "climates" / (key + ".csv")
        url = "https://archive-api.open-meteo.com/v1/archive"
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": "2025-01-01",
            "end_date": "2025-12-31",
            "hourly": "temperature_2m",
            "timezone": "UTC",
        }
        response = fetch(url, params)
        data = response.json()
        values, times = data["hourly"]["temperature_2m"], data["hourly"]["time"]
        if (
            len(values) != 8760
            or len(times) != 8760
            or data["hourly_units"]["temperature_2m"] != "°C"
        ):
            raise ValueError("Expected one non-leap year of hourly Celsius temperatures")
        with path.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Time_s", "Temperature_C"])
            for hour, (temperature, stamp) in enumerate(zip(values, times)):
                if not isinstance(temperature, (int, float)) or not -80 <= temperature <= 70:
                    raise ValueError("Missing or invalid climate value")
                if (
                    datetime.fromisoformat(stamp) - datetime(2025, 1, 1)
                ).total_seconds() != hour * 3600:
                    raise ValueError("Non-hourly climate timeline")
                writer.writerow([hour * 3600, temperature])
        manifest["climates"][key] = {
            "city": city,
            "file": str(path.relative_to(ROOT)),
            "source_url": str(response.url),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "year": 2025,
            "attribution": "Open-Meteo historical weather / underlying reanalysis data",
            "note": "Ambient temperature proxy, not measured pack temperature or vehicle lifetime climate",
        }
        print("Fetched climate " + key, flush=True)
    commit = fetch("https://api.github.com/repos/NatLabRockies/BLAST-Lite/commits/main").json()[
        "sha"
    ]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Invalid source revision")
    manifest["profile_source_revision"] = commit
    for name in ["personal_ev_smallbatt.csv", "personal_ev_largebatt.csv"]:
        relative = "examples/application profiles/Electric vehicle/" + name
        url = (
            "https://raw.githubusercontent.com/NatLabRockies/BLAST-Lite/"
            + commit
            + "/"
            + quote(relative)
        )
        response = fetch(url)
        rows = list(csv.DictReader(io.StringIO(response.text)))
        if not rows or not {"Time_s", "SOC"} <= rows[0].keys():
            raise ValueError("Unexpected BLAST EV profile format; inspect before conversion")
        path = directory / "profiles" / name
        path.write_bytes(response.content)
        manifest["profiles"][name] = {
            "file": str(path.relative_to(ROOT)),
            "source_url": url,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "license": "BLAST-Lite repository BSD-3-Clause; preserve LICENSE/NOTICE",
        }
    (directory / "inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")
    licenses(manifest)


def licenses(manifest):
    for name in ("LICENSE", "NOTICE"):
        path = ROOT / "ml/cohort/profiles" / ("BLAST-" + name)
        if not path.is_file():
            url = (
                "https://raw.githubusercontent.com/NatLabRockies/BLAST-Lite/"
                + manifest["profile_source_revision"]
                + "/"
                + name
            )
            path.write_bytes(fetch(url).content)


if __name__ == "__main__":
    main()
