"""Seeded walk-forward synthetic experiment, not real vehicle calibration."""

import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apps.api.app.domain import assess  # noqa: E402
from apps.api.app.ml.kalman import estimate  # noqa: E402
from apps.api.app.ml.config import KALMAN, KALMAN_VERSION  # noqa: E402

LABEL = "Synthetic backtest. Validates internal consistency under stated assumptions, not real-world calibration."
SCALES = {
    "Independent test": 0.75,
    "OEM diagnostic tool": 1.0,
    "OEM dashboard": 1.5,
    "Manual transcription": 2.0,
}


def trajectories(n, seed, cohort=None):
    rng = random.Random(seed)
    origin = date(2020, 1, 1)
    for trajectory in range(n):
        a, b = rng.uniform(1.5, 3.0), rng.uniform(0.5, 1.8)
        curve = rng.choice(list(cohort["rows"].values()))["p50"] if cohort else None
        age = rng.uniform(0.5, 3.0)
        rows, truth, jumps = [], [], False
        for index in range(rng.randint(1, 6)):
            when = origin + timedelta(days=round(age * 365.25))
            age = (when - origin).days / 365.25
            if curve is not None:
                month = min(180, age * 12)
                left = int(month)
                health = 100 * (
                    curve[left] + (month - left) * (curve[min(180, left + 1)] - curve[left])
                )
            else:
                health = max(0, 100 - a * math.sqrt(age) - b * age)
            source = rng.choice(list(SCALES))
            student_t = rng.gauss(0, 1) / math.sqrt(rng.gammavariate(2, 2) / 4)
            observation = health + student_t * SCALES[source]
            jumped = rng.random() < 0.05
            if jumped:
                observation += rng.uniform(3, 6)
                jumps = True
            if rng.random() < 0.02:
                observation = float(str(max(0, min(99, round(observation)))).zfill(2)[::-1])
            rows.append(
                {
                    "id": f"{trajectory}:{index}",
                    "pack": "original",
                    "state": "confirmed",
                    "measurement": "health",
                    "basis": "usable capacity",
                    "source": source,
                    "value": observation,
                    "date": str(when),
                    "miles": round(age * 12000),
                }
            )
            truth.append(health)
            age += rng.uniform(0.3, 1.2)
        yield origin, rows, truth, jumps


def summarize(rows):
    if not rows:
        return {
            "n": 0,
            "coverage": None,
            "coverage_noisy": None,
            "mean_width": None,
            "mae_truth": None,
            "mae_noisy": None,
        }
    return {
        "n": len(rows),
        **{
            key: mean(r[key] for r in rows)
            for key in ("coverage", "coverage_noisy", "mean_width", "mae_truth", "mae_noisy")
        },
    }


def run(n, seed, cohort=None):
    overall, by_count, robustness = (
        defaultdict(list),
        defaultdict(lambda: defaultdict(list)),
        defaultdict(list),
    )
    omitted = defaultdict(int)
    samples = 0
    for origin, rows, truth, has_jump in trajectories(n, seed, cohort):
        for k in range(1, len(rows)):
            target = date.fromisoformat(rows[k]["date"])
            v1 = assess(rows[:k], "original", target)
            v2 = estimate(rows[:k], "original", target, v1, str(origin))
            models = {
                "interval-v1": (v1["interval"], mean(v1["interval"]) if v1["interval"] else None),
                "kalman-v2 80%": (v2.get("interval80"), v2.get("mean_today")),
                "kalman-v2 95%": (v2.get("interval95"), v2.get("mean_today")),
            }
            samples += 1
            for name, (bounds, centre) in models.items():
                if bounds is None:
                    omitted[name] += 1
                    continue
                lo, hi = bounds
                result = {
                    "coverage": int(lo <= truth[k] <= hi),
                    "coverage_noisy": int(lo <= rows[k]["value"] <= hi),
                    "mean_width": hi - lo,
                    "mae_truth": abs(centre - truth[k]),
                    "mae_noisy": abs(centre - rows[k]["value"]),
                }
                overall[name].append(result)
                by_count[str(k)][name].append(result)
                if has_jump:
                    robustness[name].append(result)
    return {
        "label": LABEL,
        "status": "synthetic_evaluated",
        "seed": seed,
        "trajectories": n,
        "samples": samples,
        "generator": "BLAST-Lite cohort-v1 p50 scenario curves"
        if cohort
        else "parametric h(t)=100-a*sqrt(t)-b*t; no cohort artifact used",
        "cohort_artifact_sha256": hashlib.sha256(
            json.dumps(cohort, sort_keys=True).encode()
        ).hexdigest()
        if cohort
        else None,
        "generator_parameters": {
            "a": [1.5, 3.0],
            "b": [0.5, 1.8],
            "noise": "Student-t df=4",
            "source_scales": SCALES,
            "jump_probability_per_reading": 0.05,
            "transcription_probability": 0.02,
        },
        "protocol": "Estimate at the next reading date using only earlier readings; score against true health and next noisy observation. Vehicle pack start is supplied to shadow. Invalid source percentages retain existing eligibility exclusions.",
        "config_version": KALMAN_VERSION,
        "config": KALMAN,
        "overall": {name: summarize(values) for name, values in overall.items()},
        "by_evidence_count": {
            count: {name: summarize(values) for name, values in models.items()}
            for count, models in sorted(by_count.items())
        },
        "trajectories_with_jumps": {name: summarize(values) for name, values in robustness.items()},
        "omitted_insufficient_evidence": dict(omitted),
        "real_dealer_evaluation": "Not yet evaluated",
        "lab_cell_evaluation": "Not yet evaluated",
    }


def plot(result, target):
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib-cache"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(result["overall"])
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    for ax, key, title in zip(
        axes,
        ["coverage", "mean_width", "mae_truth"],
        [
            "Empirical truth coverage (%)",
            "Mean interval width (pp)",
            "Centre error against truth (pp)",
        ],
    ):
        vals = [result["overall"][name][key] * (100 if key == "coverage" else 1) for name in names]
        bars = ax.bar(range(len(names)), vals, color=["#394c44", "#138267", "#80bdaa"])
        ax.set_xticks(range(len(names)), ["Decision v1", "Shadow 80%", "Shadow 95%"], fontsize=9)
        ax.set_title(title, fontsize=11)
        ax.set_ylim(0, 100 if key == "coverage" else max(vals) * 1.25)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(
        f"Synthetic walk-forward backtest · {result['trajectories']:,} trajectories · seed {result['seed']}",
        fontsize=13,
    )
    fig.text(
        0.5,
        0.02,
        "Internal consistency under stated assumptions. Not real-world calibration.",
        ha="center",
        fontsize=10,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.93))
    fig.savefig(target, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--generator", choices=["auto", "parametric", "cohort"], default="auto")
    args = parser.parse_args()
    if not 1 <= args.n <= 100000:
        parser.error("n must be between 1 and 100000")
    cohort_path = ROOT / "apps/api/app/ml/artifacts/cohort_v1.json"
    cohort = None
    if args.generator != "parametric" and cohort_path.is_file():
        cohort = json.loads(cohort_path.read_text())
    elif args.generator == "cohort":
        parser.error("Generate the cohort artifact first")
    result = run(args.n, args.seed, cohort)
    result.update(
        generated_at=datetime.now(timezone.utc).isoformat(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        git_revision=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
    )
    target = ROOT / "docs/ml/backtest.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    artifact = ROOT / "apps/api/app/ml/artifacts/backtest_summary.json"
    artifact.parent.mkdir(exist_ok=True)
    artifact.write_text(target.read_text())
    plot(result, target.with_suffix(".png"))
    print(json.dumps(result["overall"], indent=2))
