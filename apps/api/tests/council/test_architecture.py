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
