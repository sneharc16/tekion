"""Architecture guardrails remain executable as the council grows."""

import ast
from pathlib import Path
from apps.api.app.council import config


def test_council_modules_cannot_import_storage_or_routes():
    directory = Path(__file__).parents[2] / "app/council"
    for path in directory.rglob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [n.name for n in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module or "", *[n.name for n in node.names]]
            else:
                continue
            assert not any(
                set(m.split(".")) & {"store", "main", "sqlalchemy", "requests", "httpx"}
                for m in modules
            ), path


def test_council_budget_constants_and_advisory_are_explicit():
    assert config.MAX_ROUNDS == 3
    assert config.MAX_AGENT_ARGUMENTS == 8
    assert config.MAX_ARGUMENTS == 200
    assert config.ADVISORY == "Advisory. The decision is yours."


def test_existing_staff_allowlist_keeps_council_private_by_role():
    from apps.api.app.security import staff_summary

    payload = {
        "id": "synthetic-vehicle",
        "vin": "SYNTHETICVIN",
        "stock": "EV-2401",
        "assessment": {"last": None},
        "readings": [],
        "events": [],
        "activity": [],
        "decisions": [],
        "council_review": {"decision": {"amount": 9999}},
        "council_trials": {"reading": {"decision": {"amount": 9999}}},
        "council_request": {
            "test": "independent capacity test",
            "reason": "Limited evidence.",
            "needed": True,
        },
    }
    manager = staff_summary(payload, "manager")
    assert manager["council_review"]["decision"]["amount"] == 9999
    technician = staff_summary(payload, "technician")
    assert technician["council_request"]["test"] == "independent capacity test"
    sales = staff_summary(payload, "sales")
    assert (
        "council_review" not in sales
        and "council_trials" not in sales
        and "council_request" not in sales
    )


def test_technician_request_is_sanitized_and_sales_summary_omits_council():
    from apps.api.app.security import staff_summary

    payload = {
        "id": "vehicle",
        "vin": "SYNTHETICVIN",
        "assessment": {"last": None},
        "readings": [],
        "events": [],
        "activity": [],
        "decisions": [],
        "council_review": {"decision": {"amount": 12345}},
        "council_request": {
            "test": "independent capacity test",
            "reason": "Limited evidence.",
            "needed": True,
        },
    }
    technician = staff_summary(payload, "technician")
    assert technician["council_request"] == {
        "test": "independent capacity test",
        "reason": "Limited evidence.",
    }
    assert "council_review" not in technician and "council_trials" not in technician
    sales = staff_summary(payload, "sales")
    assert all(k not in sales for k in ("council_request", "council_review", "council_trials"))
