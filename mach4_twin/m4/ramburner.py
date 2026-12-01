"""Ram burner: one combustion duct shared by both operating modes.

At low speed it is the afterburner behind the turbojet. At high speed the
turbojet is closed off, air arrives through the ram duct, and the same burner
is the whole engine. In between it burns a mixture of the two streams.

Simplifications: combustion efficiency is constant; pressure loss is a fixed
"cold" loss from the flame holders plus the heat-addition (Rayleigh) loss
estimated for low Mach number; dissociation is not modelled, so the exit
temperature is capped.
"""
from __future__ import annotations

from .burner import fuel_to_reach, temperature_after_fuel


class RamBurner:
    def __init__(self, a):
        self.a = a
        self.lhv = a["fuel_lhv"]
        self.eta = a["ram_eta"]
        self.pi_cold = a["ram_pi_cold"]
        self.f_max = a["phi_max"] * a["fuel_stoich"]

    # [tutorial:ramburner]
    def burn(self, gas, T_in: float, P_in: float, f_in: float, T_target: float,
             mach_in: float, eff_health: float = 0.0):
        """Returns exit temperature, exit pressure and total fuel/air ratio."""
        efficiency = self.eta * (1.0 + eff_health)
        T_out = max(T_target, T_in)
        f_add = fuel_to_reach(gas, T_in, T_out, f_in, self.lhv, efficiency)
        if f_in + f_add > self.f_max:            # not enough oxygen left: burn what we can
            f_add = max(self.f_max - f_in, 0.0)
            T_out = temperature_after_fuel(gas, T_in, f_in, f_add, self.lhv, efficiency)
        heating_loss = 0.5 * gas.gamma(T_in, f_in) * mach_in ** 2 * (T_out / T_in - 1.0)
        P_out = P_in * self.pi_cold * (1.0 - min(heating_loss, 0.5))
        return T_out, P_out, f_in + f_add
    # [/tutorial]
