# PQC partner-network readiness (Code Red 2026, Unisys PS 03)

Quantum-readiness assessment, ranking and visualisation for a supplier network with incomplete evidence.

- `engine/` Role A: stateless engine, service layer (config, JSON, assumptions, what-if), loader, synthetic test world, tests
- see `docs/engine_api.md` for the integration contract
- `docs/` project plan PDF

Run tests: `cd engine && python -m pytest -q`
Entry point: `engine.run(net, evidence, cfg)`. All data is synthetic.
