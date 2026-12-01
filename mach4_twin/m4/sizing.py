"""Sizing: find the aircraft mass, wing area and engine size that fly the mission.

Three things depend on each other:
    take-off mass  ->  drag  ->  thrust needed  ->  engine size  ->  fuel burned  ->  take-off mass
The loop below iterates until they agree.

Two numbers size each engine:
  core_flow     - how much air the turbojet core swallows; set by the low-speed
                  requirements (take-off with one engine failed, transonic push, climb).
  capture_area  - how much air the inlet catches at high speed; set by the
                  ramjet requirements (climb above the core's shut-off, and cruise).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .aircraft import Aircraft
from .atmosphere import isa
from .engine import Engine, EngineSize
from .gas import G0
from .mission import Mission, MissionResult, climb_altitude, cruise_band
from .util import interp

MTOW_CAP = 400e3   # kg; beyond this the design is reported as not closing

# (label, Mach numbers checked, which size it drives, key of the required thrust/drag)
def _checks(a):
    """Sizing points along the climb: (label, Mach numbers, which size it drives, required-margin key)."""
    mc = a["cruise_mach"]
    mid = [m for m in (1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2, 3.3) if m < mc - 0.25]
    rows = [("Transonic push", tuple(m for m in (0.95, 1.05, 1.15, 1.25, 1.40, 1.60) if m < mc), "core", "td_transonic_min")]
    if mid:
        rows.append(("Supersonic climb", tuple(mid), "core", "td_climb_min"))
    rows.append(("Top of climb", (mc - 0.2, mc - 0.1, mc), "ram", "td_climb_min"))
    return rows


@dataclass
class Design:
    a: object
    mtow: float
    aircraft: Aircraft
    size: EngineSize
    engine: Engine
    mission: MissionResult
    constraints: list
    closed: bool
    iterations: int
    masses: dict = field(default_factory=dict)


def _mass_fraction(mass_at_mach, mach):
    if not mass_at_mach:
        return 0.97 if mach < 1 else 0.93 if mach < 2 else 0.87 if mach < 3 else 0.80
    ms = [m for m, _ in mass_at_mach]
    fr = [f for _, f in mass_at_mach]
    return interp(mach, ms, fr)


def check_constraints(a, ac: Aircraft, eng: Engine, mass_at_mach=None):
    """Thrust available against thrust required at every sizing point."""
    n = a["n_engines"]
    rows = []
    # take-off: climb gradient with one engine failed, at the lift-off Mach number
    m_lof = ac.liftoff_speed() / isa(0.0)[3]
    o = eng.run(m_lof, 0.0, 1.0 if a["takeoff_afterburner"] else 0.5)
    need = ac.takeoff_thrust_to_weight() * ac.mtow * G0
    rows.append({"name": "Take-off, one engine failed", "mach": m_lof, "alt": 0.0, "drives": "core",
                 "required": need, "available": n * o["thrust"], "mode": o["mode"],
                 "basis": f"thrust/weight {ac.takeoff_thrust_to_weight():.3f} with all engines"})
    for name, machs, drives, key in _checks(a):
        worst = None
        for M in machs:
            alt = climb_altitude(a, M)
            mass = ac.mtow * _mass_fraction(mass_at_mach, M)
            drag = ac.drag(M, alt, mass)[0]
            o = eng.run(M, alt, 1.0)
            row = {"name": name, "mach": M, "alt": alt, "drives": drives, "required": a[key] * drag,
                   "available": n * o["thrust"], "mode": o["mode"],
                   "basis": f"thrust/drag {a[key]:.2f}"}
            if worst is None or row["available"] / row["required"] < worst["available"] / worst["required"]:
                worst = row
        rows.append(worst)
    # start of cruise
    M = a["cruise_mach"]
    mass = ac.mtow * _mass_fraction(mass_at_mach, M)
    alt_c = cruise_band(a)[0]
    drag = ac.drag(M, alt_c, mass)[0]
    o = eng.run(M, alt_c, 1.0)
    rows.append({"name": "Start of cruise", "mach": M, "alt": alt_c, "drives": "ram",
                 "required": a["td_cruise_min"] * drag, "available": n * o["thrust"], "mode": o["mode"],
                 "basis": f"thrust/drag {a['td_cruise_min']:.2f}"})
    if a["cruise_dry"]:
        dry = eng.run(M, alt_c, 0.5)
        rows.append({"name": "Cruise without afterburner", "mach": M, "alt": alt_c, "drives": "core",
                     "required": drag, "available": n * dry["thrust"], "mode": dry["mode"],
                     "basis": "thrust/drag 1.00, afterburner off"})
    for r in rows:
        r["ratio"] = r["available"] / r["required"]
    return rows


def _flow_need(a, eng: Engine) -> float:
    """Largest ratio of the core's air demand to what the inlet can supply, along the climb path."""
    need = 0.0
    mc = a["cruise_mach"]
    for M in [0.0, 0.3, 0.6, 0.9] + [m for m in (1.05, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2) if m < mc] + [mc]:
        o = eng.run(M, climb_altitude(a, M), 1.0)
        if o["m_core"] > 0.0:
            starved = o["pi_inlet"] / o["pi_inlet_nominal"]
            need = max(need, o["m_core"] / max(starved, 1e-6) / o["m_supply"])
    return need


def _duct_area_needed(a, eng: Engine) -> float:
    """Ram-burner cross-section that keeps its entry Mach number at or below the limit."""
    need = 0.0
    for M in [m for m in (0.0, 0.3, 0.9, 1.2, 2.0, 2.4, 2.6, 2.8, 3.0, 3.2, 3.4) if m < a["cruise_mach"]] + [a["cruise_mach"]]:
        o = eng.run(M, climb_altitude(a, M), 1.0)
        f6 = o["fuel_core"] / o["m_air"]
        T, P, V = eng.gas.static_at_mach(o["Tt6"], o["Pt6"], a["ram_m6"], f6)
        need = max(need, o["m_air"] * (1 + f6) / (P / (eng.gas.R * T) * V))
    return need


def size_engines(a, ac: Aircraft, size: EngineSize, mass_at_mach=None, gas=None):
    """Scale core flow and capture area until every sizing point is just met.

    The capture area must do two jobs: give enough thrust at the top of the climb,
    and never starve the core of air anywhere on the way up. The larger need wins.
    """
    size = EngineSize(size.capture_area, size.core_flow, size.duct_area)
    for it in range(25):
        eng = Engine(a, size, gas)
        rows = check_constraints(a, ac, eng, mass_at_mach)
        need_core = max(1.0 / r["ratio"] for r in rows if r["drives"] == "core")
        need_cap = max(max(1.0 / r["ratio"] for r in rows if r["drives"] == "ram"), 1.02 * _flow_need(a, eng))
        if abs(need_core - 1) < 0.003 and abs(need_cap - 1) < 0.003:
            break
        size.core_flow *= need_core ** 0.7          # damped: the two sizes interact
        size.capture_area *= need_cap ** 0.7
        size.duct_area = _duct_area_needed(a, Engine(a, size, gas))
    size.duct_area = _duct_area_needed(a, Engine(a, size, gas))
    eng = Engine(a, size, gas)
    rows = check_constraints(a, ac, eng, mass_at_mach)
    rows.append({"name": "Inlet can feed the core everywhere", "mach": float("nan"), "alt": float("nan"),
                 "drives": "ram", "required": 1.0, "available": 1.0 / _flow_need(a, eng), "mode": "",
                 "basis": "air supply / air demand", "ratio": 1.0 / _flow_need(a, eng)})
    return size, eng, rows


def mass_breakdown(a, mtow: float, mission: MissionResult, size: EngineSize) -> dict:
    trip = mission.fuel_burn
    reserve = a["reserve_frac"] * trip
    taxi = a["taxi_fuel_frac"] * mtow
    airframe = a["struct_frac"] * mtow
    nacelle = a["nacelle_mass_per_area"] if a["use_bypass"] else a["nacelle_mass_no_bypass"]
    propulsion = a["n_engines"] * (a["core_mass_per_flow"] * size.core_flow + nacelle * size.capture_area)
    empty = airframe + propulsion
    fuel = trip + reserve + taxi
    return {"mtow": mtow, "empty": empty, "airframe": airframe, "propulsion": propulsion,
            "empty_fraction": empty / mtow, "payload_required": a.payload_kg, "trip_fuel": trip,
            "reserve_fuel": reserve, "taxi_fuel": taxi, "fuel_total": fuel,
            "payload_available": mtow - empty - fuel, "fuel_fraction": fuel / mtow,
            "payload_fraction": (mtow - empty - fuel) / mtow,
            "fuel_volume": fuel / a["fuel_density"]}


def size_design(a, fine: bool = True, start: tuple | None = None, gas=None) -> Design:
    """Close the loop. Returns the converged design with a recorded mission.

    `start` = (take-off mass, EngineSize, mass-fraction-at-Mach list) from a nearby design speeds this up.
    """
    if start is not None:
        mtow, size, mam = start
    else:
        mtow, mam = 80e3, None
        size = EngineSize(2.0 * mtow / 1e5, 190.0 * mtow / 1e5, 1.6 * mtow / 1e5)
    closed, it, misses = True, 0, 0
    for it in range(1, 16):
        ac = Aircraft(a, mtow)
        size, eng, rows = size_engines(a, ac, size, mam, gas)
        mis = Mission(a, ac, eng).fly(d_mach=0.1, cruise_steps=12)
        mam = [(m, x / mtow) for m, x in mis.mass_at_mach]
        mb = mass_breakdown(a, mtow, mis, size)
        if mb["payload_fraction"] < a.payload_kg / MTOW_CAP:
            misses += 1                 # the first passes use rough mass guesses, so ask again before giving up
            if misses >= 3:
                closed = False
                break
            continue
        new = a.payload_kg / mb["payload_fraction"]
        if abs(new / mtow - 1.0) < 0.001:
            break
        ratio = new / mtow
        mtow = new
        size = EngineSize(size.capture_area * ratio, size.core_flow * ratio, size.duct_area * ratio)
    ac = Aircraft(a, mtow)
    size, eng, rows = size_engines(a, ac, size, mam, gas)
    mis = Mission(a, ac, eng).fly(*((0.05, 40) if fine else (0.1, 12)))
    return Design(a, mtow, ac, size, eng, mis, rows, closed, it, mass_breakdown(a, mtow, mis, size))


def restart_point(d: Design) -> tuple:
    """What `size_design(start=...)` needs to begin from an existing design."""
    return d.mtow, d.size, [(m, x / d.mtow) for m, x in d.mission.mass_at_mach]


# ----------------------------------------------------------------------------- closure
def payload_fraction(a) -> float:
    """Payload fraction the mission leaves. It does not depend on aircraft size in this model."""
    mtow = 80e3
    ac = Aircraft(a, mtow)
    size = EngineSize(2.0 * mtow / 1e5, 190.0 * mtow / 1e5, 1.6 * mtow / 1e5)
    mam = None
    for _ in range(3):
        size, eng, _rows = size_engines(a, ac, size, mam)
        mis = Mission(a, ac, eng).fly(d_mach=0.1, cruise_steps=12)
        mam = [(m, x / mtow) for m, x in mis.mass_at_mach]
    return mass_breakdown(a, mtow, mis, size)["payload_fraction"]


def find_design(a, step_km: float = 250.0):
    """Size the aircraft for the requested range; if that does not close, shorten the range until it does.

    Returns (design, closure) where closure records what was asked, what closed,
    and how far each alternative lever would have to move to close the original ask.
    """
    target = a["closure_payload_frac"]
    asked = a["range_km"]
    pf_asked = payload_fraction(a)
    closure = {"range_asked": asked, "payload_frac_asked": pf_asked, "target": target,
               "closes_as_asked": pf_asked >= target, "levers": []}
    use = a
    if pf_asked < target:
        rng = asked
        pf = pf_asked
        while pf < target and rng > 2000.0:
            rng -= step_km
            use = a.with_(range_km=rng)
            pf = payload_fraction(use)
        closure["levers"] = _levers(a, pf_asked, target, rng)
    design = size_design(use)
    closure["range_design"] = use["range_km"]
    closure["payload_frac_design"] = design.masses["payload_fraction"]
    return design, closure


def _solve_lever(a, key, lo, hi, target):
    """Value of assumption `key` in [lo, hi] at which the payload fraction reaches the target."""
    f_lo = payload_fraction(a.with_(**{key: lo})) - target
    f_hi = payload_fraction(a.with_(**{key: hi})) - target
    if f_lo * f_hi > 0:
        return None
    for _ in range(7):
        mid = 0.5 * (lo + hi)
        f_mid = payload_fraction(a.with_(**{key: mid})) - target
        if f_mid * f_lo > 0:
            lo, f_lo = mid, f_mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _levers(a, pf_asked, target, range_closing):
    """How far each single lever must move for the original range to close."""
    gap = target - pf_asked
    levers = [{"lever": "Shorten the design range", "from": a["range_km"], "to": range_closing, "unit": "km",
               "change_pct": 100.0 * (range_closing / a["range_km"] - 1.0),
               "note": "A requirement, so the customer can choose it. Used for the baseline."}]
    drag = _solve_lever(a, "drag_factor", 0.75, 1.0, target)
    if drag:
        ld0 = Aircraft(a, 80e3).ld_max(a["cruise_mach"])
        levers.append({"lever": "Raise cruise lift/drag", "from": ld0, "to": ld0 / drag, "unit": "-",
                       "change_pct": 100.0 * (1.0 / drag - 1.0),
                       "note": "Needs a better airframe than the analogues; a technology bet."})
    levers.append({"lever": "Cut the airframe empty-weight fraction", "from": a["struct_frac"],
                   "to": a["struct_frac"] - gap, "unit": "-", "change_pct": -100.0 * gap / a["struct_frac"],
                   "note": "Lighter structure than Concorde or the SR-71 achieved; a technology bet."})
    lhv = _solve_lever(a, "fuel_lhv", a["fuel_lhv"], 1.4 * a["fuel_lhv"], target)
    if lhv:
        levers.append({"lever": "Use a more energetic fuel", "from": a["fuel_lhv"] / 1e6, "to": lhv / 1e6,
                       "unit": "MJ/kg", "change_pct": 100.0 * (lhv / a["fuel_lhv"] - 1.0),
                       "note": "Liquid methane is 50 MJ/kg, but its tanks add weight and drag (see the fuel trade)."})
    return levers
