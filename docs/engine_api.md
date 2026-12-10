# Engine API (handover to integration)

All functions are pure; no I/O except `loader.py`. Import from `engine/`.

| Need | Call | Returns |
|---|---|---|
| Load data | `loader.load_json(path)` / `load_csv(partners, flows, evidence)` | `(net, evidence)`; raises `ValueError` on bad input |
| Parse scenario | `service.config_from_dict(dict)` | `Config` (validated) |
| Network + assessments | `r = engine.run(net, evidence, cfg)`; `service.result_to_dict(r, cfg)` | JSON-safe: ranking, per-partner probs/confidence/risk/propagated_risk/missing_evidence/explanation/recommended_action, dependents |
| Downstream for one partner | `engine.upgrade_impact(pid, r["dependents"], r["assessments"])` | list of `{partner_id, status, p_vulnerable}` |
| Ask next | `engine.ask_next(net, evidence, cfg, top=10)` | list of dicts (partner_id, target, evidence_type, uncertainty_reduction, effort, score, why) |
| What-if mandate | `service.what_if(net, evidence, cfg, {"tiers":[1],"deadline_years":5,"compliance":0.8})` | dict: totals, residual share, newly_compliant, cannot_meet_deadline, breaks, top_k before/after |
| Sensitivity | `engine.sensitivity(net, evidence, cfg, n=30)` | stability per partner, top_k_overlap |
| Assumptions panel | `service.assumptions(cfg)` | all priors, likelihoods, weights, tau, scenario |

Data shapes: `Partner(id, name, tier 1-3, migration_time_years, flows[])`, `Flow(id, type, to, lifetime_years, weight, criticality)`,
`Evidence(partner_id, type tls_scan|attestation|questionnaire, target kem|sig, value, reliability, age_years)`.
Evidence values: tls_scan/kem classical|hybrid; tls_scan/sig classical|pqc; attestation and questionnaire classical|migrating|pqc.
Flow types: signed_bill_of_lading, certificate_of_origin, quality_record, device_identity, partner_api.

Adding evidence (portal): append an `Evidence` and call `run` again; the engine is stateless, so C owns storage.
Performance: `run` ~10 ms for 50 partners; `ask_next` with 1000 worlds well under a second.
