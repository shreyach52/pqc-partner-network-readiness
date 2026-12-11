import sys
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, "engine")

import engine  # noqa: E402
import loader  # noqa: E402
import service  # noqa: E402

DATA_PATH = ROOT / "data" / "sample_network.json"
INDEX_PATH = ROOT / "app" / "static" / "index.html"

app = FastAPI(title="PQC Partner-Network Readiness")

net = {}
evidence = []


def _load_data():
    global net, evidence
    net, evidence = loader.load_json(str(DATA_PATH))


_load_data()


def get_config(
    z_min: Optional[float] = None,
    z_mode: Optional[float] = None,
    z_max: Optional[float] = None,
    tau: Optional[float] = None,
) -> engine.Config:
    d = {}
    default_z = engine.Config().z
    if z_min is not None or z_mode is not None or z_max is not None:
        d["z"] = [
            default_z[0] if z_min is None else z_min,
            default_z[1] if z_mode is None else z_mode,
            default_z[2] if z_max is None else z_max,
        ]
    if tau is not None:
        d["tau"] = tau
    try:
        return service.config_from_dict(d)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


class EvidenceIn(BaseModel):
    partner_id: str
    type: str
    target: str
    value: str
    reliability: float = 0.8
    age_years: float = 0.0


class WhatIfIn(BaseModel):
    tiers: List[int] = [1]
    deadline_years: float = 5.0
    compliance: float = 0.8


@app.get("/")
def serve_index():
    return FileResponse(str(INDEX_PATH))


@app.get("/api/network")
def get_network(cfg: engine.Config = Depends(get_config)):
    res = engine.run(net, evidence, cfg)
    out = service.result_to_dict(res, cfg)
    partners = [
        {"id": p.id, "name": p.name, "tier": p.tier}
        for p in net.values()
    ]
    seen = set()
    edges = []
    for p in net.values():
        for f in p.flows:
            key = (p.id, f.to, f.type)
            if key not in seen and f.to in net:
                seen.add(key)
                edges.append({"source": p.id, "target": f.to, "type": f.type})
    out["partners"] = partners
    out["edges"] = edges
    out["top5"] = out["ranking"][:5]
    return out


@app.get("/api/partner/{partner_id}")
def get_partner(partner_id: str, cfg: engine.Config = Depends(get_config)):
    if partner_id not in net:
        raise HTTPException(status_code=404, detail=f"Unknown partner: {partner_id}")
    res = engine.run(net, evidence, cfg)
    res_dict = service.result_to_dict(res, cfg)
    p = net[partner_id]
    flows = [
        {
            "id": f.id,
            "type": f.type,
            "to": f.to,
            "lifetime_years": f.lifetime_years,
            "weight": f.weight,
            "criticality": f.criticality,
        }
        for f in p.flows
    ]
    ev_items = [
        {
            "partner_id": e.partner_id,
            "type": e.type,
            "target": e.target,
            "value": e.value,
            "reliability": e.reliability,
            "age_years": e.age_years,
        }
        for e in evidence
        if e.partner_id == partner_id
    ]
    deps = engine.upgrade_impact(partner_id, res["dependents"], res["assessments"])
    for item in deps:
        if item["partner_id"] in net:
            item["name"] = net[item["partner_id"]].name
            item["tier"] = net[item["partner_id"]].tier
    upstream = []
    seen_up = set()
    for u, pu in net.items():
        if u != partner_id and any(f.to == partner_id for f in pu.flows) and u not in seen_up:
            seen_up.add(u)
            upstream.append({"partner_id": u, "name": pu.name, "tier": pu.tier})
    return {
        "partner": {
            "id": p.id,
            "name": p.name,
            "tier": p.tier,
            "migration_time_years": p.migration_time_years,
        },
        "assessment": res_dict["assessments"][partner_id],
        "flows": flows,
        "evidence": ev_items,
        "dependents": deps,
        "upstream": upstream,
    }


@app.get("/api/ask-next")
def get_ask_next(cfg: engine.Config = Depends(get_config)):
    return engine.ask_next(net, evidence, cfg, top=8)


@app.post("/api/evidence")
def post_evidence(body: EvidenceIn, cfg: engine.Config = Depends(get_config)):
    if body.partner_id not in net:
        raise HTTPException(status_code=400, detail=f"Unknown partner_id: {body.partner_id}")
    tab = engine.LIK.get((body.type, body.target))
    if tab is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported type/target: {body.type}/{body.target}",
        )
    if body.value not in tab:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid value '{body.value}' for {body.type}/{body.target}. Allowed: {sorted(tab)}",
        )
    if not 0.0 <= body.reliability <= 1.0:
        raise HTTPException(status_code=400, detail="reliability must be in [0, 1]")
    if body.age_years < 0.0:
        raise HTTPException(status_code=400, detail="age_years must be >= 0")

    before_res = engine.run(net, evidence, cfg)
    before_a = before_res["assessments"][body.partner_id]
    before = {
        "confidence": round(float(before_a.confidence), 4),
        "risk": round(float(before_a.risk), 4),
    }

    evidence.append(
        engine.Evidence(
            partner_id=body.partner_id,
            type=body.type,
            target=body.target,
            value=body.value,
            reliability=float(body.reliability),
            age_years=float(body.age_years),
        )
    )

    after_res = engine.run(net, evidence, cfg)
    after_a = after_res["assessments"][body.partner_id]
    after = {
        "confidence": round(float(after_a.confidence), 4),
        "risk": round(float(after_a.risk), 4),
    }
    return {"before": before, "after": after, "ranking": list(after_res["ranking"])}


@app.post("/api/what-if")
def post_what_if(body: WhatIfIn, cfg: engine.Config = Depends(get_config)):
    if not body.tiers or any(t not in (1, 2, 3) for t in body.tiers):
        raise HTTPException(status_code=400, detail="tiers must be a non-empty subset of [1, 2, 3]")
    if body.deadline_years < 0:
        raise HTTPException(status_code=400, detail="deadline_years must be >= 0")
    if not 0.0 <= body.compliance <= 1.0:
        raise HTTPException(status_code=400, detail="compliance must be in [0, 1]")
    return service.what_if(
        net,
        evidence,
        cfg,
        {
            "tiers": body.tiers,
            "deadline_years": body.deadline_years,
            "compliance": body.compliance,
        },
    )


@app.get("/api/sensitivity")
def get_sensitivity(cfg: engine.Config = Depends(get_config)):
    return engine.sensitivity(net, evidence, cfg, n=15)


@app.get("/api/assumptions")
def get_assumptions(cfg: engine.Config = Depends(get_config)):
    return service.assumptions(cfg)


@app.post("/api/reset")
def post_reset():
    _load_data()
    return {"status": "ok", "partners": len(net), "evidence": len(evidence)}
