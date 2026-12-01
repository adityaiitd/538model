"""The plan: what can be done by when, what earlier programmes teach, and the case for winning.

The gates, their status labels and the arguments are judgement (assumed) and are
written to be checked: each carries the evidence it leans on (a key into
research/curated.json or a result of this model) and the test that would stop
the programme. Programme histories come from research/programs.json.
"""
from __future__ import annotations

import json
import re

from .program import ROOT, cite

CAUSES = ("physics", "engine supply", "money", "regulation", "market", "execution")

# status: "proven" = others have done it in about this time; "plausible" = no one has, but nothing
# known forbids it; "needs a breakthrough" = faster than anything on record by a wide margin.
GATES = [
    {"id": "G1", "month": 3, "name": "Requirements and digital twin frozen",
     "deliver": "Mission, seat count and cruise speed fixed. This model extended to a bypass engine and checked against Concorde and SR-71.",
     "status": "proven", "evidence": "This project: the present model was built and validated in days.",
     "kill": "The twin cannot reproduce Concorde's and the SR-71's published fuel fractions within 10%."},
    {"id": "G2", "month": 6, "name": "Concept review",
     "deliver": "Aircraft and engine concept on paper: outer shape, engine cycle, weights, boom and noise predictions, cost and a route network that works with a quiet overland leg.",
     "status": "proven", "evidence": "Standard conceptual-design phase; small teams routinely finish it in months.",
     "kill": "No route network closes commercially with subsonic or Mach 1.1 flight over land."},
    # [tutorial:plan]
    {"id": "G3", "month": 12, "name": "Engine demonstrator on a test stand",
     "deliver": "An existing turbojet core with this design's inlet, afterburner and quiet nozzle at reduced scale, run on the ground. Preliminary design review of the aircraft.",
     "status": "plausible", "evidence_key": "hermeus_chimera",
     "kill": "The quiet nozzle misses its jet-noise target by more than 5 dB, or the inlet will not start reliably."},
    # [/tutorial]
    {"id": "G4", "month": 24, "name": "Subscale flight demonstrator",
     "deliver": "An uncrewed aircraft flying the inlet, engine and nozzle supersonically, with boom measurements on the ground.",
     "status": "plausible", "evidence_key": "hermeus_quarterhorse",
     "kill": "Measured boom or fuel burn is more than 15% worse than the twin predicts."},
    {"id": "G5", "month": 48, "name": "Full-scale engine certified for flight test; prototype rolls out",
     "deliver": "A new Mach 3 civil engine at full size, and the first passenger-size airframe.",
     "status": "needs a breakthrough", "evidence_key": "boom_symphony",
     "kill": "Engine fuel consumption misses by more than 5%, which the range cannot absorb."},
    {"id": "G6", "month": 66, "name": "First flight of the passenger aircraft",
     "deliver": "Prototype in the air; flight-test campaign begins.",
     "status": "needs a breakthrough", "evidence_key": "xb1_timeline",
     "kill": "Empty weight comes in more than 5% over, which the design cannot absorb at this range."},
    {"id": "G7", "month": 108, "name": "Type certificate and first passengers",
     "deliver": "FAA certification, including noise rules that do not exist yet, then entry into service.",
     "status": "needs a breakthrough", "evidence_key": "cert_time",
     "kill": "The final noise rules require a different engine, or overland rules stay at the proposed limit and no route network works."},
]

WHAT_CHANGED = [
    {"what": "Design and simulation software", "saves": "Months of concept and preliminary design; fewer wind-tunnel entries.",
     "evidence": "This project: a validated engine, mission and twin model in days.", "real": "proven",
     "does_not_fix": "Hardware still has to be built and tested; simulation does not certify anything."},
    {"what": "Additive manufacturing of engine and structural parts", "saves": "Tooling lead time on demonstrators.",
     "evidence_key": "hermeus_chimera", "real": "plausible",
     "does_not_fix": "Production-rate manufacturing and certified material properties."},
    {"what": "Existing engine cores for demonstrators", "saves": "Years on the first running engine.",
     "evidence_key": "hermeus_chimera", "real": "proven",
     "does_not_fix": "No existing core is a certifiable Mach 3 civil engine. The production engine is still new."},
    {"what": "The FAA's proposal to lift the overland ban", "saves": "Opens US overland routes to Mach-cutoff flight.",
     "evidence_key": "faa_nprm", "real": "plausible",
     "does_not_fix": "It is not final, it allows only about Mach 1.1 to 1.3 over land, and airport noise rules for new supersonic types are unwritten."},
    {"what": "Private capital for hard-tech aviation", "saves": "Nothing on the calendar by itself.",
     "evidence_key": "boom_money", "real": "plausible",
     "does_not_fix": "The sums raised so far are a small fraction of what an airliner programme has cost."},
]

# Does each historical cause of failure still apply to this design? (judgement, with the model result it rests on)
STILL_APPLIES = {
    "physics": ("yes", "A Mach 3 boom is far above the proposed overland limit, and the dry turbojet is far too loud at take-off. Both need a design answer, not a waiver."),
    "engine supply": ("yes", "No certifiable Mach 3 civil engine exists. This is the item that ended Aerion and reset Boom."),
    "money": ("yes", "The cost model puts development in the tens of billions of dollars; no supersonic start-up has raised a tenth of that."),
    "regulation": ("partly", "Better than at any time since 1973, but the overland rule is only proposed and the airport-noise rule is unwritten."),
    "market": ("unknown", "The break-even ticket is well above business class on the routes checked. Demand at that price is unproven."),
    "execution": ("ours to control", "The only cause a team fully owns: scope discipline and testing early."),
}

WHY_WE_WIN = [
    {"cause": "engine supply", "claim": "Design the aircraft around an engine we can demonstrate in 12 months on an existing core, instead of waiting for a supplier.",
     "counter": "A demonstrator on a borrowed core is not a certifiable engine. Boom reached the same point and still has no flight engine.",
     "settles": "A full-size core run meeting fuel-consumption and noise targets by month 48."},
    {"cause": "physics", "claim": "Accept Mach-cutoff speed over land and Mach 3 over water, so the boom rule is met by operation, not by an unproven low-boom shape.",
     "counter": "Slow overland legs erase much of the time saving on routes that start inland, and the fast design is inefficient at Mach 1.1.",
     "settles": "A route-by-route time and cost table against today's flights (the route study in this report is the first row)."},
    {"cause": "money", "claim": "Stage the spend behind test results: each gate is funded only when the previous kill test passes.",
     "counter": "The last two gates still cost billions, and staged programmes take longer, which is itself what kills them.",
     "settles": "Signed launch orders with deposits before the full-scale engine is committed."},
    {"cause": "regulation", "claim": "Certify to rules as they are written, and keep the aircraft compliant with the stricter of the proposed limits.",
     "counter": "The airport-noise rule for new supersonic aircraft does not exist; designing to a guess can mean redesigning the engine.",
     "settles": "A published FAA noise standard, or an agreed special condition, before the engine design freezes."},
    {"cause": "market", "claim": "Start at 30 seats, where the aircraft is smallest and cheapest to prove, and grow.",
     "counter": "Thirty seats spreads the development cost over few tickets; the cost model shows the ticket price falling with size and numbers built.",
     "settles": "The cost per seat at 30, 50 and 80 seats in this report, tested against what customers will sign for."},
    {"cause": "execution", "claim": "A living digital twin keeps every design decision tied to a number that is re-computed in a minute.",
     "counter": "Tools did not sink earlier programmes; engines, money and rules did.",
     "settles": "Whether gate dates are met."},
]


def _year(text):
    m = re.search(r"(19|20)\d\d", str(text or ""))
    return int(m.group(0)) if m else None


def programs() -> list:
    """Earlier programmes, reduced to what the page and the report need."""
    path = ROOT / "research" / "programs.json"
    if not path.exists():
        return []
    out = []
    for p in json.loads(path.read_text()).get("programs", []):
        marks = [{"what": m.get("what", ""), "year": _year(m.get("date")), "url": m.get("url", ""),
                  "date": m.get("date", "")} for m in p.get("milestones", []) if _year(m.get("date"))]
        cats = {}
        for c in p.get("causes", []):
            for cat in re.split(r"[,/;]| and ", str(c.get("category", "")).lower()):
                cat = cat.strip()
                if cat in CAUSES:
                    cats.setdefault(cat, {"why": c.get("explanation", ""), "url": c.get("url", ""), "date": c.get("source_date", "")})
        promised = p.get("promised", [])
        out.append({"name": p.get("name", ""), "start": _year(p.get("start_year")), "outcome": p.get("outcome", ""),
                    "built": p.get("built", ""), "milestones": sorted(marks, key=lambda m: m["year"]),
                    "promised": [{"what": q.get("what", ""), "when": q.get("when", ""), "url": q.get("url", "")} for q in promised][:3],
                    "money": [{"what": q.get("what", ""), "value": q.get("value", ""), "url": q.get("url", "")} for q in p.get("money", [])][:3],
                    "causes": cats})
    return out


def plan() -> dict:
    gates = []
    for g in GATES:
        ev = cite(g["evidence_key"]) if g.get("evidence_key") else None
        gates.append({**g, "evidence": g.get("evidence") or (ev.get("text") or str(ev.get("value")) if ev else "not found"),
                      "url": ev.get("url", "") if ev else "", "date": ev.get("date", "") if ev else ""})
    changed = []
    for c in WHAT_CHANGED:
        ev = cite(c["evidence_key"]) if c.get("evidence_key") else None
        changed.append({**c, "evidence": c.get("evidence") or (ev.get("text") or str(ev.get("value")) if ev else "not found"),
                        "url": ev.get("url", "") if ev else "", "date": ev.get("date", "") if ev else ""})
    return {"gates": gates, "what_changed": changed, "still_applies": STILL_APPLIES, "why_we_win": WHY_WE_WIN,
            "programs": programs(), "causes": list(CAUSES),
            "in_6_months": "A reviewed concept: outer shape, engine cycle, weights, boom, noise and cost, all computed and checked against real aircraft.",
            "in_12_months": "A reduced-scale engine demonstrator running on a test stand and a preliminary design review of the aircraft.",
            "not_in_12_months": "A passenger aircraft. First flight of anything passenger-sized has taken every earlier programme many years, and certification several more."}
