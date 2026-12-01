"""Main combustor of the turbojet core, and the shared heat-release maths.

The energy balance is written per kilogram of AIR in the stream. A stream that
has already burned f kilograms of fuel per kilogram of air carries
    H(T, f) = (1 + f) * h_air(T) + f * h_fuelpart(T)      [J per kg of air]
Adding more fuel raises f and releases its heating value.
"""
from __future__ import annotations


def enthalpy_per_kg_air(gas, T: float, f: float) -> float:
    return (1.0 + f) * gas.h_air(T) + f * gas.h_fuel_part(T)


def temperature_from_enthalpy(gas, H: float, f: float, guess: float = 1200.0) -> float:
    return gas.T_from_h(H / (1.0 + f), f, guess)


# [tutorial:burner]
def fuel_to_reach(gas, T_in: float, T_out: float, f_in: float, lhv: float, efficiency: float) -> float:
    """Extra fuel [kg per kg of air] that heats a stream from T_in to T_out."""
    heat_needed = ((1.0 + f_in) * (gas.h_air(T_out) - gas.h_air(T_in))
                   + f_in * (gas.h_fuel_part(T_out) - gas.h_fuel_part(T_in)))
    heat_per_kg_fuel = efficiency * lhv - gas.h_air(T_out) - gas.h_fuel_part(T_out)
    return max(heat_needed / heat_per_kg_fuel, 0.0)
# [/tutorial]


# [tutorial:burner]
def temperature_after_fuel(gas, T_in: float, f_in: float, df: float, lhv: float, efficiency: float) -> float:
    """Exit temperature when a fixed amount of fuel df is burned (inverse of fuel_to_reach)."""
    H = enthalpy_per_kg_air(gas, T_in, f_in) + df * efficiency * lhv
    return temperature_from_enthalpy(gas, H, f_in + df, guess=T_in + 800.0)
# [/tutorial]


class Burner:
    """Main combustor: raises compressor-exit air to the turbine inlet temperature."""

    def __init__(self, a):
        self.a = a
        self.lhv = a["fuel_lhv"]
        self.eta = a["burner_eta"]
        self.pi = a["burner_pi"]

    def run(self, gas, T3: float, P3: float, T4: float, eff_health: float = 0.0):
        f = fuel_to_reach(gas, T3, T4, 0.0, self.lhv, self.eta * (1.0 + eff_health))
        return f, P3 * self.pi
