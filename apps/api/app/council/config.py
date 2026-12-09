"""Versioned Council design assumptions; separate from the appraisal policy."""

VERSION = "council-config-v1"
SCHEMES_VERSION = "schemes-v1"
JUDGE_VERSION = "judge-v1"
ADVISORY = "Advisory. The decision is yours."
MAX_ROUNDS = 3
MAX_AGENT_ARGUMENTS = 8
MAX_ARGUMENTS = 200
# Evidence ordering, not calibrated reliability probabilities.
SOURCE_TIERS = {
    "Independent test": 5,
    "OEM diagnostic tool": 4,
    "Third-party scan tool log": 3,
    "OEM dashboard": 2,
    "Manual transcription": 1,
}
