"""Aircraft-level studies: the body, growth in seats, cruise speed, sonic boom, airport noise and routes.

Everything here is first-order. Each function says what it assumes.

Published figures (other aircraft, regulations, prices) are never typed into this
file. They live in research/curated.json, each with its source link and date, and
are read through `src()`. If a figure is missing, the result that needs it is
reported as "not found" instead of being estimated.
"""
from __future__ import annotations

import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .assumptions import Assumptions
from .atmosphere import isa
from .gas import G0
from .mission import Mission, climb_altitude, cruise_band
from .sizing import Design, payload_fraction, restart_point, size_design

ROOT = Path(__file__).resolve().parent.parent
_CURATED = None


def curated() -> dict:
    global _CURATED
    if _CURATED is None:
        path = ROOT / "research" / "curated.json"
        _CURATED = json.loads(path.read_text()) if path.exists() else {}
    return _CURATED


def src(key: str):
    """Value of a published figure, or None if it was not found."""
    item = curated().get(key)
    return None if not item or item.get("value") in (None, "not found") else item["value"]


def cite(key: str) -> dict:
    return curated().get(key, {"value": "not found", "url": "", "date": ""})


# ----------------------------------------------------------------------------- the body
SEAT_PITCH = 0.97        # m, assumed (Concorde used about 0.94)
SEAT_WIDTH = 0.56        # m per seat including armrest share, assumed
AISLE = 0.50             # m, assumed
WING_ASPECT = 1.9        # slender delta, assumed
WING_TAPER = 0.08
WING_THICKNESS = 0.03    # thickness/chord, assumed


def seats_abreast(seats: int) -> int:
    return 2 if seats <= 36 else 3 if seats <= 72 else 4


def geometry(a, seats: int, mtow: float, capture_area: float, n_engines: int) -> dict:
    """Outside dimensions of an aircraft for `seats` passengers. All lengths in metres."""
    # [tutorial:airframe]
    abreast = seats_abreast(seats)
    cabin_w = abreast * SEAT_WIDTH + AISLE + 0.10
    d = cabin_w + 0.30                                   # fuselage outside diameter
    rows = math.ceil(seats / abreast)
    cabin_l = rows * SEAT_PITCH + 4.0 + 0.03 * seats     # seats plus galley, toilets and doors
    nose, deck, tail = 3.0 * d, 3.0, 4.5 * d
    length = nose + deck + cabin_l + tail
    S = mtow / a["wing_loading"]
    span = math.sqrt(WING_ASPECT * S)
    c_root = 2.0 * S / (span * (1.0 + WING_TAPER))
    # [/tutorial]
    apex = min(max(0.60 * length - 0.62 * c_root, 0.16 * length), length - c_root - 0.4 * d)
    wet_fus = math.pi * d * length * 0.82
    nac_d = 1.25 * math.sqrt(4.0 * capture_area / math.pi)
    # fuel volume: wing box plus fuselage tanks behind and below the cabin
    v_wing = 0.5 * WING_THICKNESS * c_root * S * 0.65
    v_fus = 0.35 * math.pi / 4 * d * d * (length - cabin_l - deck) + 0.12 * math.pi / 4 * d * d * cabin_l
    return {"seats": seats, "abreast": abreast, "rows": rows, "cabin_width": cabin_w, "diameter": d,
            "cabin_length": cabin_l, "cabin_start": nose + deck, "length": length, "fineness": length / d,
            "wing_area": S, "span": span, "root_chord": c_root, "tip_chord": WING_TAPER * c_root,
            "wing_apex": apex, "fin_height": 0.16 * span + 0.6 * d, "nacelle_diameter": nac_d,
            "nacelle_length": 5.5 * nac_d, "n_engines": n_engines, "wet_ratio": wet_fus / S,
            "fuel_volume_available": v_wing + v_fus}


def scale_assumptions(a, geom: dict, ref_ratio: float):
    """Bigger aircraft carry less fuselage per unit of wing than the 30-seat baseline: adjust drag and
    structure in proportion (assumed first-order; the 0.25 and 0.30 are judgement)."""
    rel = geom["wet_ratio"] / ref_ratio - 1.0
    base = Assumptions()
    return a.with_(drag_factor=base["drag_factor"] * (1.0 + 0.25 * rel),
                   struct_frac=base["struct_frac"] * (1.0 + 0.30 * rel))


def design_for(a, seats: int, base: Design):
    """Size aircraft, engine and body together for a seat count, relative to the baseline design.

    The body's shape depends on the aircraft's size, and the size depends (through drag and
    structure) on the shape. Near the point where a design stops closing that loop is
    touchy, so it is solved by bisection on take-off mass instead of by repeated substitution.
    Returns (design, geometry). The baseline itself is returned unchanged.
    """
    n_eng, seats0 = int(a["n_engines"]), int(base.a["n_pax"])
    g0 = geometry(a, seats0, base.mtow, base.size.capture_area, n_eng)
    if seats == seats0:
        d, geom = base, g0
    else:
        a = a.with_(n_pax=seats)
        cap_per_kg = base.size.capture_area / base.mtow

        def adjusted(mtow):
            return scale_assumptions(a, geometry(a, seats, mtow, cap_per_kg * mtow, n_eng), g0["wet_ratio"])

        def excess(mtow):          # mass the mission implies, less the mass assumed for the shape
            pf = payload_fraction(adjusted(mtow))
            return (a.payload_kg / pf if pf > 0.004 else 1e9) - mtow

        lo, hi = 0.4 * base.mtow * seats / seats0, 5.0 * base.mtow * seats / seats0
        if excess(hi) > 0.0:
            d = size_design(adjusted(hi), fine=False)
            d.closed = False
        else:
            for _ in range(9):
                mid = 0.5 * (lo + hi)
                if excess(mid) > 0.0:
                    lo = mid
                else:
                    hi = mid
            d = size_design(adjusted(hi), fine=False)
        geom = geometry(a, seats, d.mtow, d.size.capture_area, n_eng)
    need = d.masses["fuel_total"] / a["fuel_density"]
    geom.update(fuel_volume_needed=need, fuel_volume_margin=geom["fuel_volume_available"] / need - 1.0)
    return d, geom


_BASE = None


def _seat_init(base_a):
    global _BASE
    _BASE = size_design(Assumptions(base_a), fine=False)


def _seat_case(args):
    base, seats = args
    a = Assumptions(base)
    d, g = design_for(a, seats, _BASE)
    if not d.closed:
        return {"seats": seats, "closed": False, "geometry": g}
    takeoff = d.constraints[0]
    from .cost import cost_study
    cost = cost_study(d.a, d, seats)
    return {"seats": seats, "closed": True, "geometry": g, "mtow": d.mtow, "masses": d.masses, "cost": cost,
            "wing_area": d.aircraft.wing_area, "capture_area": d.size.capture_area, "core_flow": d.size.core_flow,
            "takeoff_thrust_each": takeoff["available"] / a["n_engines"],
            "trip_time": d.mission.total_time, "trip_fuel": d.mission.fuel_burn,
            "fuel_per_seat_km": d.mission.fuel_burn / (seats * a["range_km"]),
            "cruise_ld": d.mission.cruise["ld"], "cruise_isp": d.mission.cruise["isp"],
            "cruise_mass": 0.5 * (d.mission.cruise["mass_start"] + d.mission.cruise["mass_end"]),
            "cruise_alt": 0.5 * (d.mission.cruise["alt_start"] + d.mission.cruise["alt_end"])}


def growth_study(a, seat_counts=(30, 40, 50, 60, 70, 80, 90, 100, 110, 120), workers: int = 4) -> list:
    """The same mission at each seat count, and what has to change on the way up."""
    with ProcessPoolExecutor(max_workers=workers, initializer=_seat_init, initargs=(dict(a),)) as pool:
        rows = list(pool.map(_seat_case, [(dict(a), s) for s in seat_counts]))
    base = rows[0]
    for r in rows:
        if not r["closed"]:
            continue
        g = r["geometry"]
        ratio = r["mtow"] / base["mtow"]
        r["mass_ratio"] = ratio
        # how many of the 30-seat engines would do the job: lose one and still climb
        r["baseline_engines_needed"] = 1 + math.ceil(ratio - 0.02)
        r["thrust_ratio"] = r["takeoff_thrust_each"] / base["takeoff_thrust_each"]
        changes = []
        if g["abreast"] != base["geometry"]["abreast"]:
            changes.append(f"wider body ({g['abreast']} seats across)")
        if r["wing_area"] > 1.12 * base["wing_area"]:
            changes.append("new, larger wing")
        if r["baseline_engines_needed"] > 4:
            changes.append("new, larger engine")
        elif r["baseline_engines_needed"] > 2:
            changes.append(f"{r['baseline_engines_needed']} of the 30-seat engines, or 2 larger ones")
        r["changes"] = changes or ["none: this is the baseline"]
        r["step"] = ("clean-sheet aircraft" if r["baseline_engines_needed"] > 4
                     else "new body and wing, same engine" if g["abreast"] != base["geometry"]["abreast"]
                     else "new wing, same body width, same engine" if changes and r is not base else "baseline")
    return rows


# ----------------------------------------------------------------------------- cruise speed
def _mach_case(args):
    base, mach, range_asked = args
    a = Assumptions(base)
    a["cruise_mach"] = mach
    pf_asked = payload_fraction(a.with_(range_km=range_asked))
    d = size_design(a, fine=False)
    out = {"mach": mach, "payload_frac_at_asked_range": pf_asked, "closed": d.closed}
    if d.closed:
        mid = 0.5 * (d.mission.cruise["mass_start"] + d.mission.cruise["mass_end"])
        alt = 0.5 * (d.mission.cruise["alt_start"] + d.mission.cruise["alt_end"])
        out.update(mtow=d.mtow, trip_time=d.mission.total_time, trip_fuel=d.mission.fuel_burn,
                   fuel_per_seat_km=d.mission.fuel_burn / (a["n_pax"] * a["range_km"]),
                   cruise_ld=d.mission.cruise["ld"], cruise_isp=d.mission.cruise["isp"], cruise_alt=alt,
                   cruise_mass=mid, empty=d.masses["empty"], fuel_total=d.masses["fuel_total"],
                   takeoff_thrust=d.constraints[0]["available"], wing_area=d.aircraft.wing_area,
                   capture_area=d.size.capture_area)
    return out


def mach_sweep(a, range_asked: float, machs=(2.0, 2.2, 2.4, 2.6, 2.8, 3.0), workers: int = 4) -> list:
    """The same aircraft and range designed for each cruise Mach number.

    Honest limit: the engine model is a turbojet. Below about Mach 2 a bypass
    engine does better, so the sweep stops at Mach 2 and its slow end is pessimistic.
    """
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_mach_case, [(dict(a), m, range_asked) for m in machs]))


# ----------------------------------------------------------------------------- sonic boom
REFLECTION = 1.9          # pressure doubling at the ground, standard value for hard ground


def _lift_parameter(mach, alt, weight, length):
    p = isa(alt)[1]
    return math.sqrt(mach * mach - 1.0) * weight / (1.4 * p * mach * mach * length * length)


def _boom_shape(mach, alt, weight, length):
    """Everything in the far-field N-wave formula except the shape factor."""
    p_alt, p_ground = isa(alt)[1], isa(0.0)[1]
    return REFLECTION * math.sqrt(p_alt * p_ground) * (mach * mach - 1.0) ** 0.125 * (length / alt) ** 0.75


def boom_calibration() -> dict:
    """Fit the shape factor  K_S = c * K_L^0.5  to the published Concorde boom.

    K_L is the lift parameter of Carlson's simplified method (NASA TP-1122): heavier,
    shorter aircraft at lower pressure make a stronger boom. One published point
    fixes c; a second (SR-71), where available, is used only to report the error.
    """
    need = ("concorde_boom_pa", "concorde_cruise_mass_kg", "concorde_length_m", "concorde_boom_alt_m",
            "concorde_boom_mach")
    if any(src(k) is None for k in need):
        return {"ok": False, "missing": [k for k in need if src(k) is None]}
    M, h, W, L = src("concorde_boom_mach"), src("concorde_boom_alt_m"), src("concorde_cruise_mass_kg") * G0, src("concorde_length_m")
    c = src("concorde_boom_pa") / (_boom_shape(M, h, W, L) * math.sqrt(_lift_parameter(M, h, W, L)))
    out = {"ok": True, "c": c, "check": None}
    if all(src(k) is not None for k in ("sr71_boom_pa", "sr71_boom_mass_kg", "sr71_length_m", "sr71_boom_alt_m", "sr71_boom_mach")):
        M, h, W, L = src("sr71_boom_mach"), src("sr71_boom_alt_m"), src("sr71_boom_mass_kg") * G0, src("sr71_length_m")
        pred = c * math.sqrt(_lift_parameter(M, h, W, L)) * _boom_shape(M, h, W, L)
        out["check"] = {"name": "SR-71", "model": pred, "published": src("sr71_boom_pa"),
                        "error_pct": 100.0 * (pred / src("sr71_boom_pa") - 1.0)}
    return out


# [tutorial:boom]
def boom(mach: float, alt: float, mass: float, length: float, cal: dict | None = None) -> dict:
    """Peak ground overpressure [Pa] and perceived loudness [PLdB] of an unshaped (N-wave) boom."""
    cal = cal or boom_calibration()
    cutoff = cutoff_mach(alt)
    if mach <= cutoff:
        return {"reaches_ground": False, "overpressure": 0.0, "pldb": None, "cutoff_mach": cutoff}
    if not cal.get("ok"):
        return {"reaches_ground": True, "overpressure": None, "pldb": None, "cutoff_mach": cutoff}
    dp = cal["c"] * math.sqrt(_lift_parameter(mach, alt, mass * G0, length)) * _boom_shape(mach, alt, mass * G0, length)
    pl = None
    if src("concorde_boom_pldb") is not None:
        # for booms of the same shape, loudness follows pressure: +6 dB per doubling
        pl = src("concorde_boom_pldb") + 20.0 * math.log10(dp / src("concorde_boom_pa"))
    return {"reaches_ground": True, "overpressure": dp, "pldb": pl, "cutoff_mach": cutoff}
# [/tutorial]


def cutoff_mach(alt: float) -> float:
    """Fastest speed at which the boom bends away before reaching the ground.

    Sound travels faster in the warm air near the ground, which bends the boom
    upward. In still, standard air it never lands if the aircraft's speed over
    the ground is below the speed of sound at the ground. Wind and temperature
    move this number by roughly +/-0.1.
    """
    return isa(0.0)[3] / isa(alt)[3]


def boom_study(a, design: Design, geom: dict, sweep: list) -> dict:
    cal = boom_calibration()
    mid = 0.5 * (design.mission.cruise["mass_start"] + design.mission.cruise["mass_end"])
    alt = 0.5 * (design.mission.cruise["alt_start"] + design.mission.cruise["alt_end"])
    base = boom(a["cruise_mach"], alt, mid, geom["length"], cal)
    start = boom(a["cruise_mach"], design.mission.cruise["alt_start"], design.mission.cruise["mass_start"], geom["length"], cal)
    by_mach = []
    for m10 in range(10, int(round(a["cruise_mach"] * 10)) + 1):
        M = m10 / 10.0
        hh = max(climb_altitude(a, M), 11000.0) + 1750.0      # this aircraft, mid-cruise mass, cruising at that speed
        b = boom(M, hh, mid, geom["length"], cal)
        by_mach.append({"mach": M, "alt": hh, **b})
    return {"calibration": cal, "cruise": base, "cruise_start": start, "cruise_alt": alt, "cruise_mass": mid,
            "by_mach": by_mach, "cutoff_mach": cutoff_mach(12000.0), "accuracy_pct": 30}


# ----------------------------------------------------------------------------- airport noise
def stage3_lateral_limit(mtow_kg: float) -> float:
    """14 CFR Part 36 Appendix B, Stage 3 lateral limit [EPNdB]: 94 up to 35 t, 103 from 400 t, log-linear between."""
    t = min(max(mtow_kg / 1000.0, 35.0), 400.0)
    return 94.0 + 9.0 * math.log10(t / 35.0) / math.log10(400.0 / 35.0)


def noise_study(a, design: Design) -> dict:
    """Take-off jet noise at the lateral (sideline) point, scaled from Concorde.

    Jet mixing noise power goes as thrust times jet speed to the sixth power
    (the eighth-power law written for a given thrust). The level is anchored to
    Concorde's certificated lateral level. Fan, airframe and shock noise are
    not modelled, and neither are the flyover and approach points. Accuracy
    about +/-5 dB. Simplification: Concorde's jet speed is taken as its
    published take-off thrust divided by its published airflow.
    """
    m_lof = design.aircraft.liftoff_speed() / isa(0.0)[3]
    power = 1.0 if a["takeoff_afterburner"] else 0.5
    o = design.engine.run(m_lof, 0.0, power)
    n = a["n_engines"]
    thrust = n * o["gross_thrust"]
    v_jet = o["V9"]
    limit3 = stage3_lateral_limit(design.mtow)
    out = {"jet_speed": v_jet, "thrust_total": thrust, "stage3_lateral": limit3,
           "stage5_guide": limit3 - 17.0 / 3.0, "afterburner": bool(a["takeoff_afterburner"])}
    need = ("concorde_noise_lateral_epndb", "concorde_thrust_kn", "concorde_airflow_kg_s")
    if any(src(k) is None for k in need):
        out.update(ok=False, missing=[k for k in need if src(k) is None])
        return out
    f_c = 4.0 * src("concorde_thrust_kn") * 1e3
    v_c = src("concorde_thrust_kn") * 1e3 / src("concorde_airflow_kg_s")
    level = lambda F, V: src("concorde_noise_lateral_epndb") + 10 * math.log10(F / f_c) + 60 * math.log10(V / v_c)
    lvl = level(thrust, v_jet)
    target = out["stage5_guide"]
    v_ok = v_c * 10 ** ((target - src("concorde_noise_lateral_epndb") - 10 * math.log10(thrust / f_c)) / 60.0)
    ab = design.engine.run(m_lof, 0.0, 1.0)
    out.update(ok=True, level=lvl, over_stage3=lvl - limit3, over_stage5=lvl - target, concorde_jet_speed=v_c,
               jet_speed_needed=v_ok, extra_air_needed=max(v_jet / v_ok - 1.0, 0.0),
               level_with_afterburner=level(n * ab["gross_thrust"], ab["V9"]), accuracy_db=5)
    return out


# ----------------------------------------------------------------------------- one real route
def _specific_range(design: Design, mach: float, alt: float, mass: float):
    """Metres flown per kilogram of fuel in level flight, and the throttle needed."""
    eng, n = design.engine, design.a["n_engines"]
    drag = design.aircraft.drag(mach, alt, mass)[0]
    full = eng.run(mach, alt, 1.0)
    if n * full["thrust"] <= drag:
        return None
    lo, hi = 0.0, 1.0
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if n * eng.run(mach, alt, mid)["thrust"] < drag:
            lo = mid
        else:
            hi = mid
    o = eng.run(mach, alt, hi)
    return mach * isa(alt)[3] / (n * o["fuel_flow"])


def _best_alt(design: Design, mach: float, mass: float) -> float:
    p = mass * G0 / (0.7 * mach * mach * design.aircraft.wing_area * design.aircraft.cl_best(mach))
    from .atmosphere import altitude_from_pressure
    return min(max(altitude_from_pressure(p), 9000.0), cruise_band(design.a)[1])


def route_study(a, design: Design) -> dict:
    """One real city pair flown three ways. Land and sea distances are approximate (assumed split)."""
    route = {"name": "Chicago to London", "legs": [("land", 2300e3, "United States and Canada"),
                                                   ("sea", 3300e3, "North Atlantic"), ("land", 750e3, "Ireland and Britain")]}
    total = sum(leg[1] for leg in route["legs"])
    mis = design.mission
    climb_d, desc_d = mis.dist["climb"], mis.dist["descent"]
    quiet = round(cutoff_mach(12000.0) - 0.05, 2)     # a margin under the still-air cut-off

    def fly(speed_for):
        mass = design.mtow - mis.fuel["take-off"]
        t = mis.time["take-off"]
        fuel, segs, x = mis.fuel["take-off"], [], 0.0
        for kind, dist, where in route["legs"]:
            mach = speed_for(kind)
            n_steps = 6
            for _ in range(n_steps):
                alt = _best_alt(design, mach, mass)
                sr = _specific_range(design, mach, alt, mass)
                if sr is None:
                    return None
                step = dist / n_steps
                burn = step / sr
                mass -= burn
                fuel += burn
                t += step / (mach * isa(alt)[3])
            segs.append({"kind": kind, "where": where, "from_km": x / 1e3, "to_km": (x + dist) / 1e3, "mach": mach})
            x += dist
        # climbing and slowing down cost extra time and fuel compared with cruising the same distance
        extra_fuel = (mis.fuel["climb"] + mis.fuel["descent"]) * 0.45
        extra_time = (mis.time["climb"] + mis.time["descent"]) * 0.35
        return {"time": t + extra_time, "fuel": fuel + extra_fuel, "segments": segs}

    M = a["cruise_mach"]
    cases = {"fast everywhere": fly(lambda k: M), "quiet over land": fly(lambda k: M if k == "sea" else quiet),
             "subsonic over land": fly(lambda k: M if k == "sea" else 0.92)}
    airliner_time = total / (0.85 * isa(11000.0)[3]) + 25 * 60
    return {"route": route["name"], "distance": total, "quiet_mach": quiet, "cases": cases,
            "airliner_time": airliner_time, "fuel_available": design.masses["trip_fuel"],
            "note": "Land and sea distances are an approximate split of the great-circle route (assumed)."}


# ----------------------------------------------------------------------------- checks against real aircraft
def aircraft_checks(a) -> list:
    """Run the sizing model on the published missions of real aircraft and compare fuel fractions."""
    rows = []
    cases = (("Concorde", "concorde", dict(takeoff_afterburner=1, n_engines=4, comp_pr=15.5, cruise_dry=1)),
             ("SR-71A", "sr71", dict(takeoff_afterburner=1, n_engines=2, comp_pr=8.8, cit_close_start=720.0, cit_max=760.0)))
    for name, key, eng in cases:
        need = [f"{key}_{f}" for f in ("cruise_mach", "range_km", "mtow_kg", "fuel_kg", "payload_kg")]
        if any(src(k) is None for k in need):
            rows.append({"aircraft": name, "ok": False, "missing": [k for k in need if src(k) is None]})
            continue
        b = Assumptions(dict(a))
        for k, v in eng.items():
            b[k] = v
        b["cruise_mach"], b["range_km"] = src(f"{key}_cruise_mach"), src(f"{key}_range_km")
        b["n_pax"], b["pax_mass"] = 1, src(f"{key}_payload_kg")
        b["use_bypass"], b["reserve_frac"], b["taxi_fuel_frac"] = 0, 0.0, 0.0
        try:
            d = size_design(b, fine=False)
            fuel_frac = d.masses["trip_fuel"] / d.mtow
            isp = d.mission.cruise["isp"]
        except Exception:
            rows.append({"aircraft": name, "ok": False, "missing": ["model failed to converge"]})
            continue
        pub = src(f"{key}_fuel_kg") / src(f"{key}_mtow_kg")
        rows.append({"aircraft": name, "ok": True, "mach": b["cruise_mach"], "range_km": b["range_km"],
                     "fuel_fraction_model": fuel_frac, "fuel_fraction_published": pub,
                     "error_pct": 100.0 * (fuel_frac / pub - 1.0), "cruise_isp_model": isp,
                     "closed": d.closed, "mtow_model": d.mtow if d.closed else None,
                     "mtow_published": src(f"{key}_mtow_kg"),
                     "note": "Published figure is total fuel capacity; model figure is trip fuel for the published range."})
    return rows
