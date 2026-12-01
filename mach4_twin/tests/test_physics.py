"""Building blocks: gas properties, atmosphere, shocks and each component on its own."""
import math

import pytest

from m4.atmosphere import altitude_from_pressure, isa
from m4.burner import fuel_to_reach, temperature_after_fuel
from m4.compressor import Compressor
from m4.gas import Gas
from m4.inlet import Inlet, mil_e_5008b, normal_shock_pt, oblique_shock
from m4.nozzle import Nozzle
from m4.turbine import Turbine
from m4.util import solve_bracketed


def test_root_finder():
    assert solve_bracketed(lambda x: x ** 3 - 2.0, 0.0, 3.0, tol=1e-10) == pytest.approx(2 ** (1 / 3), abs=1e-7)


@pytest.mark.parametrize("alt,p_ref,T_ref", [(0, 101325, 288.15), (11000, 22699.9, 216.77),
                                               (20000, 5529.3, 216.65), (25000, 2549.2, 221.55)])
def test_standard_atmosphere(alt, p_ref, T_ref):
    T, p, rho, a = isa(alt)
    assert p == pytest.approx(p_ref, rel=2e-4)
    assert T == pytest.approx(T_ref, abs=0.05)
    assert altitude_from_pressure(p) == pytest.approx(alt, abs=1.0)


def test_gas_properties_match_tables():
    g = Gas()
    assert g.cp(300) == pytest.approx(1005, rel=3e-3)
    assert g.cp(1000) == pytest.approx(1141, rel=3e-3)
    assert g.gamma(300) == pytest.approx(1.400, abs=0.003)
    assert g.cp(1500, 0.03) > g.cp(1500)             # combustion products hold more heat than air


def test_gas_inversions_round_trip():
    g = Gas()
    for T, f in ((250.0, 0.0), (900.0, 0.0), (1650.0, 0.025), (2100.0, 0.04)):
        assert g.T_from_h(g.h(T, f), f) == pytest.approx(T, abs=1e-3)
        T2 = g.T_isentropic(T, 5.0, f)
        assert g.T_isentropic(T2, 1 / 5.0, f) == pytest.approx(T, abs=1e-3)
        assert g.pressure_ratio(T, T2, f) == pytest.approx(5.0, rel=1e-6)


def test_stagnation_round_trip_and_ideal_limit():
    g, ideal = Gas(), Gas(ideal=True)
    T, P = 216.65, 5529.0
    V = 4.0 * math.sqrt(1.4 * 287.05 * T)
    Tt, Pt = ideal.stagnation(T, P, V)
    assert Tt == pytest.approx(T * 4.2, rel=1e-9)             # textbook: 1 + 0.2 M^2
    assert Pt == pytest.approx(P * 4.2 ** 3.5, rel=1e-9)
    Tt, Pt = g.stagnation(T, P, V)
    assert 880 < Tt < 910                                      # real air is cooler than the ideal 910 K
    Ts, Ps, Vs = g.static_at_mach(Tt, Pt, V / math.sqrt(g.gamma(T) * 287.05 * T))
    assert Ts == pytest.approx(T, abs=0.05) and Ps == pytest.approx(P, rel=1e-3)


def test_shock_relations():
    assert normal_shock_pt(1.0) == 1.0
    assert normal_shock_pt(2.0) == pytest.approx(0.7209, abs=2e-4)
    theta, m2 = oblique_shock(2.0, math.radians(39.31))        # NACA 1135: 10 degree wedge at Mach 2
    assert math.degrees(theta) == pytest.approx(10.0, abs=0.05)
    assert m2 == pytest.approx(1.641, abs=0.005)


def test_inlet_recovery_is_sane(a):
    inlet = Inlet(a)
    last = 1.0
    for M in (0.5, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
        r = inlet.recovery(M)
        assert r <= last + 1e-9                               # never improves with speed
        last = r
        if M >= 2.0:
            assert r == pytest.approx(mil_e_5008b(M), rel=0.05)
    s = inlet.shocks(4.0)
    assert s["n_oblique"] == 4 and s["m_terminal"] == pytest.approx(a["inlet_m_terminal"], abs=1e-6)
    assert inlet.unstart_margin(1.2) is None and inlet.unstart_margin(3.0) > 0


def test_compressor_and_turbine_are_mirror_images(a):
    g, comp, turb = Gas(), Compressor(a), Turbine(a)
    T3, w = comp.compress(g, 288.15, 8.0, 1.0)
    T_back, w_back = turb.expand(g, T3, 0.0, 8.0, 1.0)
    assert T_back == pytest.approx(288.15, abs=0.01) and w_back == pytest.approx(w, rel=1e-6)
    assert comp.compress(g, 288.15, 8.0, 0.85)[1] == pytest.approx(w / 0.85)
    assert comp.backbone(1.0) == pytest.approx((1.0, a["comp_pr"]))
    assert comp.surge_margin(1.0, a["comp_pr"]) > 15.0
    assert comp.surge_margin(*comp.backbone(0.65)) < comp.surge_margin(1.0, a["comp_pr"])   # margin shrinks at low speed


def test_burner_energy_balance_round_trip(a):
    g = Gas()
    f = fuel_to_reach(g, 600.0, 1650.0, 0.0, a["fuel_lhv"], 0.995)
    assert 0.02 < f < 0.035
    assert temperature_after_fuel(g, 600.0, 0.0, f, a["fuel_lhv"], 0.995) == pytest.approx(1650.0, abs=0.01)
    more = fuel_to_reach(g, 1400.0, 2100.0, f, a["fuel_lhv"], 0.93)
    assert temperature_after_fuel(g, 1400.0, f, more, a["fuel_lhv"], 0.93) == pytest.approx(2100.0, abs=0.01)


def test_nozzle_best_at_full_expansion(a):
    g, noz = Gas(), Nozzle(a)
    args = (g, 80.0, 2000.0, 300e3, 0.04, 3000.0)
    full = noz.run(*args, a9_max=1e9)
    assert full["expansion"] == "full" and full["P9"] == pytest.approx(3000.0)
    for ar in (0.5, 0.8, 1.3, 2.0):
        off = noz.run(*args, a9_max=1e9, area_ratio=ar * full["a9"] / full["a8"])
        assert off["fg"] < full["fg"]
    capped = noz.run(*args, a9_max=0.5 * full["a9"])
    assert capped["expansion"] == "under-expanded" and capped["P9"] > 3000.0
    assert noz.run(g, 80.0, 900.0, 110e3, 0.0, 101325.0, a9_max=1e9)["choked"] is False
