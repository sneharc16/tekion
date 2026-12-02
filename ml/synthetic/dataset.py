"""Seeded original dashboard drawings. Synthetic only, not OEM lamp training data."""

import io
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SCENES = (
    "diagnostic_screen",
    "instrument_cluster",
    "charge_screen",
    "printed_report",
    "vin_label",
    "underbody",
    "other",
)
LAMPS = ("master_warning", "charging_system_issue", "low_tire_pressure")


def font(size):
    # Pillow's bundled font avoids proprietary assets and makes generation portable.
    return ImageFont.load_default(size=size)


def icon(label, size, color, rng):
    im = Image.new("RGB", (size, size), (15, 20, 24))
    d = ImageDraw.Draw(im)
    u = size / 64

    def xy(values):
        return tuple(round(x * u) for x in values)

    width = max(2, round(rng.uniform(2.5, 4) * u))
    if label == "master_warning":
        d.line(xy((32, 6, 58, 53, 6, 53, 32, 6)), fill=color, width=width)
        d.line(xy((32, 22, 32, 37)), fill=color, width=width)
        d.ellipse(xy((30, 43, 34, 47)), fill=color)
    elif label == "charging_system_issue":
        d.rectangle(xy((7, 19, 57, 48)), outline=color, width=width)
        d.rectangle(xy((14, 14, 23, 19)), fill=color)
        d.rectangle(xy((41, 14, 50, 19)), fill=color)
        d.line(xy((16, 30, 16, 39)), fill=color, width=width)
        d.line(xy((11, 35, 21, 35)), fill=color, width=width)
        d.line(xy((41, 35, 50, 35)), fill=color, width=width)
    elif label == "low_tire_pressure":
        d.arc(xy((9, 5, 55, 57)), 10, 170, fill=color, width=width)
        d.line(xy((9, 25, 9, 38)), fill=color, width=width)
        d.line(xy((55, 25, 55, 38)), fill=color, width=width)
        d.line(xy((32, 17, 32, 33)), fill=color, width=width)
        d.ellipse(xy((30, 39, 34, 43)), fill=color)
    else:
        # Negative illuminated controls are not all blank patches.
        for _ in range(rng.randint(1, 4)):
            x, y = rng.randint(6, 30), rng.randint(6, 30)
            d.rectangle(
                xy((x, y, x + rng.randint(8, 22), y + rng.randint(6, 19))),
                outline=color,
                width=width,
            )
    return im.rotate(rng.uniform(-5, 5), fillcolor=(15, 20, 24))


def distort(im, rng):
    im = ImageEnhance.Brightness(im).enhance(rng.uniform(0.7, 1.2))
    if rng.random() < 0.3:
        im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.15, 0.7)))
    output = io.BytesIO()
    im.save(output, format="JPEG", quality=rng.randint(65, 95))
    return Image.open(io.BytesIO(output.getvalue())).convert("RGB")


def draw(index, seed):
    rng = random.Random(seed * 1000003 + index)
    scene = SCENES[index % len(SCENES)]
    w, h = rng.choice([(800, 480), (960, 600), (900, 540)])
    im = Image.new("RGB", (w, h), (rng.randint(9, 25), rng.randint(14, 30), rng.randint(18, 34)))
    d = ImageDraw.Draw(im)
    health, charge = rng.randint(72, 99), rng.randint(15, 99)
    odo, unit = rng.randint(12000, 120000), rng.choice(["mi", "km"])
    objects = []
    if scene == "instrument_cluster":
        for cx in [w * 0.23, w * 0.77]:
            radius = rng.randint(100, 130)
            box = (cx - radius, h * 0.39 - radius, cx + radius, h * 0.39 + radius)
            d.arc(box, 125, 415, fill=(150, 175, 180), width=5)
            d.text((cx - 30, h * 0.36), str(rng.randint(0, 120)), font=font(45), fill="white")
        x, y, bw, bh = int(w * 0.34), int(h * 0.55), int(w * 0.32), 68
        d.rounded_rectangle((x, y, x + bw, y + bh), radius=5, fill=(205, 225, 210))
        d.text((x + 12, y + 10), f"{odo:,} {unit}", font=font(30), fill=(16, 24, 20))
        objects.append({"label": "odometer", "bbox": [x, y, x + bw, y + bh]})
        for j, label in enumerate(rng.sample(LAMPS, rng.randint(0, 3))):
            size = rng.randint(50, 70)
            x, y = int(w * 0.3 + j * w * 0.16), int(h * 0.76)
            patch = icon(label, size, rng.choice([(250, 180, 35), (240, 90, 40)]), rng)
            im.paste(patch, (x, y))
            objects.append({"label": label, "bbox": [x, y, x + size, y + size]})
    elif scene in {"diagnostic_screen", "printed_report", "charge_screen"}:
        paper = scene == "printed_report"
        x, y = (int(w * 0.15), 30) if paper else (35, 35)
        right = int(w * 0.85) if paper else w - 35
        d.rectangle((x, y, right, h - 50), fill=(247, 245, 237) if paper else (35, 48, 55))
        ink = (25, 35, 30) if paper else (225, 239, 233)
        if scene == "charge_screen":
            d.text((x + 20, y + 20), "CHARGING", font=font(32), fill=ink)
            d.rounded_rectangle(
                (x + 20, y + 95, right - 20, y + 175), radius=12, outline=(60, 210, 140), width=5
            )
            d.rectangle(
                (x + 28, y + 103, x + 28 + (right - x - 56) * charge / 100, y + 167),
                fill=(50, 160, 120),
            )
            lines = [f"State of charge: {charge}%", "Charge limit: 90%"]
        else:
            d.text(
                (x + 20, y + 20),
                "CAPACITY TEST" if paper else "DIAGNOSTIC",
                font=font(30),
                fill=ink,
            )
            lines = [
                f"Battery health: {health}%",
                f"Odometer: {odo:,} {unit}",
                "Date: Nov 16, 2026",
            ]
            if not paper:
                lines.append(f"SOC: {charge}%")
        for j, line in enumerate(lines):
            d.text(
                (x + 20, y + (205 if scene == "charge_screen" else 85) + j * 62),
                line,
                font=font(28),
                fill=ink,
            )
        if paper:
            for yy in range(int(h * 0.72), h - 75, 12):
                d.line((x + 20, yy, right - 20, yy), fill=(100, 110, 105))
    elif scene == "vin_label":
        d.rectangle((70, 100, w - 70, h - 100), fill=(242, 242, 235))
        d.text((90, 120), "VIN: SYNTH0009T0000027", font=font(30), fill="black")
        x = 95
        while x < w - 100:
            width = rng.randint(1, 6)
            d.rectangle((x, 190, x + width, h - 130), fill="black")
            x += width + rng.randint(2, 7)
    elif scene == "underbody":
        for x in range(90, w - 60, 70):
            d.line((x, 70, x, h - 85), fill=(110, 115, 120), width=7)
        d.rectangle((60, 60, w - 60, h - 70), outline=(160, 165, 160), width=12)
        for _ in range(14):
            x, y = rng.randint(70, w - 70), rng.randint(70, h - 80)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(185, 190, 190))
    else:
        for _ in range(12):
            x, y = rng.randint(10, w - 100), rng.randint(15, h - 120)
            d.ellipse(
                (x, y, x + rng.randint(15, 90), y + rng.randint(15, 90)),
                fill=tuple(rng.randint(30, 220) for _ in range(3)),
            )
    # Every scene has the same notice, so watermark presence cannot predict the class.
    ImageDraw.Draw(im).text(
        (15, h - 28), "SYNTHETIC SAMPLE - NOT AN OEM REPORT", font=font(16), fill=(140, 150, 150)
    )
    return distort(im, rng), {
        "scene": scene,
        "objects": objects,
        "odometer": odo if scene == "instrument_cluster" else None,
        "unit": unit,
        "health": health if scene in {"diagnostic_screen", "printed_report"} else None,
    }
