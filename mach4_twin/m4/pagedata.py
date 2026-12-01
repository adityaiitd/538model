"""Collects the model output the walkthrough page needs into one JSON-ready dictionary."""
from __future__ import annotations

import math
import re
import textwrap
from pathlib import Path

from .engine import HEALTH_LABELS
from .twin.estimator import ESTIMATED
from .twin.sensors import SENSORS

ROOT = Path(__file__).resolve().parent.parent

SWEEP_KEYS = ("mach", "alt", "mode", "thrust", "thrust_dry", "isp", "fuel_flow", "T0", "P0", "V0", "Tt2", "Pt2",
              "Tt3", "Pt3", "Tt4", "Pt4", "Tt5", "Pt5", "Tt6", "Pt6", "Tt7", "Pt7", "T9", "P9", "V9",
              "m_core", "m_bypass", "m_dump", "m_air", "door_core", "door_bypass", "bypass_share", "n", "pr_comp",
              "epr", "a8", "a9", "pi_inlet", "capture_ratio", "shock_betas", "shock_machs", "m_terminal", "phi",
              "throttle", "margin_t4", "margin_cit", "margin_surge", "margin_unstart", "margin_material",
              "margin_fuel", "margin_liner", "margin_duct", "th_T_fuel", "th_T_skin", "th_q_total",
              "th_heat_sink_used", "th_T_liner_film", "fuel_core", "fuel_ram")
MISSION_EXTRA = ("t", "dist", "phase", "mass", "thrust_total", "drag", "ld", "fuel_flow_total")


def _r(x, sig=4):
    """Round to `sig` significant figures; pass everything else through."""
    if isinstance(x, bool) or x is None or isinstance(x, (str, int)):
        return x
    if isinstance(x, float):
        if math.isnan(x) or math.isinf(x):
            return None
        if x == 0.0:
            return 0
        return round(x, sig - 1 - int(math.floor(math.log10(abs(x)))))
    if isinstance(x, dict):
        return {k: _r(v, sig) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_r(v, sig) for v in x]
    return x


def columns(rows, keys):
    return {k: _r([r.get(k) for r in rows]) for k in keys}


def snippets() -> dict:
    """Code blocks marked '# [tutorial:name]' ... '# [/tutorial]' in the model source."""
    out = {}
    for path in sorted((ROOT / "m4").rglob("*.py")):
        lines = path.read_text().splitlines()
        name, start, buf = None, 0, []
        for i, line in enumerate(lines, 1):
            m = re.match(r"\s*# \[tutorial:(\w+)\]", line)
            if m:
                name, start, buf = m.group(1), i + 1, []
            elif re.match(r"\s*# \[/tutorial\]", line) and name:
                code = textwrap.dedent("\n".join(buf)).rstrip()
                if name in out:            # several marked blocks with one name are shown together
                    out[name]["code"] += "\n\n" + code
                else:
                    out[name] = {"file": str(path.relative_to(ROOT)), "line": start, "code": code}
                name = None
            elif name:
                buf.append(line)
    return out


def program(R) -> dict:
    """Aircraft-level results for the page: body, boom and noise, cost, plan."""
    from .program import cite, src
    growth = []
    for r in R["growth"]:
        row = {k: r.get(k) for k in ("seats", "closed", "mtow", "wing_area", "takeoff_thrust_each", "baseline_engines_needed",
                                     "changes", "step", "geometry", "fuel_per_seat_km", "trip_time")}
        if r["closed"]:
            c200 = next(x for x in r["cost"]["by_quantity"] if x["quantity"] == 200)
            row.update(fuel_total=r["masses"]["fuel_total"], ticket=c200["likely"]["flight"]["ticket"], price=c200["likely"]["price"])
        growth.append(row)
    compare = []
    for name, key in (("Concorde", "concorde"), ("Boom Overture", "overture"), ("Gulfstream G700", "g700")):
        if src(f"{key}_length_m") and src(f"{key}_span_m"):
            compare.append({"name": name, "length": src(f"{key}_length_m"), "span": src(f"{key}_span_m"),
                            "seats": src(f"{key}_seats"), "url": cite(f"{key}_length_m")["url"], "date": cite(f"{key}_length_m")["date"],
                            "swept": key == "g700"})
    b = R["boom"]
    keys = ("faa_boom_limit_pa", "faa_law_today", "faa_low_boom", "concorde_boom_pa", "sr71_boom_pa", "concorde_boom_pldb", "x59_pldb",
            "boomless_mach", "concorde_noise_lateral_epndb", "stage3_rule", "stage5_rule", "supersonic_noise_rule", "house_bill_noise",
            "jet_fuel_usd_per_kg", "fare_nyc_lon", "fare_mia_gru", "fare_sea_tyo", "concorde_fare", "overture_price_usd",
            "overture_dev_cost_company", "overture_dev_cost_analysts", "a350_dev_cost", "g700_cost_per_hour", "cpi_latest",
            "concorde_mtow_kg", "sr71_mtow_kg", "xb1_timeline", "cert_time", "hermeus_chimera", "boom_symphony", "concorde_built", "concorde_time")
    return {
        "glance": R["glance"], "growth": growth, "compare": compare, "mach": R["mach_sweep"],
        "boom": {"by_mach": b["by_mach"], "cruise": b["cruise"], "cutoff_mach": b["cutoff_mach"], "accuracy_pct": b["accuracy_pct"],
                 "check": b["calibration"].get("check"), "limit_pa": src("faa_boom_limit_pa"), "concorde_pa": src("concorde_boom_pa"),
                 "sr71_pa": src("sr71_boom_pa"), "concorde_pldb": src("concorde_boom_pldb"), "x59_pldb": src("x59_pldb")},
        "noise": {**R["noise"], "concorde_level": src("concorde_noise_lateral_epndb")},
        "route": R["route"], "cost": R["cost"],
        "fares": [{"route": n, "one_way": src(k) / 2, "key": k} for k, n in (("fare_nyc_lon", "New York to London"),
                  ("fare_mia_gru", "Miami to Sao Paulo"), ("fare_sea_tyo", "Seattle to Tokyo")) if src(k)],
        "plan": R["plan"], "checks": R["aircraft_checks"],
        "sources": {k: {"url": cite(k).get("url", ""), "date": cite(k).get("date", ""), "text": cite(k).get("text", ""),
                        "value": cite(k).get("value")} for k in keys},
    }


def build(R) -> dict:
    d, a = R["design"], R["design"].a
    mis = d.mission
    nz_rows, nz_best = R["nozzle_sweep"]
    cs = R["cruise_state"]
    return _r({
        "meta": {
            "cruise_mach": a["cruise_mach"], "range_design": a["range_km"], "range_asked": R["closure"]["range_asked"],
            "closes_as_asked": R["closure"]["closes_as_asked"], "n_engines": a["n_engines"], "n_pax": a["n_pax"],
            "mtow": d.mtow, "wing_area": d.aircraft.wing_area, "capture_area": d.size.capture_area,
            "core_flow": d.size.core_flow, "duct_area": d.size.duct_area, "masses": d.masses,
            "cruise": mis.cruise, "fuel": mis.fuel, "dist": mis.dist, "time": mis.time,
            "cruise_alt": cs["alt"], "cruise_throttle": cs["throttle"], "transition": R["transition"],
            "comp_pr": a["comp_pr"], "lhv": a["fuel_lhv"], "fuel_stoich": a["fuel_stoich"],
            "fuel_t_tank": a["fuel_t_tank"], "fuel_limit_throttle": R["fuel_limit_throttle"],
            "twin_accuracy": R["twin_accuracy"], "use_bypass": a["use_bypass"],
            "takeoff_afterburner": a["takeoff_afterburner"],
        },
        "limits": {k: a[k] for k in ("t4_max", "t3_max", "cit_max", "t7_max", "liner_t_max", "duct_t_max",
                                     "fuel_t_max", "epr_door_closed", "epr_door_open", "blade_t_max")},
        "atmosphere": columns(R["atmosphere"], ("alt", "T", "p", "rho", "a")),
        "sweep": columns(R["sweep"], SWEEP_KEYS),
        "compressor": columns(R["compressor_sweep"], SWEEP_KEYS),
        "burner": columns(R["burner_sweep"], ("T3", "T4", "f", "air_per_fuel", "phi")),
        "ram": columns(R["ram_sweep"], SWEEP_KEYS),
        "nozzle": {**columns(nz_rows, SWEEP_KEYS + ("area_ratio", "expansion", "gross_thrust", "npr")),
                   "p_ratio": _r([r["P9"] / r["P0"] for r in nz_rows]),
                   "best": {"area_ratio": nz_best["area_ratio"], "thrust": nz_best["thrust"],
                            "npr": nz_best["npr"], "V9": nz_best["V9"], "V0": nz_best["V0"]}},
        "twin": {
            "params": [{"key": p, "label": HEALTH_LABELS[p]} for p in ESTIMATED],
            "sensors": {s.key: {"label": s.label, "unit": s.unit} for s in SENSORS},
            "scenarios": R["break_it"],
        },
        "mission": columns(mis.history, MISSION_EXTRA + SWEEP_KEYS),
        "validation": [{k: r[k] for k in ("group", "check", "model", "reference", "unit", "error_pct")}
                       for r in R["validation"]],
        "constraints": [{k: r[k] for k in ("name", "mach", "required", "available", "ratio")} for r in d.constraints],
        "snippets": snippets(),
        "program": program(R),
    })
