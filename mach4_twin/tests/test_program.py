"""Aircraft-level studies: body, boom, noise, cost, plan and the published figures behind them."""
import pytest

from m4 import plan as plan_mod
from m4 import program as P
from m4.cost import cost_study, program_cost
from m4.gas import G0


def test_published_figures_carry_a_source():
    for key, item in P.curated().items():
        assumed = "assumed" in (item.get("text") or "").lower()
        assert item.get("url") or assumed, f"{key} has no source link"
        assert item.get("date") or assumed, f"{key} has no source date"
    assert P.src("no_such_figure") is None


def test_boom_model_is_anchored_and_checked():
    cal = P.boom_calibration()
    assert cal["ok"]
    concorde = P.boom(P.src("concorde_boom_mach"), P.src("concorde_boom_alt_m"), P.src("concorde_cruise_mass_kg"),
                      P.src("concorde_length_m"), cal)
    assert concorde["overpressure"] == pytest.approx(P.src("concorde_boom_pa"), rel=1e-9)   # fitted point
    assert concorde["pldb"] == pytest.approx(P.src("concorde_boom_pldb"))
    assert abs(cal["check"]["error_pct"]) < 30                                              # independent point


def test_boom_trends_and_cutoff():
    cal = P.boom_calibration()
    assert 1.10 < P.cutoff_mach(12000.0) < 1.20
    assert P.boom(1.1, 12000.0, 55e3, 38.0, cal)["reaches_ground"] is False
    low = P.boom(3.0, 18000.0, 55e3, 38.0, cal)["overpressure"]
    high = P.boom(3.0, 24000.0, 55e3, 38.0, cal)["overpressure"]
    heavy = P.boom(3.0, 24000.0, 110e3, 38.0, cal)["overpressure"]
    assert low > high and heavy > high
    assert high > P.src("faa_boom_limit_pa")            # a Mach 3 boom is over the proposed limit


def test_stage3_limit_formula():
    assert P.stage3_lateral_limit(20e3) == 94.0
    assert P.stage3_lateral_limit(400e3) == pytest.approx(103.0)
    assert P.stage3_lateral_limit(882000 * 0.45359237 / 2) == pytest.approx(103.0 - 2.56, abs=0.02)   # one halving


def test_noise_and_route_findings(design, a):
    nz = P.noise_study(a, design)
    assert nz["ok"] and nz["level_with_afterburner"] > nz["level"] > nz["stage3_lateral"] > nz["stage5_guide"]
    assert nz["jet_speed_needed"] < nz["jet_speed"]
    rt = P.route_study(a, design)
    fast, quiet = rt["cases"]["fast everywhere"], rt["cases"]["quiet over land"]
    assert fast["time"] < quiet["time"] < rt["airliner_time"]
    assert quiet["fuel"] > fast["fuel"]


def test_body_grows_sensibly(a):
    small = P.geometry(a, 30, 63e3, 1.3, 2)
    large = P.geometry(a, 120, 180e3, 3.6, 2)
    assert (small["abreast"], large["abreast"]) == (2, 4)
    assert large["length"] > small["length"] and large["span"] > small["span"]
    assert small["rows"] * small["abreast"] >= 30 and small["fineness"] > 12


def test_bigger_aircraft_is_cheaper_per_seat(design, a):
    d80, g80 = P.design_for(a, 80, design)
    assert d80.closed and d80.mtow > design.mtow
    assert d80.mtow / 80 < design.mtow / 30
    assert g80["fuel_volume_available"] > g80["fuel_volume_needed"]


def test_cost_model_orderings(design, a):
    c = cost_study(a, design, 30)
    tickets = [r["likely"]["flight"]["ticket"] for r in c["by_quantity"]]
    assert tickets == sorted(tickets, reverse=True)                      # more aircraft built, cheaper tickets
    for r in c["by_quantity"]:
        assert r["low"]["price"] < r["likely"]["price"] < r["high"]["price"]
        f = r["likely"]["flight"]
        assert f["total"] == pytest.approx(f["fuel"] + f["maintenance"] + f["crew"] + f["aircraft"] + f["other"])
    assert program_cost(28e3, 885.0, 3.0, 120e3, 1700.0, 2, 30, 200)["likely"]["development"] > 5e9


def test_plan_is_ordered_and_labelled():
    p = plan_mod.plan()
    months = [g["month"] for g in p["gates"]]
    assert months == sorted(months) and 6 in months and 12 in months
    assert {g["status"] for g in p["gates"]} <= {"proven", "plausible", "needs a breakthrough"}
    assert all(g["kill"] and g["evidence"] != "not found" for g in p["gates"])
    assert set(p["still_applies"]) == set(p["causes"])
    assert len(p["programs"]) >= 8 and all(pr["causes"] for pr in p["programs"])
