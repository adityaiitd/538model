"""Validation: check the code against textbook results and published engine data.

Three kinds of check, each reported with its error:
  1. Building blocks against reference tables (atmosphere, shocks, gas properties).
  2. The cycle code, run with an ideal gas and loss-free components, against the
     closed-form "ideal ramjet" and "ideal turbojet" formulas found in any
     propulsion textbook (e.g. Mattingly, "Elements of Propulsion", ch. 5).
     These should agree almost exactly; a difference means a coding error.
  3. The cycle code with real gas properties and this project's component
     efficiencies against published figures for the Pratt & Whitney J58.
     Agreement within about 10 % is what a first-pass model can claim.
"""
from __future__ import annotations

import math

from .atmosphere import P_SL, T_SL, isa
from .burner import fuel_to_reach, temperature_after_fuel
from .compressor import Compressor
from .gas import G0, R_AIR, Gas
from .inlet import Inlet, mil_e_5008b, normal_shock_pt
from .nozzle import Nozzle
from .turbine import Turbine

LBF = 4.4482216
LB = 0.45359237


def simple_cycle(gas, a, mach, T0, P0, pr_c, T4, *, eta_c=1.0, eta_t=1.0, pi_d=1.0, pi_b=1.0, eta_b=1.0,
                 T7=None, f_total=None, eta_ab=1.0, pi_ab=1.0, cv=1.0, count_fuel_mass=True):
    """One pass through inlet, compressor, burner, turbine, (afterburner), nozzle.

    Built from the same component methods as the full engine. pr_c = 1 gives a ramjet.
    Returns specific thrust [N per kg/s of air] and fuel/air ratio.
    """
    comp, turb, noz = Compressor(a), Turbine(a), Nozzle(a)
    lhv = a["fuel_lhv"]
    V0 = mach * math.sqrt(gas.gamma(T0) * gas.R * T0)
    Tt2, Pt0 = gas.stagnation(T0, P0, V0)
    Pt2 = Pt0 * pi_d
    T3, w_c = comp.compress(gas, Tt2, pr_c, eta_c) if pr_c > 1.0 else (Tt2, 0.0)
    f = fuel_to_reach(gas, T3, T4, 0.0, lhv, eta_b)
    f_gas = f if count_fuel_mass else 0.0
    Pt4 = Pt2 * pr_c * pi_b
    if w_c > 0.0:
        turb.eta = eta_t
        er = turb.expansion_ratio_for_work(gas, T4, f_gas, w_c / (1.0 + f_gas))
        T5, _ = turb.expand(gas, T4, f_gas, er, eta_t)
        Pt5 = Pt4 / er
    else:
        T5, Pt5 = T4, Pt4
    Tt7, Pt7, f_end = T5, Pt5, f
    if f_total is not None:
        Tt7 = temperature_after_fuel(gas, T5, f, f_total - f, lhv, eta_ab)
        Pt7, f_end = Pt5 * pi_ab, f_total
    elif T7 is not None:
        f_end = f + fuel_to_reach(gas, T5, T7, f, lhv, eta_ab)
        Tt7, Pt7 = T7, Pt5 * pi_ab
    f_gas = f_end if count_fuel_mass else 0.0
    _, V9 = noz.ideal_exit(gas, Tt7, Pt7, f_gas, P0)
    return {"specific_thrust": (1.0 + f_gas) * cv * V9 - V0, "f": f_end, "Tt2": Tt2, "T3": T3, "T5": T5,
            "Tt7": Tt7, "V9": V9, "V0": V0}


def ideal_ramjet(mach, T0, T4, g=1.4):
    """Textbook ideal ramjet specific thrust."""
    a0 = math.sqrt(g * R_AIR * T0)
    tau_r = 1.0 + 0.5 * (g - 1.0) * mach * mach
    return a0 * mach * (math.sqrt(T4 / (T0 * tau_r)) - 1.0)


def ideal_turbojet(mach, T0, T4, pr_c, g=1.4):
    """Textbook ideal turbojet specific thrust."""
    a0 = math.sqrt(g * R_AIR * T0)
    tau_r = 1.0 + 0.5 * (g - 1.0) * mach * mach
    tau_c = pr_c ** ((g - 1.0) / g)
    tau_l = T4 / T0
    tau_t = 1.0 - tau_r / tau_l * (tau_c - 1.0)
    v9_a0 = math.sqrt(2.0 / (g - 1.0) * tau_l / (tau_r * tau_c) * (tau_r * tau_c * tau_t - 1.0))
    return a0 * (v9_a0 - mach)


def _row(group, name, model, reference, unit, source, note=""):
    return {"group": group, "check": name, "model": model, "reference": reference, "unit": unit,
            "error_pct": 100.0 * (model / reference - 1.0), "source": source, "note": note}


def run_all(a) -> list:
    rows = []
    gas, ideal = Gas(), Gas(ideal=True)

    # ---- 1. building blocks --------------------------------------------------------
    for alt, p_ref in ((11000.0, 22699.9), (20000.0, 5529.3), (25000.0, 2549.2), (30000.0, 1197.0)):
        rows.append(_row("Building blocks", f"Air pressure at {alt / 1000:.0f} km", isa(alt)[1], p_ref, "Pa",
                         "ISA 1976 tables"))
    for T, cp_ref in ((300.0, 1005.0), (1000.0, 1141.0), (2000.0, 1249.0)):
        rows.append(_row("Building blocks", f"Specific heat of air at {T:.0f} K", gas.cp(T), cp_ref, "J/kg/K",
                         "Standard air tables"))
    for M, ref in ((2.0, 0.7209), (3.0, 0.3283)):
        rows.append(_row("Building blocks", f"Normal-shock pressure ratio at Mach {M:.0f}", normal_shock_pt(M),
                         ref, "-", "NACA 1135 shock tables"))
    inlet = Inlet(a)
    for M in (2.0, 3.0, 4.0):
        rows.append(_row("Building blocks", f"Inlet pressure recovery at Mach {M:.0f}", inlet.recovery(M),
                         mil_e_5008b(M), "-", "MIL-E-5008B standard recovery",
                         "The standard is a typical value, not a truth; agreement within 5 % is the aim."))

    # ---- 2. ideal cycles -------------------------------------------------------------
    T0, P0 = 216.65, 5529.3
    for M in (2.0, 3.0, 4.0):
        m = simple_cycle(ideal, a, M, T0, P0, 1.0, 2000.0, count_fuel_mass=False)["specific_thrust"]
        rows.append(_row("Ideal cycles", f"Ideal ramjet specific thrust, Mach {M:.0f}", m,
                         ideal_ramjet(M, T0, 2000.0), "N s/kg", "Closed-form ideal-cycle formula"))
    for M, T, P in ((0.0, T_SL, P_SL), (2.0, T0, P0)):
        m = simple_cycle(ideal, a, M, T, P, 8.0, 1650.0, count_fuel_mass=False)["specific_thrust"]
        rows.append(_row("Ideal cycles", f"Ideal turbojet specific thrust, Mach {M:.0f}", m,
                         ideal_turbojet(M, T, 1650.0, 8.0), "N s/kg", "Closed-form ideal-cycle formula"))

    # ---- 3. J58 (published figures, sea-level static unless stated) -----------------------
    src = "Public J58 listings (Wikipedia; Smithsonian NASM; enginehistory.org)"
    airflow = 326.0 * LB                       # kg/s. Listings give 326 and 450 lb/s; see note
    T4 = (2000.0 - 32.0) / 1.8 + 273.15        # 2000 F continuous combustor exit
    eff = dict(eta_c=a["comp_eta"], eta_t=a["turb_eta"], pi_d=a["inlet_pi_diffuser"], pi_b=a["burner_pi"],
               eta_b=a["burner_eta"], cv=a["nozzle_cv"])
    dry = simple_cycle(gas, a, 0.0, T_SL, P_SL, 8.8, T4, **eff)
    thrust_dry = dry["specific_thrust"] * airflow
    sfc_dry = dry["f"] * airflow / thrust_dry * 3600.0 * G0      # lb/(lbf h) is numerically kg/(kgf h)
    flow_note = ("Listings disagree on airflow (326 and 450 lb/s). 326 lb/s is the one consistent "
                 "with the published thrust and fuel consumption, and is used here.")
    rows.append(_row("J58 engine", "Dry thrust, sea level", thrust_dry / 1e3, 25000.0 * LBF / 1e3, "kN", src, flow_note))
    rows.append(_row("J58 engine", "Dry fuel consumption, sea level", sfc_dry, 0.9, "lb/(lbf h)", src))
    fuel_wet = 1.9 * 34000.0 * LB / 3600.0     # kg/s, from published wet SFC and thrust
    wet = simple_cycle(gas, a, 0.0, T_SL, P_SL, 8.8, T4, f_total=fuel_wet / airflow, eta_ab=a["ram_eta"],
                       pi_ab=a["ram_pi_cold"] * 0.97, **eff)
    rows.append(_row("J58 engine", "Afterburning thrust, sea level, at the published fuel flow",
                     wet["specific_thrust"] * airflow / 1e3, 34000.0 * LBF / 1e3, "kN", src,
                     "Fuel flow set to published wet consumption (1.9 lb/lbf/h) times published thrust."))
    Tt32 = gas.stagnation(*isa(24000.0)[:2], 3.2 * isa(24000.0)[3])[0]
    rows.append(_row("J58 engine", "Compressor inlet temperature at Mach 3.2", Tt32, 700.15, "K", src,
                     "Published figure is the engine's 427 C limit, not a standard-day reading, so the "
                     "model should sit a little below it."))
    return rows
