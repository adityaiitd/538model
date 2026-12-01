"""Thermal management: the fuel is the aircraft's only large heat sink.

At Mach 4 the air that reaches the aircraft is hotter than most metals like to
be, so heat cannot be dumped into it. Heat from the cabin, the equipment and
the engine is carried away by the fuel on its way to the burner. That works as
long as the fuel does not get hot enough to break down and clog ("coke").

First-pass bookkeeping only: heat loads are lumped, the liner is film-cooled
with inlet air and takes fuel cooling only if film cooling is not enough, and
the heat picked up by the fuel is not credited back to the cycle.
"""
from __future__ import annotations


class ThermalManagement:
    def __init__(self, a):
        self.a = a

    def skin_temperature(self, T_outside: float, mach: float) -> float:
        """Temperature an uncooled skin settles at (adiabatic wall)."""
        return T_outside * (1.0 + self.a["skin_recovery"] * 0.2 * mach * mach)

    # [tutorial:thermal]
    def fuel_temperature(self, heat_load: float, fuel_flow: float) -> float:
        """Fuel temperature at the injector after soaking up `heat_load` [W]."""
        a = self.a
        if fuel_flow <= 0.0:
            return float("inf")
        rise = heat_load / (fuel_flow * a["fuel_cp"])
        return a["fuel_t_tank"] + rise

    def heat_sink_available(self, fuel_flow: float) -> float:
        """Heat [W] the fuel can take before it reaches its stability limit."""
        a = self.a
        return fuel_flow * a["fuel_cp"] * (a["fuel_t_max"] - a["fuel_t_tank"])
    # [/tutorial]

    def run(self, gas, o: dict, liner_area: float, duct_area: float) -> dict:
        """Heat loads, fuel temperature and material margins for one engine operating point."""
        a = self.a
        T_skin = self.skin_temperature(o["T0"], o["mach"])
        q_airframe = (a["airframe_ua"] * max(T_skin - a["cabin_t"], 0.0) + a["airframe_q_int"]) / a["n_engines"]
        q_systems = a["engine_q_sys"]
        q_cocoon = a["core_cocoon_ua"] * max(o["Tt2"] - a["cit_close_start"], 0.0) if o["door_core"] < 1.0 else 0.0

        # Liner: film cooling with inlet air. Fuel cooling only covers what film cooling cannot.
        T_film = o["Tt7"] - a["liner_film_eff"] * (o["Tt7"] - o["Tt2"])
        mass_flux = o["m_exit"] / duct_area
        h_gas = 0.003 * mass_flux * gas.cp(o["Tt7"], o["f_total"])      # Stanton number 0.003 (assumed)
        q_liner = max(h_gas * (T_film - a["liner_t_max"]) * liner_area, 0.0)

        q_total = q_airframe + q_systems + q_cocoon + q_liner
        T_fuel = min(self.fuel_temperature(q_total, o["fuel_flow"]), 2000.0)
        sink = self.heat_sink_available(o["fuel_flow"])
        blade = o["Tt4"] - a["blade_cooling_eff"] * (o["Tt4"] - o["Tt3"]) if o["core_on"] else None
        return {
            "T_skin": T_skin, "q_airframe": q_airframe, "q_systems": q_systems, "q_cocoon": q_cocoon,
            "q_liner": q_liner, "q_total": q_total, "heat_sink": sink,
            "heat_sink_used": q_total / sink if sink > 0 else float("inf"),
            "T_fuel": T_fuel, "T_liner": min(T_film, a["liner_t_max"]) if q_liner > 0 else T_film,
            "T_liner_film": T_film, "T_duct_wall": o["Tt2"], "T_blade": blade,
        }
