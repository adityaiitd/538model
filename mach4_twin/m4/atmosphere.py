"""International Standard Atmosphere (ISA 1976), sea level to 47 km. Sourced."""
from __future__ import annotations

import math

from .gas import G0, R_AIR

EARTH_RADIUS = 6_356_766.0   # m
T_SL, P_SL = 288.15, 101_325.0
# (base geopotential height [m], temperature gradient [K/m]) for each layer
_LAYERS = ((0.0, -0.0065), (11_000.0, 0.0), (20_000.0, 0.001), (32_000.0, 0.0028), (47_000.0, 0.0))


# [tutorial:atmosphere]
def isa(altitude_m: float, dT: float = 0.0):
    """Temperature [K], pressure [Pa], density [kg/m3] and speed of sound [m/s]."""
    h = EARTH_RADIUS * altitude_m / (EARTH_RADIUS + altitude_m)
    T, p = T_SL, P_SL
    for (h0, lapse), (h1, _) in zip(_LAYERS, _LAYERS[1:]):
        top = min(h, h1)
        if top <= h0:
            break
        if lapse:
            T_top = T + lapse * (top - h0)
            p *= (T_top / T) ** (-G0 / (lapse * R_AIR))
            T = T_top
        else:
            p *= math.exp(-G0 * (top - h0) / (R_AIR * T))
    T += dT
    rho = p / (R_AIR * T)
    a = math.sqrt(1.4 * R_AIR * T)
    return T, p, rho, a
# [/tutorial]


def altitude_from_pressure(p: float) -> float:
    """Geometric altitude [m] at which the standard atmosphere has pressure p."""
    lo, hi = 0.0, 46_000.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if isa(mid)[1] > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
