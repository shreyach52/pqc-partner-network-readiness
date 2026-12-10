# PQC Partner-Network Readiness

Quantum-readiness assessment, ranking and visualisation for a supplier network with incomplete evidence.

## Project structure

- `engine/` — Role A: stateless readiness engine, service layer (configuration, JSON serialisation, assumptions and what-if analysis), data loader, synthetic test world and tests.
- `docs/` — project plan, engine API documentation, formula slide and Q&A preparation.
- See `docs/engine_api.md` for the engine integration contract.

## Engine workflow

Evidence → Probabilities → Risk Assessment → Downstream Impact → Ask Next → Sensitivity Analysis.

## Running tests

```bash
cd engine
python -m pytest -q
```

## Entry point

```python
engine.run(net, evidence, cfg)
```

All project data is synthetic and intended for testing and demonstration.