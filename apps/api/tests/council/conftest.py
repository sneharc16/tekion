import json
from copy import deepcopy
from pathlib import Path

import pytest
from apps.api.app.council.casefile import build_case_file
from apps.api.app.domain import POLICY

GOLDEN = json.loads((Path(__file__).parents[1] / "golden/engine_v1.json").read_text())


def vehicle(readings=None, **extra):
    v = deepcopy(GOLDEN["cases"][0]["vehicle"])
    v.update(readings=deepcopy(GOLDEN["cases"][0]["readings"] if readings is None else readings))
    v.update(extra)
    return v


def case_for(v=None, **kwargs):
    v = vehicle() if v is None else v
    return build_case_file(
        v,
        v,
        kwargs.get("policy", POLICY),
        kwargs.get("council_policy"),
        kwargs.get("today", "2026-11-16"),
    )


@pytest.fixture
def case():
    return case_for()
