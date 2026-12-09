"""ISO 3779 / 49 CFR 565 check digit; validity is not vehicle verification."""

import re

VERSION = "vin-check-v1"
WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2)
VALUES = dict(
    zip(
        "ABCDEFGHJKLMNPRSTUVWXYZ",
        (1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4, 5, 7, 9, 2, 3, 4, 5, 6, 7, 8, 9),
    )
)


def check_digit(vin):
    vin = vin.upper()
    if not re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", vin):
        return None
    total = sum((int(c) if c.isdigit() else VALUES[c]) * w for c, w in zip(vin, WEIGHTS)) % 11
    return "X" if total == 10 else str(total)


def valid(vin):
    return (
        isinstance(vin, str) and check_digit(vin) is not None and vin.upper()[8] == check_digit(vin)
    )
