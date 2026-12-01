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
     "deliver": "Mission, seat count and cruise speed fixed. This model extended to a bypass engine, the kind airport noise limits call for.",
     "status": "proven", "evidence": "This project: the present model was built in days and matches the share of take-off mass that is fuel for Concorde and the SR-71 within 10%.",
     "kill": "The extended twin cannot reproduce the published fuel burn of a real bypass-engine aircraft within 10%."},
    {"id": "G2", "month": 6, "name": "Concept review",
     "deliver": "Aircraft and engine concept on paper: outer shape, engine type and size, weights, boom and noise predictions, cost, and a set of routes that work with a slow leg over land.",
     "status": "proven", "evidence": "This is the standard first phase of aircraft design; small teams routinely finish it in months.",
     "kill": "No set of routes makes money when the aircraft must fly at about Mach 1.1 or slower over land. The first route tested here, Chicago to London, does not even fit in the tanks that way."},
    # [tutorial:plan]
    {"id": "G3", "month": 12, "name": "Engine demonstrator on a test stand",
     "deliver": "An existing turbojet with this design's afterburner and nozzle at reduced scale, run on the ground. A first full design review of the aircraft.",
     "status": "plausible", "evidence_key": "hermeus_chimera", "caveat": "The nearest example took 21 months, so 12 is faster than anyone has done it.",
     "kill": "The demonstrator misses its thrust or fuel target by more than 10%, or a rig test of the quiet nozzle misses its noise target by more than 5 decibels."},
    # [/tutorial]
    {"id": "G4", "month": 24, "name": "Subscale flight demonstrator",
     "deliver": "An uncrewed aircraft flying the inlet, engine and nozzle supersonically, with boom measurements on the ground.",
     "status": "needs a breakthrough", "evidence_key": "hermeus_quarterhorse", "caveat": "Nobody has done this in two years: the two examples took about 8 and 10 years from founding.",
     "kill": "Measured boom is more than 30% worse, or fuel burn more than 10% worse, than the twin predicts."},
    {"id": "G5", "month": 48, "name": "Full-scale engine certified for flight test; prototype rolls out",
     "deliver": "A new Mach 3 civil engine at full size, and the first passenger-size airframe.",
     "status": "needs a breakthrough", "evidence_key": "boom_symphony",
     "kill": "Engine fuel consumption misses by more than 5%, which the range cannot absorb."},
    {"id": "G6", "month": 66, "name": "First flight of the passenger aircraft",
     "deliver": "Prototype in the air; flight-test campaign begins.",
     "status": "needs a breakthrough", "evidence_key": "xb1_timeline",
     "kill": "Empty weight comes in more than 5% over, which the design cannot absorb at this range."},
    {"id": "G7", "month": 108, "name": "Approval to carry passengers, and first passengers",
     "deliver": "The regulator's approval that the design is safe (a type certificate), including noise rules that do not exist yet, then airline service.",
     "status": "needs a breakthrough", "evidence_key": "cert_time", "caveat": "Concorde took 13 years from start to service.",
     "kill": "The final noise rules require a different engine, or overland rules stay at the proposed limit and no route network works."},
]

WHAT_CHANGED = [
    {"what": "Design and simulation software", "saves": "Months of concept and preliminary design; fewer wind-tunnel entries.",
     "evidence": "This project: a validated engine, mission and twin model in days.", "real": "proven",
     "does_not_fix": "Hardware still has to be built and tested; simulation does not certify anything."},
    {"what": "3D printing of engine and structural parts", "saves": "Tooling lead time on demonstrators.",
     "evidence_key": "hermeus_chimera", "real": "plausible",
     "does_not_fix": "Production-rate manufacturing and certified material properties."},
    {"what": "Existing engine cores for demonstrators", "saves": "Years on the first running engine.",
     "evidence_key": "hermeus_chimera", "real": "proven",
     "does_not_fix": "No existing core is a certifiable Mach 3 civil engine. The production engine is still new."},
    {"what": "The FAA's proposal to lift the overland ban", "saves": "Would open US overland routes to boom-free flight at about Mach 1.1 to 1.3.",
     "evidence_key": "faa_nprm", "real": "plausible",
     "does_not_fix": "It is not final, it covers the United States only, it does not allow Mach 3 over land, and airport noise rules for new supersonic aircraft are unwritten."},
    {"what": "Private capital for hard-tech aviation", "saves": "Nothing on the calendar by itself.",
     "evidence_key": "boom_money", "real": "plausible",
     "does_not_fix": "The sums raised so far are a small fraction of what an airliner programme has cost."},
]

# Does each historical cause of failure still apply to this design? (judgement, with the model result it rests on)
STILL_APPLIES = {
    "physics": ("yes", "A Mach 3 boom is far above the proposed overland limit, and the turbojet is far too loud at take-off even with its afterburner off. Both need a design answer, not an exemption."),
    "engine supply": ("yes", "No Mach 3 engine approved for passenger service exists. Boom lost its engine supplier in 2022 and had to start its own; its first core ran four years later."),
    "money": ("yes", "The cost model puts development in the tens of billions of dollars; no supersonic start-up has raised a tenth of that."),
    "regulation": ("partly", "Better than at any time since the US ban began, but the overland rule is only proposed and the airport-noise rule is unwritten."),
    "market": ("unknown", "The break-even ticket is well above business class on the routes checked. Demand at that price is unproven."),
    "execution": ("ours to control", "The only cause a team fully owns: scope discipline and testing early."),
}

WHY_WE_WIN = [
    {"cause": "engine supply", "claim": "Design the aircraft around an engine we can demonstrate in 12 months on an existing core, instead of waiting for a supplier.",
     "counter": "A demonstrator on a borrowed core is not a certifiable engine. Boom reached the same point and still has no flight engine.",
     "settles": "A full-size core run meeting fuel-consumption and noise targets by month 48."},
    {"cause": "physics", "claim": "Fly boom-free at about Mach 1.1 over land and Mach 3 over water, so the boom rule is met by how the aircraft is flown, not by an unproven quiet-boom shape.",
     "counter": "Slow overland legs erase much of the time saving on routes that start inland, and the fast design is inefficient at Mach 1.1. On the first route tested, Chicago to London, it needs more fuel than the aircraft carries.",
     "settles": "A route-by-route time, fuel and cost table against today's flights. Routes that are almost all ocean are the ones that work today."},
    {"cause": "money", "claim": "Stage the spend behind test results: each gate is funded only when the previous kill test passes.",
     "counter": "The last two gates still cost billions, and staged programmes take longer, which is itself what kills them.",
     "settles": "Signed launch orders with deposits before the full-scale engine is committed."},
    {"cause": "regulation", "claim": "Design to the stricter of the limits now proposed, and seek approval under rules as they are written.",
     "counter": "The design does not meet those limits today, and the airport-noise rule for new supersonic aircraft does not exist; designing to a guess can mean redesigning the engine.",
     "settles": "A published FAA noise standard, or an agreed aircraft-specific rule, before the engine design is fixed."},
    {"cause": "market", "claim": "Start at 30 seats, where the aircraft is smallest and cheapest to prove. The engine can carry over to larger aircraft; the body and wing cannot.",
     "counter": "Thirty seats spreads the cost over few tickets, the break-even price assumes 200 aircraft sold, and only 20 Concordes were ever built.",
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
        gates.append({**g, "evidence": (g.get("evidence") or (ev.get("text") or str(ev.get("value")) if ev else "not found")),
                      "caveat": g.get("caveat", ""),
                      "url": ev.get("url", "") if ev else "", "date": ev.get("date", "") if ev else ""})
    changed = []
    for c in WHAT_CHANGED:
        ev = cite(c["evidence_key"]) if c.get("evidence_key") else None
        changed.append({**c, "evidence": c.get("evidence") or (ev.get("text") or str(ev.get("value")) if ev else "not found"),
                        "url": ev.get("url", "") if ev else "", "date": ev.get("date", "") if ev else ""})
    return {"gates": gates, "what_changed": changed, "still_applies": STILL_APPLIES, "why_we_win": WHY_WE_WIN,
            "programs": programs(), "causes": list(CAUSES),
            "in_6_months": "A reviewed concept: outer shape, engine cycle, weights, boom, noise and cost, all computed and checked against real aircraft.",
            "in_12_months": "Possibly a reduced-scale demonstrator engine running on the ground, and a first full design review of the aircraft. The nearest example of such an engine took 21 months.",
            "not_in_12_months": "A passenger aircraft. First flight of anything passenger-sized has taken every earlier programme many years, and approval to carry passengers several more. The nine-year date in this plan assumes every gate goes right, which has never happened.",
            "labels": "Proven means others have done it in about this time. Plausible means nobody has done it this fast, but nothing known forbids it. Needs a breakthrough means faster than anything on record by a wide margin."}
