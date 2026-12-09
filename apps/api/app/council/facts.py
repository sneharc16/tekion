"""Frozen typed evidence. No arbitrary narrative or mutable application records."""

import hashlib
import json
import math
from dataclasses import dataclass
from functools import cached_property
from types import MappingProxyType
from collections.abc import Mapping

KINDS = frozenset(
    {
        "measurement",
        "charge",
        "absence",
        "assessment",
        "appraisal",
        "shadow",
        "context",
        "warranty",
        "integrity",
        "policy",
        "valuation",
        "identity",
    }
)


def freeze(value):
    if isinstance(value, Mapping):
        return MappingProxyType({str(k): freeze(v) for k, v in sorted(value.items())})
    if isinstance(value, (list, tuple)):
        return tuple(freeze(v) for v in value)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Nonfinite fact")
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    raise ValueError("Unsupported fact type")


def thaw(value):
    if isinstance(value, Mapping):
        return {k: thaw(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return [thaw(v) for v in value]
    return value


def canonical(value):
    return json.dumps(thaw(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Fact:
    kind: str
    name: str
    value: object
    unit: str | None
    as_of: str
    subject_id: str
    source: str
    provenance: object
    tier: int = 0

    def __post_init__(self):
        if self.kind not in KINDS or not 0 <= self.tier <= 5:
            raise ValueError("Invalid fact contract")
        object.__setattr__(self, "value", freeze(self.value))
        object.__setattr__(self, "provenance", freeze(self.provenance))

    @cached_property
    def id(self):
        return "F" + digest([self.kind, self.name, self.subject_id])[:20]

    def data(self):
        return {
            "id": self.id,
            **{key: thaw(getattr(self, key)) for key in self.__dataclass_fields__},
        }


@dataclass(frozen=True)
class CaseFile:
    vehicle_id: str
    pack: str
    as_of: str
    facts: tuple[Fact, ...]
    version: str = "case-file-v1"

    def __post_init__(self):
        ordered = tuple(sorted(self.facts, key=lambda f: f.id))
        if len({f.id for f in ordered}) != len(ordered):
            raise ValueError("Duplicate fact identity")
        object.__setattr__(self, "facts", ordered)

    def data(self):
        return {
            "version": self.version,
            "vehicle_id": self.vehicle_id,
            "pack": self.pack,
            "as_of": self.as_of,
            "facts": [f.data() for f in self.facts],
        }

    @property
    def sha256(self):
        return digest(self.data())

    def find(self, name, default=None):
        return next((f.value for f in self.facts if f.name == name), default)

    def select(self, kind=None, name=None):
        return tuple(
            f
            for f in self.facts
            if (kind is None or f.kind == kind) and (name is None or f.name == name)
        )

    def by_id(self, fact_id):
        return next((f for f in self.facts if f.id == fact_id), None)
