"""The whole engine: a turbojet wrapped in a ram duct, sharing one inlet and one nozzle.

Station numbers used throughout:
    0  free stream            4  burner exit / turbine inlet
    2  engine face            5  turbine exit
    3  compressor exit        6  ram-burner entry (core and bypass streams mixed)
                              7  ram-burner exit      8  nozzle throat      9  nozzle exit

How the modes come out of the physics rather than a switch:
  * The core's pressure boost (EPR = P5/P2) falls as the incoming air gets hotter.
    When it is low enough for the two streams to mix, the bypass doors open and
    the surplus inlet air goes down the ram duct instead of overboard.
  * When the air entering the compressor approaches its temperature limit, the
    core doors close and all the air goes down the ram duct.

Simplifications (first pass): steady state only; analytic compressor map;
turbine expansion ratio held at design by the variable nozzle; mixing by
mass-weighted total pressure; door schedules are simple ramps.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .atmosphere import P_SL, T_SL, isa
from .burner import Burner, enthalpy_per_kg_air, fuel_to_reach, temperature_from_enthalpy
from .compressor import Compressor
from .gas import G0, Gas
from .inlet import Inlet
from .nozzle import Nozzle
from .ramburner import RamBurner
from .thermal import ThermalManagement
from .turbine import Turbine
from .util import clip, solve_bracketed

HEALTH_KEYS = ("inlet_recovery", "comp_eff", "comp_flow", "turb_eff", "turb_flow",
               "burner_eff", "ram_eff", "nozzle_cv")
HEALTH_LABELS = {
    "inlet_recovery": "Inlet pressure recovery", "comp_eff": "Compressor efficiency",
    "comp_flow": "Compressor flow capacity", "turb_eff": "Turbine efficiency",
    "turb_flow": "Turbine flow capacity", "burner_eff": "Main-burner efficiency",
    "ram_eff": "Afterburner efficiency", "nozzle_cv": "Nozzle velocity coefficient",
}


def healthy() -> dict:
    """Health deltas of a new engine: every component at 0 % change."""
    return dict.fromkeys(HEALTH_KEYS, 0.0)


@dataclass
class EngineSize:
    capture_area: float   # inlet capture area per engine [m2]
    core_flow: float      # turbojet design corrected airflow per engine [kg/s]
    duct_area: float      # ram-burner cross-section per engine [m2]


class Engine:
    def __init__(self, a, size: EngineSize, gas: Gas | None = None):
        self.a = a
        self.size = size
        self.gas = gas or Gas()
        self.inlet = Inlet(a)
        self.comp = Compressor(a)
        self.burner = Burner(a)
        self.turb = Turbine(a)
        self.ram = RamBurner(a)
        self.nozzle = Nozzle(a)
        self.thermal = ThermalManagement(a)
        self._design_core()

    # ------------------------------------------------------------------ core design point
    def _design_core(self):
        """Sea-level static design point: fixes the turbine's size and expansion ratio."""
        a, gas = self.a, self.gas
        T3, w_c = self.comp.compress(gas, T_SL, self.comp.pr_d, self.comp.eta_d)
        f_b, _ = self.burner.run(gas, T3, 1.0, a["t4_design"])
        gas_per_air = (1.0 - a["cooling_bleed"]) * (1.0 + f_b)
        work_t = w_c / (gas_per_air * a["mech_eta"])
        self.turb.expansion_ratio = self.turb.expansion_ratio_for_work(gas, a["t4_design"], f_b, work_t)
        P4 = P_SL * self.comp.pr_d * self.burner.pi
        self.turb.area_per_flow = gas_per_air / gas.throat(a["t4_design"], P4, f_b)[3]

    # ------------------------------------------------------------------ core off-design
    def _core_point(self, T2: float, n: float, hl: dict) -> dict:
        """Match compressor and turbine at shaft speed n (fraction of maximum).

        Unknown: turbine inlet temperature T4. It is found so that the turbine
        delivers exactly the work the compressor absorbs, while the choked
        turbine passes exactly the flow the compressor delivers.
        """
        a, gas, comp, turb = self.a, self.gas, self.comp, self.turb
        nc = n * math.sqrt(T_SL / T2)
        theta_rt = math.sqrt(T2 / T_SL)
        w_bb, pr_bb = comp.backbone(nc)
        w_bb *= 1.0 + hl["comp_flow"]
        b, m = a["cooling_bleed"], comp.m
        eta_b = self.burner.eta * (1.0 + hl["burner_eff"])
        eta_t = turb.eta * (1.0 + hl["turb_eff"])
        s = {"f": 0.025}

        def balance(T4):
            f = s["f"]
            for _ in range(2):
                gas_per_air = (1.0 - b) * (1.0 + f)
                c = gas_per_air / (P_SL * theta_rt * self.burner.pi
                                   * turb.flow_per_pressure(gas, T4, f, hl["turb_flow"]))
                w = pr_bb * (1.0 + m) / (c + pr_bb * m / w_bb)       # speed line meets turbine flow line
                w_used = clip(w, w_bb * (1.0 - 2.5 * comp.dw), w_bb * 1.04)
                pr = max(c * w_used, 1.02)
                eta_c = comp.efficiency(nc, w_used, hl["comp_flow"], hl["comp_eff"])
                T3, w_c = comp.compress(gas, T2, pr, eta_c)
                f = fuel_to_reach(gas, T3, T4, 0.0, self.burner.lhv, eta_b)
            T5, w_t = turb.expand(gas, T4, f, turb.expansion_ratio, eta_t)
            s.update(f=f, w=w_used, pr=pr, eta_c=eta_c, T3=T3, w_c=w_c, T5=T5, T4=T4,
                     off_map=(w_used != w))
            return (1.0 - b) * (1.0 + f) * w_t * a["mech_eta"] - w_c

        lo, hi = T2 + 120.0, 2400.0
        f_lo, f_hi = balance(lo), balance(hi)
        if f_lo * f_hi > 0.0:
            balance(lo if abs(f_lo) < abs(f_hi) else hi)
            s["off_map"] = True
        else:
            T4 = solve_bracketed(balance, lo, hi, tol=0.02, fa=f_lo, fb=f_hi)
            balance(T4)
        s.update(n=n, nc=nc,
                 epr=s["pr"] * self.burner.pi / turb.expansion_ratio,
                 surge_margin=comp.surge_margin(s["w"], s["pr"], hl["comp_flow"]))
        return s

    def _core(self, T2: float, n_cmd: float, hl: dict):
        """Core at the commanded speed, backed off if a temperature limit would be exceeded."""
        a = self.a
        n = min(n_cmd, a["nc_max"] * math.sqrt(T2 / T_SL))
        limiter = "corrected speed" if n < n_cmd else None
        c = self._core_point(T2, n, hl)

        def over(cc):
            return max(cc["T4"] - a["t4_max"], cc["T3"] - a["t3_max"])

        if over(c) <= 0.0:
            return c, limiter
        n_lo = 0.6
        c_lo = self._core_point(T2, n_lo, hl)
        if over(c_lo) > 0.0:
            return c_lo, "temperature limit exceeded even at minimum speed"
        n_ok = solve_bracketed(lambda x: over(self._core_point(T2, x, hl)), n_lo, n,
                               tol=2e-4, fa=over(c_lo), fb=over(c))
        c = self._core_point(T2, n_ok, hl)
        return c, ("T4 limit" if c["T4"] - a["t4_max"] > c["T3"] - a["t3_max"] else "T3 limit")

    # ------------------------------------------------------------------ full engine
    def run(self, mach: float, alt: float, throttle: float = 1.0, health: dict | None = None,
            dT: float = 0.0, area_ratio: float | None = None) -> dict:
        """Steady-state operating point of one engine. Returns a flat dict of results."""
        a, gas, sz = self.a, self.gas, self.size
        hl = healthy()
        if health:
            hl.update(health)
        throttle = clip(throttle, 0.0, 1.0)
        flags = []

        # --- 0: free stream --------------------------------------------------------
        T0, P0, rho0, a0 = isa(alt, dT)
        V0 = mach * a0
        Tt0, Pt0 = gas.stagnation(T0, P0, V0)
        q0 = 0.5 * rho0 * V0 * V0

        # --- 2: inlet ------------------------------------------------------------
        pi_d = self.inlet.recovery(mach, hl["inlet_recovery"])
        Tt2, Pt2 = Tt0, Pt0 * pi_d
        shocks = self.inlet.shocks(mach)
        if mach >= 1.0:
            mfr = self.inlet.capture_ratio(mach)
            m_captured = rho0 * V0 * sz.capture_area * mfr
            m_bleed = m_captured * self.inlet.bleed_fraction(mach)
            m_supply = m_captured - m_bleed
        else:
            mfr = None
            m_bleed = 0.0
            m_supply = 0.92 * gas.throat(Tt2, Pt2)[3] * (a["inlet_throat_frac"] + a["inlet_aux_frac"]) * sz.capture_area

        # --- core: compressor, burner, turbine ----------------------------------------
        door_core = clip((a["cit_max"] - Tt2) / (a["cit_max"] - a["cit_close_start"]), 0.0, 1.0)
        core_on = door_core > 0.0
        starved, limiter, c = 1.0, None, None
        m_core = fuel_core = 0.0
        Tt3 = Pt3 = Tt4 = Pt4 = Tt5 = Pt5 = epr = None
        if core_on:
            n_cmd = a["n_idle"] + (1.0 - a["n_idle"]) * min(1.0, 2.0 * throttle)
            burn_frac = max(0.0, 2.0 * throttle - 1.0)
            c, limiter = self._core(Tt2, n_cmd, hl)
            m_core = door_core * Compressor.corrected_to_actual(c["w"] * sz.core_flow, Tt2, Pt2)
            if m_core > m_supply:                       # inlet cannot feed the core: pressure sags
                starved = m_supply / m_core
                Pt2 *= starved
                m_core = m_supply
                flags.append("inlet flow-limited")
            if c["off_map"]:
                flags.append("compressor map extrapolated")
            Tt3, Tt4 = c["T3"], c["T4"]
            Pt3 = Pt2 * c["pr"]
            Pt4 = Pt3 * self.burner.pi
            Pt5 = Pt4 / self.turb.expansion_ratio
            epr = Pt5 / Pt2
            b = a["cooling_bleed"]
            f_core = c["f"] * (1.0 - b)                 # fuel per kg of core air, after cooling air rejoins
            H5 = (1.0 - b) * enthalpy_per_kg_air(gas, c["T5"], c["f"]) + b * gas.h_air(Tt3)
            Tt5 = temperature_from_enthalpy(gas, H5, f_core, guess=c["T5"])
            fuel_core = m_core * f_core
        else:
            burn_frac = throttle

        # --- bypass (ram) duct --------------------------------------------------------
        if mach < 1.0:
            door_byp, excess = 0.0, 0.0
        else:
            excess = max(m_supply - m_core, 0.0)
            if not a["use_bypass"]:
                door_byp = 0.0 if core_on else 1.0
            elif not core_on:
                door_byp = 1.0
            else:
                door_byp = clip((a["epr_door_closed"] - epr) / (a["epr_door_closed"] - a["epr_door_open"]), 0.0, 1.0)
        m_byp = door_byp * excess
        m_dump = excess - m_byp
        m_air = m_core + m_byp

        # --- 6: mix the two streams ---------------------------------------------------
        Pt_byp = Pt2 * a["duct_pi"]
        if m_core > 0.0:
            f6 = fuel_core / m_air
            H6 = (m_core * enthalpy_per_kg_air(gas, Tt5, f_core) + m_byp * gas.h_air(Tt2)) / m_air
            Tt6 = temperature_from_enthalpy(gas, H6, f6, guess=Tt5)
            x = m_byp / (m_air + fuel_core)
            Pt6 = ((1.0 - x) * Pt5 + x * Pt_byp) * (1.0 - a["mixer_loss"] * 4.0 * x * (1.0 - x))
        else:
            f6, Tt6, Pt6 = 0.0, Tt2, Pt_byp

        # --- 7: ram burner / afterburner --------------------------------------------------
        m6 = m_air * (1.0 + f6)
        mach6 = gas.mach_from_flux(Tt6, Pt6, m6 / sz.duct_area, f6)
        if mach6 > a["ram_m6"] * 1.3:
            flags.append("ram-burner entry Mach high")
        T7_target = Tt6 + burn_frac * max(a["t7_max"] - Tt6, 0.0)
        Tt7, Pt7, f7 = self.ram.burn(gas, Tt6, Pt6, f6, T7_target, mach6, hl["ram_eff"])

        # --- 8, 9: nozzle ---------------------------------------------------------------
        m_exit = m_air * (1.0 + f7)
        nz = self.nozzle.run(gas, m_exit, Tt7, Pt7, f7, P0, a["a9_max_ratio"] * sz.capture_area,
                             hl["nozzle_cv"], area_ratio)

        # --- thrust bookkeeping ---------------------------------------------------------
        ram_drag = m_air * V0
        if mach >= 1.0:
            d_spill = a["k_spill"] * q0 * sz.capture_area * (1.0 - mfr)
        else:
            d_spill = (a["k_spill"] * q0 * sz.capture_area * (1.0 - a["inlet_mfr_m1"])
                       * clip((mach - 0.8) / 0.2, 0.0, 1.0))
        d_dump = a["k_dump"] * m_dump * V0
        d_bleed = a["k_bleed"] * m_bleed * V0
        thrust = nz["fg"] - ram_drag - d_spill - d_dump - d_bleed
        fuel_flow = m_air * f7
        isp = thrust / (G0 * fuel_flow) if fuel_flow > 1e-9 else 0.0

        if not core_on:
            mode = "ramjet"
        elif m_byp > 0.005 * m_air or door_core < 1.0:
            mode = "transition"
        elif burn_frac > 0.0:
            mode = "afterburning turbojet"
        else:
            mode = "turbojet"

        o = {
            "mach": mach, "alt": alt, "throttle": throttle, "mode": mode, "flags": flags,
            "T0": T0, "P0": P0, "V0": V0, "q0": q0,
            "Tt0": Tt0, "Pt0": Pt0, "Tt2": Tt2, "Pt2": Pt2, "pi_inlet": Pt2 / Pt0, "pi_inlet_nominal": pi_d,
            "Tt3": Tt3, "Pt3": Pt3, "Tt4": Tt4, "Pt4": Pt4, "Tt5": Tt5, "Pt5": Pt5,
            "Tt6": Tt6, "Pt6": Pt6, "Tt7": Tt7, "Pt7": Pt7, "T9": nz["T9"], "P9": nz["P9"], "V9": nz["V9"],
            "m_supply": m_supply, "m_core": m_core, "m_bypass": m_byp, "m_dump": m_dump, "m_bleed": m_bleed,
            "m_air": m_air, "m_exit": m_exit, "capture_ratio": mfr,
            "core_on": core_on, "door_core": door_core, "door_bypass": door_byp,
            "bypass_share": m_byp / m_air if m_air > 0 else 0.0,
            "n": c["n"] if c else 0.0, "nc": c["nc"] if c else 0.0, "pr_comp": c["pr"] if c else None,
            "eta_comp": c["eta_c"] if c else None, "w_corr": c["w"] if c else None, "epr": epr,
            "limiter": limiter, "f_core": fuel_core / m_core if m_core > 0 else 0.0, "f_total": f7,
            "phi": f7 / a["fuel_stoich"], "mach6": mach6,
            "fuel_flow": fuel_flow, "fuel_core": fuel_core, "fuel_ram": fuel_flow - fuel_core,
            "a8": nz["a8"], "a9": nz["a9"], "npr": nz["npr"], "expansion": nz["expansion"],
            "gross_thrust": nz["fg"], "ram_drag": ram_drag, "d_spill": d_spill, "d_dump": d_dump,
            "d_bleed": d_bleed, "thrust": thrust, "isp": isp,
            "tsfc": fuel_flow / thrust if thrust > 0 else float("inf"),
            "shock_betas": shocks["betas_deg"], "shock_machs": shocks["machs"],
            "m_terminal": shocks["m_terminal"],
        }

        # --- cooling and margins to limits ------------------------------------------------
        th = self.thermal.run(gas, o, liner_area=8.0 * sz.duct_area, duct_area=sz.duct_area)
        o.update({f"th_{k}": v for k, v in th.items()})
        o["margin_t4"] = a["t4_max"] - Tt4 if core_on else None
        o["margin_cit"] = a["cit_max"] - Tt2 if core_on else None
        o["margin_t3"] = a["t3_max"] - Tt3 if core_on else None
        o["margin_surge"] = c["surge_margin"] if core_on else None
        o["margin_unstart"] = self.inlet.unstart_margin(mach, starved)
        o["margin_liner"] = a["liner_t_max"] - th["T_liner_film"]
        o["margin_duct"] = a["duct_t_max"] - Tt2
        o["margin_blade"] = a["blade_t_max"] - th["T_blade"] if core_on else None
        o["margin_fuel"] = a["fuel_t_max"] - th["T_fuel"]
        material = [o["margin_liner"], o["margin_duct"]]
        if core_on:
            material += [o["margin_blade"], o["margin_t3"]]
        o["margin_material"] = min(material)
        return o
