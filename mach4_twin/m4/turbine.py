"""Turbine: takes just enough energy out of the hot gas to drive the compressor.

The first row of turbine vanes is choked (the gas reaches Mach 1 there) at
every operating point of interest, so the turbine passes a flow proportional to
its inlet pressure and inversely to the square root of its inlet temperature.
The variable exhaust nozzle is assumed to hold the turbine expansion ratio at
its design value (simplification).
"""
from __future__ import annotations


class Turbine:
    def __init__(self, a):
        self.a = a
        self.eta = a["turb_eta"]
        self.expansion_ratio = None   # set at the design point
        self.area_per_flow = None     # effective vane area per unit design flow, set at the design point

    # [tutorial:turbine]
    def expand(self, gas, T_in: float, f: float, expansion_ratio: float, efficiency: float):
        """Exit temperature [K] and work delivered [J per kg of gas]."""
        T_ideal = gas.T_isentropic(T_in, 1.0 / expansion_ratio, f)
        work_ideal = gas.h(T_in, f) - gas.h(T_ideal, f)
        work = efficiency * work_ideal
        T_out = gas.T_from_h(gas.h(T_in, f) - work, f, guess=T_ideal)
        return T_out, work
    # [/tutorial]

    # [tutorial:turbine]
    def flow_per_pressure(self, gas, T_in: float, f: float, flow_health: float = 0.0) -> float:
        """Choked mass flow per unit inlet pressure and per unit design flow."""
        return self.area_per_flow * (1.0 + flow_health) * gas.throat(T_in, 1.0, f)[3]
    # [/tutorial]

    def expansion_ratio_for_work(self, gas, T_in: float, f: float, work: float) -> float:
        """Expansion ratio that delivers `work` [J per kg of gas]. Used once, at the design point."""
        T_ideal = gas.T_from_h(gas.h(T_in, f) - work / self.eta, f, guess=T_in - work / 1200.0)
        return gas.pressure_ratio(T_ideal, T_in, f)
