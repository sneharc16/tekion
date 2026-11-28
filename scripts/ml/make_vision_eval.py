"""Seeded synthetic image benchmark; never represents real dealer diagnostic data."""

import argparse
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]


def generate(n, seed):
    rng = random.Random(seed)
    out = ROOT / "data/vision-eval/synthetic"
    out.mkdir(parents=True, exist_ok=True)
    fonts = [
        p
        for p in [
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/System/Library/Fonts/Supplemental/Courier New.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        ]
        if p.is_file()
    ]
    records = []
    for i in range(n):
        kind = ["health", "charge", "both", "multiple", "bare", "vin"][i % 6]
        health = rng.randint(75, 99)
        charge = rng.randint(20, 100)
        odo = rng.randrange(15000, 95000, 500)
        unit = "km" if i % 3 == 0 else "mi"
        date_text = ["2026-11-16", "Nov 16, 2026", "16 Nov 2026", "16/11/2026", "11/12/2026"][i % 5]
        lines = ["SYNTHETIC SAMPLE - NOT AN OEM REPORT"]
        if kind in ("health", "both", "vin", "multiple"):
            lines.append(f"Battery health: {health}%")
        if kind in ("charge", "both"):
            lines.append(f"State of charge: {charge}%")
        if kind == "bare":
            lines.append(f"Battery: {charge}%")
        if kind == "multiple":
            lines.append(f"SOH: {health - 5}%")
        lines.extend([f"Date: {date_text}", f"Odometer: {odo:,} {unit}"])
        if kind == "vin":
            lines.append("VIN: 1M8GDM9AXKP042788")
        image = Image.new("RGB", (1200, 680), "#ecefeb" if i % 2 else "#ffffff")
        d = ImageDraw.Draw(image)
        font = (
            ImageFont.truetype(str(fonts[i % len(fonts)]), 32 + (i % 3) * 3)
            if fonts
            else ImageFont.load_default(size=34)
        )
        for line_index, line in enumerate(lines):
            d.text((35 + (i % 4) * 9, 25 + line_index * 86), line, font=font, fill="#15231c")
        aug = ["none", "rotate", "blur", "glare", "dark", "jpeg", "moire", "perspective"][i % 8]
        if aug == "rotate":
            image = image.rotate(rng.uniform(-8, 8), fillcolor="white")
        elif aug == "blur":
            image = image.filter(ImageFilter.BoxBlur(rng.uniform(2, 5)))
        elif aug == "glare":
            patch = Image.new("RGB", image.size, "white")
            mask = Image.new("L", image.size, 0)
            ImageDraw.Draw(mask).ellipse((rng.randint(0, 600), 100, 1000, 500), fill=180)
            mask = mask.filter(ImageFilter.GaussianBlur(60))
            image = Image.composite(patch, image, mask)
        elif aug == "dark":
            image = ImageEnhance.Brightness(image).enhance(0.25)
        elif aug == "moire":
            d = ImageDraw.Draw(image)
            for y in range(0, 680, 5):
                d.line((0, y, 1200, y), fill="#999999", width=1)
        elif aug == "perspective":
            image = image.transform(
                image.size,
                Image.Transform.PERSPECTIVE,
                (1, 0.04, 0, 0.02, 1, 0, 0.00005, 0.00002),
                fillcolor="white",
            )
        # All cases include a JPEG compression stressor; no output is an OEM certificate.
        path = out / f"{i:04d}.jpg"
        image.save(path, quality=rng.randint(35, 90))
        records.append(
            {
                "id": i,
                "file": path.name,
                "kind": kind,
                "augmentation": aug,
                "blurred": aug == "blur",
                "split": "calibration" if i % 5 == 0 else "test",
                "expected": {
                    "value": health if kind in ("health", "both", "vin") else None,
                    "date": None if i % 5 == 4 else "2026-11-16",
                    "odometer": odo,
                    "unit": unit,
                    "detected_vin": "1M8GDM9AXKP042788" if kind == "vin" else None,
                },
                "scene": "charge_screen" if kind in ("charge", "bare") else "diagnostic_screen",
            }
        )
    (out / "labels.json").write_text(
        json.dumps(
            {
                "label": "Synthetic evaluation only; not real-world accuracy",
                "seed": seed,
                "records": records,
            },
            indent=2,
        )
        + "\n"
    )
    fixture = ROOT / "apps/api/tests/fixtures/vision/images"
    fixture.mkdir(exist_ok=True)
    for entry in records[:10]:
        # Small, watermarked fixtures only; full benchmark remains ignored.
        image = Image.open(out / entry["file"])
        image.thumbnail((600, 340))
        image.save(fixture / entry["file"], quality=70)
    print(f"Generated {len(records)} synthetic cases (seed {seed}); 10 small test images retained.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=300)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    generate(args.n, args.seed)
