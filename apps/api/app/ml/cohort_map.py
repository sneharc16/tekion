"""Explicit scenario mappings, not claims about installed chemistry or suppliers."""

# No reviewed per-trim chemistry records yet. Keep every match visibly provisional.
PROXIES = {
    ("Chevrolet", "Bolt EV"): "nmc622",
    ("Chevrolet", "Bolt EUV"): "nmc622",
    ("Ford", "Mustang Mach-E"): "nmc622",
    ("Hyundai", "Ioniq 5"): "nmc622",
}


def proxy_for(vehicle):
    return {
        "key": PROXIES.get((vehicle.get("make"), vehicle.get("model")), "nmc622"),
        "label": "Generic NMC cell-model proxy",
        "basis": "unverified proxy",
        "matched_year": vehicle.get("year"),
        "note": "Year/trim-specific chemistry and cell supplier are not verified",
    }
