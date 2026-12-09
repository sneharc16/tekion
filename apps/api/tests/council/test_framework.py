import pytest
from apps.api.app.council.framework import grounded, framework


@pytest.mark.parametrize(
    "edges,expected",
    [
        ([], {"a": "IN", "b": "IN", "c": "IN"}),
        ([("a", "b"), ("b", "c")], {"a": "IN", "b": "OUT", "c": "IN"}),
        ([("a", "b"), ("b", "a")], {"a": "UNDEC", "b": "UNDEC", "c": "IN"}),
        ([("a", "b"), ("b", "c"), ("c", "a")], {"a": "UNDEC", "b": "UNDEC", "c": "UNDEC"}),
        ([("a", "a")], {"a": "UNDEC", "b": "IN", "c": "IN"}),
        ([("a", "b"), ("b", "c"), ("c", "b")], {"a": "IN", "b": "OUT", "c": "IN"}),
    ],
)
def test_grounded_textbook_frameworks(edges, expected):
    assert grounded(["c", "a", "b"], edges) == expected
    assert grounded(["a", "b", "c"], list(reversed(edges))) == expected


def test_preferences_and_strict_undercut():
    target = {"id": "a", "verified": True, "weight": 5, "strict": False, "conclusion": {}}
    attack = {
        "id": "b",
        "verified": True,
        "weight": 1,
        "strict": False,
        "conclusion": {"attacks_argument_id": "a"},
    }
    assert framework([target, attack])[0] == {"a": "IN", "b": "IN"}
    attack["strict"] = True
    assert framework([target, attack])[0] == {"a": "OUT", "b": "IN"}
