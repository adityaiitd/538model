"""Airframe: mass, wing area and drag. Deliberately simple.

The drag polar is  CD = CD0(M) + K(M) * CL^2  on the wing reference area.
CD0 and K are assumed curves, shaped like a slender delta and anchored to
published lift/drag ratios: about 11 subsonic, 7.8 at Mach 2 (Concorde 7.3),
6.6 at Mach 3 (SR-71 about 6.5, XB-70 about 7) and 6.0 at Mach 4.
"""
from __future__ import annotations

import math

from .atmosphere import isa
from .gas import G0
from .util import interp

_CD0_M = (0.0, 0.80, 0.95, 1.05, 1.20, 1.50, 2.00, 3.00, 4.00, 4.50)
_CD0 = (0.0080, 0.0080, 0.0100, 0.0170, 0.0180, 0.0140, 0.0105, 0.0090, 0.0080, 0.0078)


class Aircraft:
    def __init__(self, a, mtow: float):
        self.a = a
        self.mtow = mtow                               # take-off mass [kg]
        self.wing_area = mtow / a["wing_loading"]      # [m2]

    def cd0(self, mach: float) -> float:
        return interp(mach, _CD0_M, _CD0)

    def k(self, mach: float) -> float:
        a = self.a
        supersonic = a["k_sup_factor"] * math.sqrt(max(mach * mach - 1.0, 0.0)) / 4.0
        return max(a["k_sub"], supersonic)

    def drag(self, mach: float, alt: float, mass: float):
        """Drag [N], lift coefficient and lift/drag in level flight."""
        T, p, rho, snd = isa(alt)
        q = 0.7 * p * mach * mach
        cl = mass * G0 / (q * self.wing_area)
        cd = (self.cd0(mach) + self.k(mach) * cl * cl) * self.a["drag_factor"]
        return q * self.wing_area * cd, cl, cl / cd

    def cl_best(self, mach: float) -> float:
        """Lift coefficient for the best lift/drag."""
        return math.sqrt(self.cd0(mach) / self.k(mach))

    def ld_max(self, mach: float) -> float:
        return 1.0 / (2.0 * math.sqrt(self.cd0(mach) * self.k(mach))) / self.a["drag_factor"]

    def liftoff_speed(self) -> float:
        a = self.a
        return math.sqrt(2.0 * a["wing_loading"] * G0 / (1.225 * a["cl_max_to"]))

    def takeoff_thrust_to_weight(self) -> float:
        """Thrust/weight needed to climb at the required gradient with one engine failed."""
        a = self.a
        n = a["n_engines"]
        return n / (n - 1.0) * (1.0 / a["ld_takeoff"] + a["oei_gradient"])
