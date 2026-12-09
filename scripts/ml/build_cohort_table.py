"""Offline BLAST-Lite simulations. Output is scenario context, never VIN health."""

import argparse
import hashlib
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib-cache"))
MODELS = {
    "nmc622": "Nmc622_Gr_DENSO50Ah_Battery",
    "nmc811": "Nmc811_GrSi_LGMJ1_4Ah_Battery",
    "nca": "Nca_Gr_Panasonic3Ah_Battery",
    "lfp": "Lfp_Gr_250AhPrismatic",
}


def main(smoke=False):
    try:
        import numpy as np
        import pandas as pd
        from blast import models
        from blast.utils.functions import scale_vehicle_profile_to_annual_efcs
    except ImportError as exc:
        raise SystemExit(
            "Install BLAST-Lite==1.1.3 and setuptools==75.6.0 in a separate Python 3.12 environment"
        ) from exc
    if version("BLAST-Lite") != "1.1.3":
        raise SystemExit("This builder requires the inspected BLAST-Lite 1.1.3 API")
    inputs = json.loads((ROOT / "ml/cohort/inputs.json").read_text())
    for entry in [*inputs["climates"].values(), *inputs["profiles"].values()]:
        if hashlib.sha256((ROOT / entry["file"]).read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit("Source input hash mismatch: " + entry["file"])
    started = time.perf_counter()
    rows, cases, failures = {}, [], []
    # Unlike assemble_one_year_input in 1.1.3 (360-day resampling), explicitly preserve 365 days.
    t = np.arange(0, 365 * 86400 + 3600, 3600, dtype=float)
    months = np.arange(181) * 365 / 12
    for chemistry, class_name in MODELS.items():
        for climate, entry in inputs["climates"].items():
            temperatures = pd.read_csv(ROOT / entry["file"])["Temperature_C"].to_numpy()
            temperatures = np.r_[temperatures, temperatures[0]]
            for miles in [8000, 12000, 20000]:
                curves = []
                for profile_name, range_per_efc in [
                    ("personal_ev_smallbatt.csv", 150),
                    ("personal_ev_largebatt.csv", 300),
                ]:
                    case = {
                        "chemistry": chemistry,
                        "climate": climate,
                        "annual_miles": miles,
                        "profile": profile_name,
                    }
                    try:
                        profile = pd.read_csv(ROOT / inputs["profiles"][profile_name]["file"])[
                            ["Time_s", "SOC"]
                        ]
                        desired = miles / range_per_efc
                        profile = scale_vehicle_profile_to_annual_efcs(profile, desired)
                        period = float(profile["Time_s"].iloc[-1])
                        soc = np.interp(np.mod(t, period), profile["Time_s"], profile["SOC"])
                        soc[-1] = soc[0]
                        cell = getattr(models, class_name)()
                        cell.simulate_battery_life(
                            {"Time_s": t, "SOC": soc, "Temperature_C": temperatures},
                            threshold_time=15,
                        )
                        days, q = cell.stressors["t_days"], cell.outputs["q"]
                        if not np.isfinite(q).all() or days[-1] < months[-1]:
                            raise ValueError("Nonfinite or incomplete simulation")
                        sampled = np.interp(months, days, q)
                        envelope = np.minimum.accumulate(np.clip(sampled, 0, 1))
                        curves.append(envelope)
                        cases.append(
                            dict(
                                case,
                                model=class_name,
                                targeted_annual_efc=desired,
                                resampled_annual_efc=float(np.abs(np.diff(soc)).sum() / 2),
                                min_raw_capacity=float(min(q)),
                                max_raw_capacity=float(max(q)),
                                envelope_adjusted_months=int(
                                    np.sum(np.abs(sampled - envelope) > 1e-10)
                                ),
                            )
                        )
                    except (ValueError, TypeError, FloatingPointError, IndexError) as exc:
                        failures.append(dict(case, reason=str(exc)))
                    print(f"Simulated {chemistry}/{climate}/{miles}/{profile_name}", flush=True)
                    if smoke:
                        print(
                            json.dumps(
                                {
                                    "cases": cases,
                                    "failures": failures,
                                    "seconds": time.perf_counter() - started,
                                },
                                indent=2,
                            )
                        )
                        return
                if len(curves) == 2:
                    quantiles = np.quantile(np.stack(curves), [0.1, 0.5, 0.9], axis=0)
                    rows[f"{chemistry}:{climate}:{miles}"] = {
                        name: [round(float(v), 4) for v in quantiles[index]]
                        for index, name in enumerate(["p10", "p50", "p90"])
                    }
    result = {
        "version": "cohort-v1",
        "status": "simulated",
        "blast_version": version("BLAST-Lite"),
        "model_classes": MODELS,
        "months": list(range(181)),
        "rows": rows,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "script_git_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "inputs": inputs,
        "assumptions": [
            "Cell-model proxies, not validated vehicle-pack predictions or measured VIN health",
            "p10/p50/p90 describe spread across two illustrative duty-profile scenarios, not calibrated population percentiles",
            "150/300 miles per equivalent full cycle are small/large scenario assumptions, not OEM rated ranges",
            "Hourly resampling changes actual cycle throughput; achieved EFCs are recorded in cohort-build.json",
            "Ambient temperature proxies pack temperature; dealer climate does not establish vehicle lifetime climate",
            "Monthly curves use an explicitly bounded monotone capacity envelope; raw extrema and adjusted month counts are recorded",
            "15-year extrapolation exceeds the underlying short-duration laboratory data",
        ],
    }
    summary = {
        "label": "Offline BLAST-Lite scenario simulations; not vehicle validation",
        "models": MODELS,
        "completed_cases": len(cases),
        "failed_cases": failures,
        "seconds": time.perf_counter() - started,
        "cases": cases,
    }
    (ROOT / "docs/ml/cohort-build.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    if failures or len(rows) != 48:
        raise SystemExit(
            "Incomplete grid: cohort-build.json records failures; no runtime artifact published"
        )
    target = ROOT / "apps/api/app/ml/artifacts/cohort_v1.json"
    encoded = json.dumps(result, separators=(",", ":"), allow_nan=False)
    if len(encoded.encode()) >= 300000:
        raise SystemExit("Artifact exceeds 300 KB budget")
    target.write_text(encoded + "\n")
    print(f"Saved {len(rows)} rows, {len(encoded.encode())} bytes", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run one real simulation without writing a runtime artifact",
    )
    main(parser.parse_args().smoke)
