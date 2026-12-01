"""System level: validation table, sizing and mission closure, the twin, and the page data."""
import json

import pytest

from m4.engine import healthy
from m4.mission import climb_altitude, cruise_band
from m4.twin.estimator import ESTIMATED, HealthEstimator, least_squares_snapshot
from m4.twin.sensors import SENSORS
from m4.twin.sources import CsvSource, SyntheticSource, write_csv
from m4.twin.state import DigitalTwin
from m4.validation import run_all


def test_validation_table(a):
    rows = run_all(a)
    for r in rows:
        limit = {"Ideal cycles": 1e-3, "Building blocks": 5.0, "J58 engine": 12.0}[r["group"]]
        assert abs(r["error_pct"]) < limit, r["check"]
    assert sum(r["group"] == "Ideal cycles" for r in rows) == 5


def test_design_closes_and_adds_up(design, a):
    m = design.masses
    assert design.closed
    assert m["payload_available"] == pytest.approx(a.payload_kg, rel=0.01)
    assert m["empty"] + m["fuel_total"] + m["payload_available"] == pytest.approx(m["mtow"])
    assert 40e3 < m["mtow"] < 120e3
    assert 0.38 < m["empty_fraction"] < 0.46
    for row in design.constraints:
        assert row["ratio"] > 0.995, row["name"]                # every sizing requirement is met
    assert min(r["ratio"] for r in design.constraints) < 1.01   # and at least one is just met


def test_mission_history_is_consistent(design, a):
    mis, h = design.mission, design.mission.history
    assert not [f for f in mis.flags if "pinch" in f or "less than drag" in f]
    assert mis.total_dist == pytest.approx(a["range_km"] * 1e3, rel=0.01)
    times = [r["t"] for r in h]
    assert times == sorted(times)
    masses = [r["mass"] for r in h]
    assert all(b <= a_ + 1e-6 for a_, b in zip(masses, masses[1:]))
    assert h[0]["mass"] - h[-1]["mass"] == pytest.approx(mis.fuel_burn, rel=0.01)
    cruise = [r for r in h if r["phase"] == "cruise"]
    assert all(r["mode"] in ("turbojet", "afterburning turbojet") for r in cruise)
    assert all(r["thrust_total"] == pytest.approx(r["drag"], rel=2e-3) for r in cruise)
    lo, hi = cruise_band(a)
    assert all(lo - 1 <= r["alt"] <= hi + 1 for r in cruise)
    assert mis.min_td["value"] >= a["td_climb_min"] - 0.02


def test_brief_range_does_not_close(a):
    from m4.sizing import payload_fraction
    assert payload_fraction(a.with_(range_km=7500.0)) < a["closure_payload_frac"]
    assert payload_fraction(a) >= a["closure_payload_frac"]


def _stream(engine, a, key, amount, mach, n=70, seed=5):
    alt = climb_altitude(a, mach)
    return SyntheticSource(engine, [(float(t), mach, alt, 1.0) for t in range(n)],
                           lambda t: {key: amount if t >= 10 else 0.0}, seed=seed)


@pytest.mark.parametrize("key,mach", [("comp_eff", 2.0), ("comp_flow", 2.0), ("turb_eff", 2.0),
                                      ("inlet_recovery", 3.0), ("ram_eff", 3.0)])
def test_twin_finds_the_injected_fault(engine, a, key, mach):
    est = HealthEstimator(engine)
    final = est.run(_stream(engine, a, key, -0.03, mach))[-1]["estimate"]
    assert final[key] == pytest.approx(-0.03, abs=0.004)
    for other in ESTIMATED:
        if other != key:
            assert abs(final[other]) < 0.006, other


def test_twin_stays_quiet_on_a_healthy_engine(engine, a):
    est = HealthEstimator(engine)
    final = est.run(_stream(engine, a, "comp_eff", 0.0, 2.0))[-1]["estimate"]
    assert all(abs(v) < 0.004 for v in final.values())


def test_least_squares_agrees_with_filter(engine, a):
    recs = list(_stream(engine, a, "turb_eff", -0.02, 2.0))[20:]
    snap = least_squares_snapshot(engine, recs)
    assert snap["turb_eff"] == pytest.approx(-0.02, abs=0.004)


def test_recorded_data_can_replace_synthetic_data(engine, a, tmp_path):
    records = list(_stream(engine, a, "comp_eff", -0.03, 2.0))
    path = tmp_path / "stream.csv"
    write_csv(path, records)
    replay = list(CsvSource(path))
    assert len(replay) == len(records)
    assert set(replay[0].values) == {s.key for s in SENSORS}
    live = HealthEstimator(engine).run(records)[-1]["estimate"]
    recorded = HealthEstimator(engine).run(replay)[-1]["estimate"]
    assert recorded["comp_eff"] == pytest.approx(live["comp_eff"], abs=2e-4)


def test_twin_state_tracks_usage(engine, a):
    twin = DigitalTwin(engine)
    twin.follow(_stream(engine, a, "comp_eff", -0.03, 2.0))
    s = twin.state
    assert s.hours == pytest.approx(69 / 3600)
    assert s.mode == "afterburning turbojet" and s.fuel_burned > 0
    assert s.worn_components()[0][0] == "Compressor efficiency"
    assert twin.predict(2.0, climb_altitude(a, 2.0), 1.0)["thrust"] < engine.run(2.0, climb_altitude(a, 2.0), 1.0)["thrust"]
    assert set(healthy()) == set(s.health)


def test_walkthrough_checks_pass():
    from pathlib import Path

    from m4.pagedata import snippets
    from walkthrough.build import HERE, check_explanations, check_terms
    assert check_terms((HERE / "template.html").read_text()) == []
    assert check_explanations((HERE / "app.js").read_text(), snippets()) == []
    data = Path(HERE.parent / "outputs" / "data" / "walkthrough_data.json")
    if data.exists():
        d = json.loads(data.read_text())
        assert len(d["sweep"]["mach"]) == 61 and len(d["twin"]["scenarios"]) == 25
        assert len(d["program"]["glance"]) == 6 and d["program"]["growth"][0]["seats"] == 30
