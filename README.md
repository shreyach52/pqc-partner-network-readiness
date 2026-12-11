# PQC Partner-Network Readiness Prototype

Plain web prototype over the existing synthetic quantum-readiness engine (`engine/`).
All data is synthetic and model assumptions are expert judgement.

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

Open http://localhost:8000 in a browser.

## Test

```bash
pytest test_api.py
```
