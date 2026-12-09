from copy import deepcopy
from datetime import date
import pytest

from .conftest import vehicle, case_for
from apps.api.app.council.voi import compute_voi, with_voi
from apps.api.app.council.hypothetical import hypothetical_offer, hypothetical_case
from apps.api.app.council.review import review
from apps.api.app.council.trial import run_trial
from apps.api.app.domain import assess, appraisal, POLICY
from apps.api.app.council.protocol import run_council


def shadow_case(mean=90, variance=16, included="no", readings=None):
    return case_for(
        vehicle(
            readings=readings,
            included=included,
            shadow={
                "status": "estimated",
                "raw": {"mean": mean, "covariance": [variance, 0, 1]},
                "mean_today": mean,
                "interval80": [80, 100],
                "interval95": [70, 100],
                "agreement": "partial",
                "rate_basis": "observations and prior",
            },
        )
    )


def test_no_belief_is_not_computable():
    assert compute_voi(case_for())["status"] == "not_computable"


@pytest.mark.parametrize("included,variance", [("yes", 16), ("no", 0)])
def test_zero_value_for_fixed_offers_or_certain_belief(included, variance):
    result = compute_voi(shadow_case(variance=variance, included=included))
    assert result["evsi"] == 0
    assert result["p_decision_changes"] == 0


def test_voi_nonnegative_deterministic_and_noise_reduces_information():
    case = shadow_case()
    precise = compute_voi(case, 0.75)
    noisy = compute_voi(case, 5)
    assert precise == compute_voi(case, 0.75)
    assert precise["evsi"] >= noisy["evsi"] >= 0
    assert 0 <= precise["p_decision_changes"] <= 1
    enriched = with_voi(case, precise)
    assert enriched.find("evsi") == precise["evsi"]
    assert enriched.select(name="evsi")[0].provenance["case_file_sha256"] == case.sha256


def test_hypothetical_offer_uses_unchanged_engine_and_does_not_mutate(case):
    before = case.data()
    offer = hypothetical_offer(case, 94)
    from apps.api.app.council.hypothetical import readings_from, hypothetical_reading

    rows = readings_from(case) + [hypothetical_reading(case, 94)]
    expected = appraisal(
        assess(rows, case.pack, date.fromisoformat(case.as_of)),
        case.find("base_value"),
        "no",
        POLICY,
    )
    assert offer["interval"] == expected["interval"]
    assert case.data() == before


def test_counterfactual_retains_unresolved_integrity():
    v = vehicle()
    v["readings"][-1]["integrity"] = {"flags": [{"code": "cross_vehicle_image"}]}
    case = case_for(v)
    changed = hypothetical_case(case, 94)
    assert changed.find("unresolved_used_integrity") is True
    assert run_council(changed)["decision"]["action"] not in {
        "offer_low",
        "offer_mid",
        "offer_high",
    }


def test_counterfactuals_are_actual_reruns_and_dormant_voi():
    c = shadow_case()
    result = review(c)
    assert result["input_case_file_sha256"] == c.sha256
    for point in result["counterfactuals"]["transitions"]:
        changed = hypothetical_case(c, point["health"])
        assert changed.find("evsi") is None
        actual = run_council(changed)
        assert actual["decision"]["action"] == point["action"]
        assert actual["decision"]["amount"] == point["amount"]


def test_shadow_only_belief_does_not_become_vehicle_measurement():
    c = shadow_case(readings=[])
    r = review(c, False)
    assert r["decision"]["action"] not in {"offer_low", "offer_mid", "offer_high"}
    assert c.find("health_interval") is None
    assert not c.select(kind="measurement")


def trial_vehicle(*, flag=None, corroborated=False, charge=False):
    v = vehicle()
    row = deepcopy(v["readings"][-1])
    row.update(id="dispute", value=92, date="2026-10-01")
    if flag:
        row["integrity"] = {"flags": [{"code": flag}]}
    if charge:
        row["measurement"] = "charge"
    v["readings"] = [row]
    v["shadow"] = {"status": "estimated", "innovations": [{"id": "dispute", "flagged": True}]}
    if corroborated:
        v["readings"].append(
            {**row, "id": "independent", "date": "2026-11-01", "source": "Independent test"}
        )
    return v


def test_reading_trial_recalibration_jump():
    result = run_trial(case_for(trial_vehicle()), "dispute")
    assert result["decision"]["action"] == "retest_before_relying"
    assert any(a["agent"] == "defense" for a in result["arguments"])


def test_reading_trial_corroborated_outlier_can_stand():
    result = run_trial(case_for(trial_vehicle(corroborated=True)), "dispute")
    assert result["decision"]["action"] == "rely_on_reading"
    assert result["decision"]["dissent"]


def test_reading_trial_reuse_cannot_rely_even_with_corroboration():
    result = run_trial(
        case_for(trial_vehicle(flag="cross_vehicle_image", corroborated=True)), "dispute"
    )
    assert result["decision"]["action"] == "retest_before_relying"


def test_reading_trial_charge_proposes_correction_not_health():
    result = run_trial(case_for(trial_vehicle(charge=True)), "dispute")
    assert result["decision"]["action"] == "propose_supersession_review"
    assert result["decision"]["amount"] is None


def test_reading_trial_foreign_pack_or_id_rejected(case):
    with pytest.raises(ValueError):
        run_trial(case, "other-pack-reading")


def test_council_seeds_additive_and_current_clock():
    from sqlalchemy.orm import Session
    from apps.api.app.store import engine, seed_council_examples, get, all_records, today, migrate

    migrate()
    seed_council_examples()
    with Session(engine) as s:
        before = [deepcopy(get(s, "vehicle", f"council-{i}")) for i in (28, 29)]
        readings = [r for r in all_records(s, "reading") if r["vehicle"] == "council-28"]
        assert len(readings) == 1
        assert (today() - date.fromisoformat(readings[0]["date"])).days == 450
    seed_council_examples()
    with Session(engine) as s:
        assert [get(s, "vehicle", f"council-{i}") for i in (28, 29)] == before
