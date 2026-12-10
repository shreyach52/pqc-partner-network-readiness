# PQC partner-network readiness

Quantum-readiness assessment, ranking and visualisation for a supplier network with incomplete evidence.

- `engine/` stateless engine (evidence -> probabilities -> risk -> downstream -> ask-next -> sensitivity), synthetic test world, tests
- `docs/` project plan PDF

Run tests: `cd engine && python -m pytest -q`
Entry point: `engine.run(net, evidence, cfg)`. All data is synthetic.
