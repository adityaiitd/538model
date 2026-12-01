"""The assembled engine: design point, off-design behaviour, modes, limits and health effects."""
import pytest

from m4.atmosphere import isa
from m4.engine import HEALTH_KEYS
from m4.mission import climb_altitude


def point(engine, a, mach, throttle=1.0, health=None):
    return engine.run(mach, climb_altitude(a, mach), throttle, health)


def test_design_point(engine, a):
    o = engine.run(0.0, 0.0, 0.5)
    assert o["mode"] == "turbojet"
    assert o["pr_comp"] == pytest.approx(a["comp_pr"], rel=1e-3)
    assert o["Tt4"] == pytest.approx(a["t4_design"], abs=1.0)
    assert o["n"] == pytest.approx(1.0)
    assert o["m_core"] == pytest.approx(engine.size.core_flow * a["inlet_pi_diffuser"], rel=1e-3)
    assert 0.9 < o["tsfc"] * 3600 * 9.80665 < 1.3            # dry fuel consumption, per hour


def test_mass_and_energy_bookkeeping(engine, a, engine4, a4):
    for eng, aa, mach in [(engine, a, m) for m in (0.0, 0.9, 2.0, 3.0)] + [(engine4, a4, m) for m in (2.8, 3.2, 4.0)]:
        o = point(eng, aa, mach)
        a = aa
        assert o["m_air"] == pytest.approx(o["m_core"] + o["m_bypass"])
        assert o["m_exit"] == pytest.approx(o["m_air"] + o["fuel_flow"])
        assert o["fuel_flow"] == pytest.approx(o["fuel_core"] + o["fuel_ram"])
        if mach >= 1.0:
            assert o["m_supply"] == pytest.approx(o["m_core"] + o["m_bypass"] + o["m_dump"])
        assert o["thrust"] == pytest.approx(o["gross_thrust"] - o["ram_drag"] - o["d_spill"] - o["d_dump"] - o["d_bleed"])
        assert o["phi"] <= a["phi_max"] + 1e-9
        assert o["Tt7"] <= a["t7_max"] + 0.5


def test_mach3_engine_never_becomes_a_ramjet(engine, a):
    for mach in (0.0, 1.0, 2.0, 3.0):
        o = point(engine, a, mach)
        assert o["core_on"] and o["m_bypass"] == 0.0 and o["mode"] in ("turbojet", "afterburning turbojet")
    assert point(engine, a, 3.0)["margin_cit"] > 0          # compressor inlet still inside its limit at cruise


def test_modes_follow_flight_speed(engine4, a4):
    engine, a = engine4, a4
    assert point(engine, a, 0.5, 0.5)["mode"] == "turbojet"
    assert point(engine, a, 2.0)["mode"] == "afterburning turbojet"
    assert point(engine, a, 3.0)["mode"] == "transition"
    ram = point(engine, a, 4.0)
    assert ram["mode"] == "ramjet" and ram["m_core"] == 0.0 and ram["Tt4"] is None
    assert ram["door_core"] == 0.0 and ram["door_bypass"] == 1.0
    assert 1400 < ram["isp"] < 2000                            # kerosene ramjet at Mach 4


def test_core_pressure_boost_falls_with_speed(engine4, a4):
    engine, a = engine4, a4
    boosts = [point(engine, a, m)["epr"] for m in (1.2, 2.0, 2.6, 3.0)]
    assert boosts == sorted(boosts, reverse=True)
    assert boosts[-1] < a["epr_door_open"]


def test_limits_are_respected_everywhere(engine, a):
    for i in range(0, 61, 2):
        o = point(engine, a, i * 0.05)
        if o["core_on"]:
            assert o["Tt4"] <= a["t4_max"] + 1.0
            assert o["Tt3"] <= a["t3_max"] + 1.0
            assert o["Tt2"] <= a["cit_max"]
            assert o["margin_surge"] > 0
        assert o["thrust"] > 0


def test_thrust_is_continuous_through_the_handover(engine4, a4):
    engine, a = engine4, a4
    prev = point(engine, a, 2.3)["thrust"]
    for i in range(1, 60):
        t = point(engine, a, 2.3 + i * 0.02)["thrust"]
        assert abs(t / prev - 1.0) < 0.06, f"jump at Mach {2.3 + i * 0.02:.2f}"
        prev = t


def test_throttle_is_monotonic(engine, a):
    for mach, alt in ((0.0, 0.0), (2.0, 15000.0), (3.0, 21500.0)):
        thrusts = [engine.run(mach, alt, th / 10)["thrust"] for th in range(11)]
        assert all(b > a_ for a_, b in zip(thrusts, thrusts[1:]))


def test_wear_costs_performance(engine, a):
    base = point(engine, a, 2.0)
    for key in ("comp_eff", "turb_eff", "inlet_recovery", "comp_flow", "turb_flow", "nozzle_cv"):
        assert point(engine, a, 2.0, health={key: -0.03})["thrust"] < base["thrust"], key
    worn = point(engine, a, 2.0, health={"comp_eff": -0.03})
    assert worn["Tt5"] > base["Tt5"]                           # the classic sign: hotter exhaust
    base3 = point(engine, a, 3.0)
    assert point(engine, a, 3.0, health={"ram_eff": -0.03})["isp"] < base3["isp"]
    assert set(HEALTH_KEYS) >= {"comp_eff", "ram_eff"}


def test_thermal_model(engine, a):
    cruise = engine.run(3.0, 21500.0, 0.9)
    assert 500 < cruise["th_T_skin"] < 650
    assert cruise["margin_fuel"] > 0 and cruise["margin_liner"] > 0 and cruise["margin_duct"] > 0
    idle = engine.run(3.0, 21500.0, 0.0)
    assert idle["margin_fuel"] < 0                             # too little fuel flow to carry the heat away
    assert engine.thermal.heat_sink_available(2.0) == pytest.approx(2.0 * a["fuel_cp"] * (a["fuel_t_max"] - a["fuel_t_tank"]))


def test_engine_scales_with_size(engine, a):
    from m4.engine import Engine, EngineSize
    s = engine.size
    big = Engine(a, EngineSize(2 * s.capture_area, 2 * s.core_flow, 2 * s.duct_area))
    for mach in (0.0, 2.0, 3.0):
        assert point(big, a, mach)["thrust"] == pytest.approx(2 * point(engine, a, mach)["thrust"], rel=1e-6)
