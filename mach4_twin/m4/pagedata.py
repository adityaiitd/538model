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
            "twin_accuracy": R["twin_accuracy"],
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
    })
