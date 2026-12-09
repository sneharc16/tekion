"""Watermarked synthetic identity matching the additive vision-27 seed."""

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import qrcode

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apps.api.app.ml.vin import check_digit  # noqa: E402

base = "SYNTH0000T0000027"
vin = base[:8] + check_digit(base) + base[9:]
im = Image.new("RGB", (1100, 520), "white")
draw = ImageDraw.Draw(im)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 34)
except OSError:
    font = ImageFont.load_default(size=34)
for index, text in enumerate(
    ["SYNTHETIC SAMPLE — NOT AN OEM LABEL", "Stock EV-2427 · Demo fixture", "VIN: " + vin]
):
    draw.text((30, 25 + 60 * index), text, font=font, fill="#143d32")
qr = qrcode.make(vin).convert("RGB").resize((260, 260))
im.paste(qr, (30, 220))
im.save(ROOT / "data/seed/sample-vin.png")
print(vin)
