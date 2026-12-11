# Quantum-Readiness Network Map

Prototype for **Code Red 2026, Unisys PS 03: Quantum-Readiness Network Map**.

An organisation relies on a network of suppliers and partners whose systems it cannot inspect. Its signed records
(bills of lading, certificates of origin, quality records, device identities, partner APIs) may need to stay
trustworthy for 10 to 30 years, while a quantum computer that breaks today's cryptography may arrive inside that
window. This tool **assesses, ranks and visualises quantum-readiness across the supplier network using limited and
incomplete information**, says how confident it is, and tells a non-expert who to act on first.

> **All data is synthetic** (40 generated partners). All probabilities and weights are expert judgement, not learned
> from real data. The ranking has **not** been validated on real supply chains.

## How it meets the brief

| Requirement in the brief | What the prototype does |
|---|---|
| Assess readiness from incomplete data | Evidence (public scan, attestation, questionnaire) is combined with visible priors into probabilities of *vulnerable / transitioning / ready*, separately for **signatures** (FIPS 204/205 context) and **key exchange** (FIPS 203 context). Missing evidence is never guessed. |
| Rank by record lifetime, flows, migration difficulty | Risk per partner sums over the flows it serves (five flow types), each with its own record lifetime, volume, criticality, and the partner's migration time, tested against a quantum-arrival scenario (record lifetime + migration time > years to a quantum computer). |
| Confidence on every assessment | Every partner has a confidence score from evidence coverage, freshness and sharpness. Low-confidence partners are drawn dashed and faded on the map and list their missing evidence. |
| Non-expert network view with downstream effects | Interactive supplier map (risk colour, tier size). Selecting a partner shows its **dependents** and **propagated risk** (exposure inherited from upstream suppliers). |
| Prioritisation answers | **Top-5 priorities** with plain-English actions; **Ask next** ranks which evidence to request from whom; **upgrade impact** shows which counterparties are affected if a partner upgrades; **What-if mandate** simulates requiring tiers to be post-quantum-ready by a deadline. |

Success criteria: uncertainty handling, prioritisation logic and non-expert usability are demonstrated in the app.
**Ranking accuracy is not demonstrated here**: no benchmark against ground truth is included (see Limitations).

## Run it

Requires Python 3.10 or newer.

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

Open http://localhost:8000. State is kept in memory; **Reset data** restores the original dataset.

Tests:
```
python -m pytest test_api.py -q        # API smoke test
cd engine && python -m pytest -q       # engine, loader and service tests
```

## Demo walkthrough (about 5 minutes)

1. The map: faded, dashed partners are ones we know little about (we say so).
2. Move the quantum-timeline slider or presets: risk colours and the top 5 change.
3. Open the top-ranked partner: probabilities, plain-English explanation, missing evidence, dependents.
4. **Ask next**: which evidence from which partner would most reduce uncertainty about the ranking.
5. Add that evidence in the form: confidence and risk change are shown before and after.
6. Look at the partner's dependents and their upgrade-impact status.
7. Run the **What-if mandate**; open **Sensitivity** and **Assumptions** to see the model's weak points.

## How it works

- **Evidence to probabilities.** Per partner and per target (signature, key exchange): log p(state) = log prior(tier)
  + sum of reliability x log likelihood(evidence), then a sharpening exponent (tau). Likelihood tables, priors and
  reliabilities are assumptions shown in the Assumptions tab.
- **Confidence** = (1 - normalised entropy) x evidence-type coverage x freshness.
- **Risk** per flow: probability that record lifetime + migration time exceeds the quantum-arrival time (triangular
  distribution set by the slider), weighted by flow volume and criticality, normalised across the network.
- **Downstream:** propagated risk of v = 1 - (1 - risk of v) x product over upstream suppliers u of
  (1 - alpha x flow share x risk of u).
- **Ask next:** Monte Carlo over worlds drawn from each partner's posterior; it scores evidence by expected reduction
  in uncertainty about who is in the top 5, divided by effort.
- **Sensitivity:** priors and reliabilities are perturbed by +/-30% and the top 5 re-ranked.

## API

All endpoints accept optional scenario parameters (`z_min`, `z_mode`, `z_max`, `tau`).

| Endpoint | Purpose |
|---|---|
| `GET /api/network` | Ranking, per-partner assessments, partners, edges, top 5 |
| `GET /api/partner/{id}` | Assessment, flows, evidence, dependents and upgrade impact |
| `GET /api/ask-next` | Ranked evidence requests |
| `POST /api/evidence` | Add evidence (validated); returns before/after |
| `POST /api/what-if` | Mandate simulation |
| `GET /api/sensitivity` | Top-5 stability under perturbed assumptions |
| `GET /api/assumptions` | All assumption tables |
| `POST /api/reset` | Reload original data |

## Project structure

```
engine/   stateless Python engine, loader (JSON/CSV), service layer, synthetic world generator, tests
app/      FastAPI backend (main.py) and the single-file UI (static/index.html)
data/     sample_network.json (synthetic, 40 partners)
docs/     project plan PDF and engine API notes
```

To use real or organiser-supplied data, replace `data/sample_network.json` (or load CSV through `engine/loader.py`).
Partner, flow and evidence formats are described in `docs/engine_api.md`.

## Limitations (please read)

- **Synthetic data only.** Generated by a simple stub; in this sample the ranking is driven mostly by flow weights and
  record lifetimes, so evidence changes it less than it would in real data.

