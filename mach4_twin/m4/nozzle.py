"""Variable convergent-divergent nozzle.

The nozzle turns pressure and heat into speed. The throat sets how much gas can
leave (it is choked: Mach 1). The widening section behind it lets the gas keep
accelerating to supersonic speed. Thrust is best when the gas leaves at exactly
the outside pressure; the exit area needed for that can be larger than the
airframe allows, in which case the nozzle is "under-expanded".

Simplifications: one-dimensional, loss-free expansion with a velocity
coefficient; no separation model when over-expanded.
"""
from __future__ import annotations

import math

from .util import bisect_root


class Nozzle:
    def __init__(self, a):
        self.a = a
        self.cv = a["nozzle_cv"]
        self.cd = a["nozzle_cd"]

    # [tutorial:nozzle]
    def ideal_exit(self, gas, Tt: float, Pt: float, f: float, P_outside: float):
        """Exit temperature and speed if the gas expands exactly to the outside pressure."""
        T_exit = gas.T_isentropic(Tt, P_outside / Pt, f)
        speed = math.sqrt(max(2.0 * (gas.h(Tt, f) - gas.h(T_exit, f)), 0.0))
        return T_exit, speed

    def gross_thrust(self, mass_flow: float, speed: float, P_exit: float, P_outside: float,
                     exit_area: float, cv: float) -> float:
        """Momentum of the jet plus any pressure left over at the exit plane [N]."""
        momentum = cv * mass_flow * speed
        leftover_pressure = (P_exit - P_outside) * exit_area
        return momentum + leftover_pressure
    # [/tutorial]

    def _exit_at_area(self, gas, Tt, Pt, f, mdot, area, T_throat, T_floor):
        """Supersonic exit state for a fixed exit area."""
        ht, R = gas.h(Tt, f), gas.R

        def excess(T):
            V = math.sqrt(max(2.0 * (ht - gas.h(T, f)), 0.0))
            P = Pt * gas.pressure_ratio(Tt, T, f)
            return P / (R * T) * V * area - mdot

        T = bisect_root(excess, T_floor, T_throat, tol=1e-4)
        V = math.sqrt(2.0 * (ht - gas.h(T, f)))
        return T, Pt * gas.pressure_ratio(Tt, T, f), V

    def run(self, gas, mdot: float, Tt: float, Pt: float, f: float, P0: float,
            a9_max: float, cv_health: float = 0.0, area_ratio: float | None = None) -> dict:
        """Size the throat for `mdot` and expand to the exit.

        area_ratio=None : exit area chosen for full expansion, capped at a9_max.
        area_ratio=x    : exit area forced to x times the throat area.
        """
        cv = self.cv * (1.0 + cv_health)
        T_th, P_th, V_th, flux = gas.throat(Tt, Pt, f)
        npr = Pt / P0
        if P_th <= P0:                                   # not choked: plain convergent flow
            T9, V9 = self.ideal_exit(gas, Tt, Pt, f, P0)
            a8 = mdot / (P0 / (gas.R * T9) * max(V9, 1.0)) / self.cd
            return {"a8": a8, "a9": a8, "T9": T9, "P9": P0, "V9": V9, "npr": npr, "choked": False,
                    "fg": self.gross_thrust(mdot, V9, P0, P0, a8, cv), "expansion": "subsonic"}
        a8 = mdot / flux / self.cd
        T9i, V9i = self.ideal_exit(gas, Tt, Pt, f, P0)
        a9_ideal = mdot / (P0 / (gas.R * T9i) * V9i)
        if area_ratio is None:
            if a9_ideal <= a9_max:
                a9, T9, P9, V9, state = max(a9_ideal, a8), T9i, P0, V9i, "full"
            else:
                a9 = max(a9_max, a8)
                T9, P9, V9 = self._exit_at_area(gas, Tt, Pt, f, mdot, a9, T_th, 0.5 * T9i)
                state = "under-expanded"
        else:
            a9 = max(area_ratio, 1.0) * a8 * self.cd
            T9, P9, V9 = self._exit_at_area(gas, Tt, Pt, f, mdot, a9, T_th, 0.25 * T9i)
            state = "under-expanded" if P9 > P0 * 1.01 else "over-expanded" if P9 < P0 * 0.99 else "full"
        return {"a8": a8, "a9": a9, "T9": T9, "P9": P9, "V9": V9, "npr": npr, "choked": True,
                "a9_ideal": a9_ideal, "fg": self.gross_thrust(mdot, V9, P9, P0, a9, cv), "expansion": state}
