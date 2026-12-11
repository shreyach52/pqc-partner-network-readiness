from fastapi.testclient import TestClient
from app.main import app


def test_api_smoke():
    client = TestClient(app)

    r_home = client.get("/")
    assert r_home.status_code == 200

    r_net = client.get("/api/network?z_min=7.5&z_mode=15&z_max=24")
    assert r_net.status_code == 200
    net_data = r_net.json()
    assert len(net_data["partners"]) == 40
    assert len(net_data["top5"]) == 5
    pid = net_data["top5"][0]

    r_partner = client.get(f"/api/partner/{pid}")
    assert r_partner.status_code == 200
    p_data = r_partner.json()
    assert p_data["partner"]["id"] == pid
    assert "probs" in p_data["assessment"]
    assert "dependents" in p_data and "upstream" in p_data

    r_ask = client.get("/api/ask-next")
    assert r_ask.status_code == 200
    ask_items = r_ask.json()
    assert len(ask_items) == 8

    low_pid = min(net_data["assessments"], key=lambda k: net_data["assessments"][k]["confidence"])
    r_ev = client.post(
        "/api/evidence",
        json={
            "partner_id": low_pid,
            "type": "attestation",
            "target": "kem",
            "value": "pqc",
            "reliability": 0.9,
            "age_years": 0.0,
        },
    )
    assert r_ev.status_code == 200
    ev_data = r_ev.json()
    assert ev_data["after"]["confidence"] > ev_data["before"]["confidence"]

    r_bad = client.post(
        "/api/evidence",
        json={"partner_id": low_pid, "type": "tls_scan", "target": "kem", "value": "pqc", "reliability": 0.9},
    )
    assert r_bad.status_code == 400

    r_wi = client.post("/api/what-if", json={"tiers": [1], "deadline_years": 5, "compliance": 0.8})
    assert r_wi.status_code == 200
    assert "total_risk_after" in r_wi.json()

    assert client.get("/api/sensitivity").status_code == 200
    assert client.get("/api/assumptions").status_code == 200
    assert client.post("/api/reset").status_code == 200
