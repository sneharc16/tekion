"""Shared body authentication for the team's vision service; no secret in responses."""

import hashlib
import hmac
import math
import time


def signature(secret, timestamp, body):
    return hmac.new(
        secret.encode(),
        (timestamp + "." + hashlib.sha256(body).hexdigest()).encode(),
        hashlib.sha256,
    ).hexdigest()


def authenticated(secret, timestamp, supplied, body, clock=None):
    if len(secret) < 32 or not timestamp or not supplied:
        return False
    try:
        when = float(timestamp)
        if not math.isfinite(when) or abs((time.time() if clock is None else clock) - when) > 300:
            return False
    except ValueError:
        return False
    return hmac.compare_digest(signature(secret, timestamp, body), supplied)
