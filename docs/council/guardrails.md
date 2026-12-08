# Council guardrail traceability

| Id | Enforcement | Named test/evidence | Status |
|---|---|---|---|
| G1 | Pure package; immutable facts | test_council_modules_cannot_import_storage_or_routes; test_no_writes_and_deterministic_output | Pass |
| G2 | Closed menu | test_missing_premise_menu_and_old_pack | Pass |
| G3 | Typed amount provenance | test_valid_measurement_and_traceable_number; test_non_dollar_fact_cannot_be_rendered_as_dollars | Pass |
| G4 | Charge cannot support health | test_forbidden_offer_premises | Pass |
| G5 | Absence cannot discount | test_forbidden_offer_premises | Pass |
| G6 | Context cannot justify offers | test_forbidden_offer_premises | Pass |
| G7 | Shadow remains advisory | test_forbidden_offer_premises; test_shadow_only_belief_does_not_become_vehicle_measurement | Pass |
| G8 | Unresolved integrity removes offers | test_unknown_valuation_and_hard_integrity_candidates; test_reading_trial_reuse_cannot_rely_even_with_corroboration | Pass |
| G9 | Current pack only | test_only_eligible_current_pack_health_becomes_measurement; test_missing_premise_menu_and_old_pack | Pass |
| G10 | Staff allowlist | test_technician_request_is_sanitized_and_sales_summary_omits_council; sales browser flow | Pass for response fields; technician browser switch not verified |
| G11 | Three rounds, bounded filings | test_bounded_filibuster_and_impersonation | Pass |
| G12 | Blind positions, evidence-gated changes | test_blind_first_round_receives_only_case; test_position_change_requires_in_attack | Pass |
| G13 | Deterministic input/order | test_agent_and_reading_order_invariance | Pass |
| G14 | Free text cannot control arguments | test_free_text_injection_never_enters_case_or_changes_decision; test_attack_target_relevance_and_applicability | Pass |
| G15 | Advisory label | test_no_writes_and_deterministic_output; manager Council browser flow | Pass |
| G16 | Reason before disagreement | manager Council browser flow | Pass; localStorage only, not dealer audit |
| G17 | Case-file hash | test_hash_changes_on_reading_valuation_policy_and_integrity | Partial; read response recalculates, no persisted run/staleness audit |
| G18 | Engine unchanged | test_engine_v1_golden (26 cases) | Pass |

The requested full casebook, red-team unchanged-rate report and decision-quality simulation are not implemented. Council remains an independent hackathon prototype, not a security certification.
