# VoltVault Council

VoltVault Council is a deterministic, read-only advisory review for the synthetic dealership demo. Stakeholder agents argue from typed facts, a verifier rejects unsupported claims, and a grounded argumentation judge resolves the remaining arguments. There is no voting. Only the manager decides.

The goal is to make tradeoffs explicit, not claim that debate improves accuracy. Research has found debate can cause conformity or lower performance: Smit et al., “Should we be going MAD?” (2023), https://arxiv.org/abs/2311.17371; Wynn, Satija and Hadfield, “Talk Isn't Always Cheap” (2025), https://arxiv.org/abs/2509.05396. Council uses blind initial positions, fixed round limits, typed evidence, verification and a deterministic judge.

Council is integrated with the existing vehicle response. It has no separate Council REST API, run-history persistence, settings mutation API or server-audited feedback. Manager feedback is browser-local and labelled. Technicians receive only a sanitized test request where evidence is limited. Sales and buyer reports receive no Council output.

No optional LLM runs. No model confirms a reading, changes an appraisal, edits policy or publishes a report. VoltVault is an independent Tek-Qubit concept with synthetic stock; no Tekion endorsement or private integration is claimed.
