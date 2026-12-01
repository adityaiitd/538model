#!/usr/bin/env python3
"""One command to produce everything:  python run.py

Sizes the aircraft and engine, flies the mission, runs the validation checks,
the sensitivity study and the digital-twin demonstrations, then writes
    outputs/data/      tables (CSV, JSON)
    outputs/plots/     figures (PNG)
    docs/              design_report.md and assumptions.md
    walkthrough/       index.html, the interactive tutorial

Options:
    --range KM       design range to ask for (default: the brief's 7500)
    --keep-range     do not shorten the range if the mission fails to close
    --quick          skip the sensitivity study (about half the run time)
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

from m4 import cost, pagedata, plan, plots, program, program_report, report, studies
from m4.architecture import trade
from m4.assumptions import Assumptions
from m4.engine import HEALTH_LABELS
from m4.sizing import find_design, size_design
from m4.validation import run_all

ROOT = Path(__file__).resolve().parent
DATA, PLOTS, DOCS = ROOT / "outputs" / "data", ROOT / "outputs" / "plots", ROOT / "docs"


def _csv(path, rows, keys=None):
    keys = keys or [k for k, v in rows[0].items() if not isinstance(v, (list, dict))]
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(keys)
        for r in rows:
            w.writerow(["" if r.get(k) is None else (f"{r[k]:.6g}" if isinstance(r[k], float) else r[k]) for k in keys])


def _first_mach(sweep, test):
    return next((r["mach"] for r in sweep if test(r)), None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--range", type=float, default=None)
    ap.add_argument("--keep-range", action="store_true")
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args(argv)
    for p in (DATA, PLOTS, DOCS):
        p.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def stage(msg):
        print(f"[{time.time() - t0:5.1f}s] {msg}", flush=True)

    a = Assumptions({"range_km": args.range} if args.range else None)
    stage("Sizing the aircraft and engines")
    if args.keep_range:
        design = size_design(a)
        closure = {"range_asked": a["range_km"], "range_design": a["range_km"], "closes_as_asked": design.closed,
                   "payload_frac_asked": design.masses["payload_fraction"], "target": a["closure_payload_frac"],
                   "payload_frac_design": design.masses["payload_fraction"], "levers": []}
    else:
        design, closure = find_design(a)
    a = design.a
    R = {"design": design, "closure": closure}
    print(f"         take-off mass {design.mtow / 1e3:.1f} t at {a['range_km']:.0f} km "
          f"(asked {closure['range_asked']:.0f} km, closes as asked: {closure['closes_as_asked']})")

    stage("Architecture and fuel trade")
    R["trade"] = trade(Assumptions(), closure["range_asked"], closure["range_design"])
    R["range_trade"] = studies.range_trade(Assumptions())

    stage("Envelope sweeps")
    R["sweep"] = studies.climb_sweep(design)
    R["envelope"] = studies.envelope(design)
    R["atmosphere"] = studies.atmosphere_table()
    R["cruise_state"] = cs = studies.cruise_state(design)
    R["compressor_sweep"] = studies.compressor_sweep(design)
    R["burner_sweep"] = studies.burner_sweep(design)
    R["ram_sweep"] = studies.ram_sweep(design, cs)
    R["nozzle_sweep"] = studies.nozzle_sweep(design, cs)
    sw = R["sweep"]
    R["transition"] = {
        "bypass_opens": _first_mach(sw, lambda r: r["door_bypass"] > 0.0 and r["mach"] > 1.0),
        "bypass_open": _first_mach(sw, lambda r: r["door_bypass"] >= 1.0 and r["mach"] > 1.0),
        "core_closing": _first_mach(sw, lambda r: r["door_core"] < 1.0),
        "ramjet_from": _first_mach(sw, lambda r: r["mode"] == "ramjet"),
    }
    R["nozzle_range"] = {"a8_min": min(r["a8"] for r in sw + R["ram_sweep"][8:]), "a8_max": max(r["a8"] for r in sw),
                         "a9_max": max(r["a9"] for r in sw)}
    over = [r["throttle"] for r in R["ram_sweep"] if r["th_T_fuel"] > a["fuel_t_max"]]
    R["fuel_limit_throttle"] = max(over) if over else 0.0

    stage("Validation checks")
    R["validation"] = run_all(a)

    stage("Digital twin: fault injection and mission tracking")
    R["break_it"] = studies.break_it(design, cs)
    R["mission_twin"] = studies.mission_twin(design, DATA / "sensor_stream_sample.csv")
    R["twin_accuracy"] = max(abs(b["final"][b["component"]] + b["severity"]) for b in R["break_it"])

    stage("Aircraft studies: seats, cruise speed, boom, noise, route, cost, plan")
    R["growth"] = program.growth_study(a)
    R["geometry"] = R["growth"][0]["geometry"]
    R["mach_sweep"] = program.mach_sweep(a, closure["range_asked"])
    R["boom"] = program.boom_study(a, design, R["geometry"], R["mach_sweep"])
    R["noise"] = program.noise_study(a, design)
    R["route"] = program.route_study(a, design)
    R["aircraft_checks"] = program.aircraft_checks(a)
    R["cost"] = R["growth"][0]["cost"]
    R["plan"] = plan.plan()
    R["sources"] = program.curated()
    R["glance"] = program_report.glance(R)

    if args.quick:
        stage("Sensitivity study skipped (--quick)")
        R["sensitivity"] = []
    else:
        stage("Sensitivity study (re-sizing the aircraft for every assumption)")
        R["sensitivity"] = studies.sensitivity(design)

    stage("Writing tables")
    hist = design.mission.history
    _csv(DATA / "climb_sweep.csv", sw)
    _csv(DATA / "mission_history.csv", hist)
    _csv(DATA / "validation.csv", R["validation"])
    _csv(DATA / "sizing_constraints.csv", design.constraints)
    if R["sensitivity"]:
        _csv(DATA / "sensitivity.csv", R["sensitivity"])
    (DATA / "envelope.json").write_text(json.dumps(pagedata._r(R["envelope"])))
    (DATA / "twin_break_it.json").write_text(json.dumps(pagedata._r(R["break_it"])))
    (DATA / "twin_mission.json").write_text(json.dumps(pagedata._r(R["mission_twin"])))
    summary = {"closure": closure, "masses": design.masses, "engine_size": vars(design.size),
               "wing_area": design.aircraft.wing_area, "mission": {"fuel": design.mission.fuel,
               "dist": design.mission.dist, "time": design.mission.time, "cruise": design.mission.cruise,
               "min_thrust_over_drag": design.mission.min_td, "flags": design.mission.flags},
               "transition": R["transition"], "nozzle_range": R["nozzle_range"], "architecture": R["trade"],
               "range_trade": R["range_trade"]}
    (DATA / "design_summary.json").write_text(json.dumps(pagedata._r(summary, 5), indent=1))
    page = pagedata.build(R)
    (DATA / "walkthrough_data.json").write_text(json.dumps(page, separators=(",", ":")))

    stage("Drawing plots")
    plots.thrust_isp(sw, PLOTS / "thrust_isp_vs_mach.png")
    plots.station_temps(sw, a, PLOTS / "station_temps_vs_mach.png")
    plots.mode_map(sw, a, PLOTS / "mode_transition_map.png")
    plots.margins(hist, PLOTS / "margins_mission.png")
    plots.mission_profile(hist, PLOTS / "mission_profile.png")
    plots.envelope_map(R["envelope"], sw, PLOTS / "thrust_envelope.png")
    plots.twin_tracking(R["mission_twin"], HEALTH_LABELS, PLOTS / "twin_tracking.png")
    plots.range_cliff(R["range_trade"], closure["range_design"], closure["range_asked"], PLOTS / "range_cliff.png")
    if R["sensitivity"]:
        plots.tornado(R["sensitivity"], PLOTS / "sensitivity_tornado.png")

    stage("Writing the report")
    (DOCS / "design_report.md").write_text(report.design_report(R))
    program_report.write_all(R, DOCS, PLOTS)
    (DATA / "program.json").write_text(json.dumps(pagedata._r(pagedata.program(R), 5), indent=1))
    if R["sensitivity"]:
        (DOCS / "assumptions.md").write_text(report.assumptions_doc(R))

    stage("Building the walkthrough page")
    try:
        from walkthrough.build import build as build_page
        out = build_page(page)
        print(f"         {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.0f} kB)")
    except ModuleNotFoundError:
        print("         walkthrough/build.py not found; skipped")
    stage("Done")
    return R


if __name__ == "__main__":
    main()
