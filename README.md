# PQC partner-network readiness (Code Red 2026, Unisys PS 03)

Quantum-readiness assessment, ranking and visualisation for a supplier network with incomplete evidence.

- `engine/` Role A: stateless engine, synthetic test world, JSON/CSV loader, tests
- `docs/` project plan PDF

Run tests: `cd engine && python -m pytest -q`
Entry point: `engine.run(net, evidence, cfg)`. All data is synthetic.
