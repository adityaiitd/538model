"""Studies run on the converged design: sweeps, sensitivities and twin demonstrations.

Everything the plots, the report and the walkthrough page show comes from the
functions in this file.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from .assumptions import Assumptions
from .atmosphere import P_SL, T_SL, isa
from .burner import fuel_to_reach
from .engine import HEALTH_LABELS, Engine
from .gas import G0
from .mission import Mission, climb_altitude
from .sizing import MTOW_CAP, Design, restart_point, size_design
from .twin.estimator import ESTIMATED, HealthEstimator
from .twin.sensors import SENSORS, read_model, sigma
from .twin.sources import SyntheticSource, write_csv
from .twin.state import DigitalTwin


# ----------------------------------------------------------------------------- sweeps
def climb_sweep(d: Design, step: float = 0.05) -> list:
    """Full-throttle engine state at every Mach number along the climb path."""
    rows = []
    n = int(round(d.a["cruise_mach"] / step))
    for i in range(n + 1):
        M = i * step
        alt = climb_altitude(d.a, M)
        o = d.engine.run(M, alt, 1.0)
        if M < 2.5:
            dry = d.engine.run(M, alt, 0.5)
            o["thrust_dry"], o["isp_dry"] = dry["thrust"], dry["isp"]
        else:
            o["thrust_dry"] = o["isp_dry"] = None
        mass = d.mtow * (0.97 if M < 1 else 0.93 if M < 2 else 0.88)
        o["drag_per_engine"] = d.aircraft.drag(M, alt, mass)[0] / d.a["n_engines"] if M >= 0.3 else None
        rows.append(o)
    return rows


def envelope(d: Design) -> dict:
    """Full-throttle thrust and specific impulse over the Mach-altitude envelope."""
    machs = [0.25 * i for i in range(17)]
    alts = [2000.0 * i for i in range(15)]
    thrust, isp, mode = [], [], []
    for alt in alts:
        tr, ir, mr = [], [], []
        for M in machs:
            q = 0.7 * isa(alt)[1] * M * M
            if (M > 0.4 and q < 8e3) or q > 90e3:       # outside the flyable corridor
                tr.append(None), ir.append(None), mr.append(None)
                continue
            o = d.engine.run(M, alt, 1.0)
            tr.append(o["thrust"]), ir.append(o["isp"]), mr.append(o["mode"])
        thrust.append(tr), isp.append(ir), mode.append(mr)
    return {"mach": machs, "alt": alts, "thrust": thrust, "isp": isp, "mode": mode}


def atmosphere_table() -> list:
    return [dict(zip(("alt", "T", "p", "rho", "a"), (500.0 * i,) + isa(500.0 * i))) for i in range(61)]


def compressor_sweep(d: Design) -> list:
    """Shaft speed from idle to maximum at sea level, standing still, no afterburner."""
    rows = []
    for i in range(21):
        o = d.engine.run(0.0, 0.0, 0.5 * i / 20)
        rows.append(o)
    return rows


def burner_sweep(d: Design) -> list:
    """Fuel needed to reach each burner exit temperature, from the sea-level compressor exit state."""
    e = d.engine
    T3 = e.run(0.0, 0.0, 0.5)["Tt3"]
    rows = []
    for i in range(33):
        T4 = 900.0 + 25.0 * i
        f = fuel_to_reach(e.gas, T3, T4, 0.0, d.a["fuel_lhv"], d.a["burner_eta"])
        rows.append({"T3": T3, "T4": T4, "f": f, "air_per_fuel": 1.0 / f, "phi": f / d.a["fuel_stoich"]})
    return rows


def cruise_state(d: Design) -> dict:
    """Mid-cruise mass, altitude and throttle, used by the cruise sweeps."""
    mis = Mission(d.a, d.aircraft, d.engine)
    mass = 0.5 * (d.mission.cruise["mass_start"] + d.mission.cruise["mass_end"])
    alt, drag, ld, throttle, o, ok = mis.cruise_point(mass)
    return {"mass": mass, "alt": alt, "drag": drag, "ld": ld, "throttle": throttle, "point": o}


def ram_sweep(d: Design, cs: dict) -> list:
    """Throttle from zero to full at Mach 4, mid-cruise altitude."""
    return [d.engine.run(d.a["cruise_mach"], cs["alt"], i / 40) for i in range(41)]


def ram_sweep_engine(d: Design, cs: dict) -> list:
    """Kept for callers that want only the afterburner range (throttle 50% to 100%)."""
    return ram_sweep(d, cs)[20:]


def nozzle_sweep(d: Design, cs: dict) -> list:
    """Exit area from 'no widening' to far too wide, at the mid-cruise operating point."""
    rows = []
    for i in range(46):
        ar = 1.0 + 0.25 * i
        o = d.engine.run(d.a["cruise_mach"], cs["alt"], cs["throttle"], area_ratio=ar)
        o["area_ratio"] = ar
        rows.append(o)
    best = d.engine.run(d.a["cruise_mach"], cs["alt"], cs["throttle"])
    best["area_ratio"] = best["a9"] / best["a8"]
    return rows, best


# ----------------------------------------------------------------------------- sensitivity
def _default_unc(p) -> float:
    if p.unc:
        return p.unc
    v = p.value
    if 0.0 < v <= 1.0:
        return min(0.02, 0.5 * (1.0 - v)) if v > 0.5 else 0.1 * v
    return 0.05 * abs(v)


_SKIP = {"n_pax", "n_engines", "cruise_mach", "range_km", "cruise_alt_min", "cruise_alt_max",
         "inlet_n_oblique", "closure_payload_frac"}


def _case(args):
    base, key, value, start = args
    a = Assumptions(base)
    a[key] = value
    try:
        d = size_design(a, fine=False, start=start)
        if not d.closed:
            return key, value, None, None
        return key, value, d.mtow, d.masses["trip_fuel"]
    except Exception:           # a perturbation can push the model outside its valid range
        return key, value, None, None


def sensitivity(d: Design, workers: int = 4) -> list:
    """Move every assumption by its uncertainty, both ways, and re-size the aircraft each time."""
    base = dict(d.a)
    start = restart_point(d)
    ref = size_design(d.a, fine=False, start=start)
    jobs, meta = [], {}
    for key, p in d.a.meta.items():
        if key in _SKIP or p.kind == "given":
            continue
        unc = _default_unc(p)
        meta[key] = (p, unc)
        for sign in (+1, -1):
            jobs.append((base, key, d.a[key] + sign * unc, start))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_case, jobs, chunksize=4))
    by_key = {}
    for key, value, mtow, fuel in results:
        by_key.setdefault(key, []).append((value, mtow, fuel))
    rows = []
    for key, runs in by_key.items():
        p, unc = meta[key]
        out = []
        for value, mtow, fuel in runs:
            out.append({"value": value, "closed": mtow is not None,
                        "mtow_pct": 100.0 * (mtow / ref.mtow - 1.0) if mtow else None})
        worst = max(out, key=lambda r: 1e9 if not r["closed"] else r["mtow_pct"])
        best = min(out, key=lambda r: 1e9 if not r["closed"] else r["mtow_pct"])
        rows.append({"key": key, "label": p.label or p.note.split(". ")[0].split(";")[0], "note": p.note, "kind": p.kind, "unit": p.unit,
                     "value": d.a[key], "unc": unc, "unc_is_default": not p.unc,
                     "worse_value": worst["value"], "worse_closed": worst["closed"],
                     "worse_mtow_pct": worst["mtow_pct"], "better_value": best["value"],
                     "better_mtow_pct": best["mtow_pct"],
                     "impact": 1e3 if not worst["closed"] else abs(worst["mtow_pct"])})
    rows.sort(key=lambda r: -r["impact"])
    return rows


def range_trade(a, ranges=(4500.0, 5000.0, 5500.0, 6000.0, 6500.0, 6750.0, 7000.0, 7250.0)) -> list:
    """Take-off mass against design range: shows how close the baseline sits to the cliff."""
    from .sizing import payload_fraction
    rows = []
    for r in ranges:
        pf = payload_fraction(a.with_(range_km=r))
        rows.append({"range_km": r, "payload_fraction": pf,
                     "mtow": a.payload_kg / pf if pf > a.payload_kg / MTOW_CAP else None})
    return rows


# ----------------------------------------------------------------------------- twin demonstrations
BREAK_IT = (
    # health key, flight Mach, throttle, what the reader is told
    ("comp_eff", 2.0, 1.0, "Compressor blades worn or dirty"),
    ("comp_flow", 2.0, 1.0, "Compressor passes less air"),
    ("turb_eff", 2.0, 1.0, "Turbine blades eroded"),
    ("inlet_recovery", None, None, "Inlet loses pressure"),
    ("ram_eff", None, None, "Afterburner burns less completely"),
)


def break_it(d: Design, cs: dict, severities=(1, 2, 3, 4, 5), steps: int = 60, onset: int = 10) -> list:
    """For each component and severity: inject the fault, stream noisy sensors, run the estimator."""
    out = []
    for key, mach, throttle, story in BREAK_IT:
        at_cruise = mach is None
        mach = mach or d.a["cruise_mach"]
        alt = cs["alt"] if at_cruise else climb_altitude(d.a, mach)
        throttle = throttle or max(cs["throttle"], 0.75)      # afterburner lit, so its health can be seen
        healthy_o = d.engine.run(mach, alt, throttle)
        clean0 = read_model(healthy_o)
        for sev in severities:
            amount = -sev / 100.0
            truth = lambda t, k=key, x=amount: {k: x if t >= onset else 0.0}
            src = SyntheticSource(d.engine, [(float(t), mach, alt, throttle) for t in range(steps)], truth,
                                  seed=100 + sev)
            records = list(src)
            est = HealthEstimator(d.engine)
            log = [est.update(r) for r in records]
            faulty = d.engine.run(mach, alt, throttle, {key: amount})
            sensors = [s.key for s in SENSORS if clean0[s.key] is not None]
            drift = {k: [(r.values[k] - clean0[k]) / sigma(next(s for s in SENSORS if s.key == k), clean0[k])
                         for r in records] for k in sensors}
            out.append({
                "component": key, "label": HEALTH_LABELS[key], "story": story, "severity": sev,
                "mach": mach, "alt": alt, "throttle": throttle, "mode": healthy_o["mode"], "onset": onset, "at_cruise": at_cruise,
                "sensors": sensors, "drift_sigma": drift,
                "estimate": {p: [100.0 * s["estimate"][p] for s in log] for p in ESTIMATED},
                "final": {p: 100.0 * log[-1]["estimate"][p] for p in ESTIMATED},
                "final_sigma": {p: 100.0 * log[-1]["sigma"][p] for p in ESTIMATED},
                "thrust_change_pct": 100.0 * (faulty["thrust"] / healthy_o["thrust"] - 1.0),
                "fuel_change_pct": 100.0 * (faulty["fuel_flow"] / healthy_o["fuel_flow"] - 1.0),
                "isp_change_pct": 100.0 * (faulty["isp"] / healthy_o["isp"] - 1.0),
                "t4_change": (faulty["Tt4"] - healthy_o["Tt4"]) if healthy_o["Tt4"] else None,
                "surge_change": (faulty["margin_surge"] - healthy_o["margin_surge"]) if healthy_o["margin_surge"] else None,
            })
    return out


def mission_twin(d: Design, csv_path=None) -> dict:
    """Follow one whole flight with the twin while three faults develop."""
    hist = d.mission.history
    t_end = hist[-1]["t"]
    faults = {"comp_eff": ("step", 8 * 60.0, -0.015), "ram_eff": ("step", 0.55 * t_end, -0.025),
              "inlet_recovery": ("ramp", 0.0, -0.015)}

    def truth(t):
        h = {}
        for k, (kind, t0, amount) in faults.items():
            h[k] = amount * (t / t_end) if kind == "ramp" else (amount if t >= t0 else 0.0)
        return h

    schedule = [(h["t"], h["mach"], h["alt"], h["throttle"]) for h in hist if h["phase"] != "take-off"]
    src = SyntheticSource(d.engine, schedule, truth, seed=7)
    records = list(src)
    if csv_path:
        write_csv(csv_path, records)
    twin = DigitalTwin(d.engine)
    log = twin.follow(records)
    return {"t": [s["t"] for s in log],
            "estimate": {p: [100.0 * s["estimate"][p] for s in log] for p in ESTIMATED},
            "sigma": {p: [100.0 * s["sigma"][p] for s in log] for p in ESTIMATED},
            "truth": {p: [100.0 * truth(s["t"]).get(p, 0.0) for s in log] for p in ESTIMATED},
            "thrust_loss_pct": [100.0 * (s["thrust"] / s["thrust_new"] - 1.0) if abs(s["thrust_new"]) > 2e3 else 0.0
                                for s in log],
            "state": {"hours": twin.state.hours, "hot_hours": twin.state.hot_hours,
                      "ram_hours": twin.state.ram_hours, "transitions": twin.state.transitions,
                      "fuel_burned": twin.state.fuel_burned,
                      "worn": twin.state.worn_components()},
            "faults": {k: {"kind": v[0], "t0": v[1], "amount_pct": 100.0 * v[2]} for k, v in faults.items()}}
