# Council guardrail traceability

Build 1 implements the pure review engine. Interface and persistence requirements are not implied by passing engine tests. All named tests live under apps/api/tests/council unless noted.

| Id | Guardrail | Code | Named test | Build 1 status |
| --- | --- | --- | --- | --- |
| G1 | No council writes | package import boundary, frozen facts | test_council_modules_cannot_import_storage_or_routes; test_no_writes_and_deterministic_output | Pass |
| G2 | Closed actions | actions, verifier, judge | test_missing_premise_menu_and_old_pack; test_no_writes_and_deterministic_output | Pass |
| G3 | Dollar provenance | casefile, verifier, actions | test_valid_measurement_and_traceable_number; test_non_dollar_fact_cannot_be_rendered_as_dollars | Pass for core; VoI follows |
| G4 | Charge never health | casefile, verifier | test_forbidden_offer_premises[charge-charge-80-G4] | Pass |
| G5 | Absence never discount | verifier, seller mandate | test_forbidden_offer_premises[absence-no_eligible_readings-True-G5] | Pass |
| G6 | Context not measurement | verifier | test_forbidden_offer_premises[context-cohort_interval-value2-G6] | Pass (parametrized test) |
| G7 | Shadow not decision | verifier | test_forbidden_offer_premises[shadow-mean_today-95-G7] | Pass |
| G8 | Integrity first | actions candidate hard filter | test_unknown_valuation_and_hard_integrity_candidates | Pass |
| G9 | Current pack only | casefile, verifier | test_only_eligible_current_pack_health_becomes_measurement; test_missing_premise_menu_and_old_pack | Pass |
| G10 | Manager privacy | no app surface yet | pending integration test | Build 3 |
| G11 | Bounded rounds | config, protocol | test_bounded_filibuster_and_impersonation | Pass; core timing saved |
| G12 | Anti-conformity | blind filing, revise_position | test_blind_first_round_receives_only_case; test_position_change_requires_in_attack | Pass |
| G13 | Determinism | canonical facts, sorted filings | test_agent_and_reading_order_invariance | Pass (Hypothesis) |
| G14 | Injection resistance | allowlisted casefile, no prose channel | test_free_text_injection_never_enters_case_or_changes_decision; test_attack_target_relevance_and_applicability | Pass |
| G15 | Advisory labels | judge result | test_no_writes_and_deterministic_output | Core pass; surfaces Build 3 |
| G16 | Reasoned human override | unchanged appraisal; Council feedback not exposed | pending local-feedback test | Build 3; server feedback removed by owner |
| G17 | Staleness | case_file.sha256 | test_hash_changes_on_reading_valuation_policy_and_integrity | Core pass; stale UI Build 3 |
| G18 | Golden engine unchanged | unchanged domain.py | apps/api/tests/test_engine_snapshot.py::test_engine_v1_golden | 26 cases pass |

Core timing: [core-timing.json](core-timing.json), 26 synthetic seeded cases on this local CPU; excludes the forthcoming VoI and counterfactual work. Preferred-extension search is omitted: grounded labelling determines decisions. No voting, LLM, write, report or offer action occurs inside the package.

## Build 2 extensions

- G1/G18: hypothetical_offer calls the unchanged domain functions on reconstructed typed data. test_hypothetical_offer_uses_unchanged_engine_and_does_not_mutate passes; 26 golden cases remain unchanged.
- G3: computed scenario costs/losses become derived policy facts with source case hash and rule version. test_voi_nonnegative_deterministic_and_noise_reduces_information and test_counterfactuals_are_actual_reruns_and_dormant_voi pass.
- G5/G6/G7: test_shadow_only_belief_does_not_become_vehicle_measurement passes.
- G8: test_counterfactual_retains_unresolved_integrity and test_reading_trial_reuse_cannot_rely_even_with_corroboration pass.
- G9: test_reading_trial_foreign_pack_or_id_rejected passes.
- G11: full local review timing including VoI plus 13 reruns across 26 synthetic cases saved in build2-scenarios.json; maximum 151.24 ms in this run, below one second.
- G16/G17 and role integration still await Build 3. No server Council persistence was added.
