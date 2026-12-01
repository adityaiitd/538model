"""Variable-geometry mixed-compression inlet.

The inlet slows the air from flight speed to a low subsonic speed before it
reaches the engine. Above about Mach 1.3 it does this with a series of weak
oblique shocks followed by one weak normal ("terminal") shock just behind the
throat. Each shock costs some total pressure.

Simplifications (first pass):
  - Shock relations use a constant ratio of specific heats, 1.4.
  - The ramps are assumed to be positioned so that all oblique shocks are
    equally strong, which gives the best pressure recovery (Oswatitsch).
  - Capture ratio and bleed are simple schedules of Mach number.
"""
from __future__ import annotations

import math
from functools import lru_cache

from .util import bisect_root, clip

G = 1.4


# [tutorial:inlet]
def normal_shock_pt(mn: float) -> float:
    """Total-pressure ratio across a shock whose normal Mach number is mn."""
    if mn <= 1.0:
        return 1.0
    a = ((G + 1) * mn * mn / ((G - 1) * mn * mn + 2)) ** (G / (G - 1))
    b = ((G + 1) / (2 * G * mn * mn - (G - 1))) ** (1 / (G - 1))
    return a * b
# [/tutorial]


def oblique_shock(m1: float, beta: float):
    """Flow turning angle and downstream Mach for a shock at wave angle beta [rad]."""
    mn1 = m1 * math.sin(beta)
    theta = math.atan(2 / math.tan(beta) * (mn1 * mn1 - 1) / (m1 * m1 * (G + math.cos(2 * beta)) + 2))
    mn2 = math.sqrt((1 + 0.5 * (G - 1) * mn1 * mn1) / (G * mn1 * mn1 - 0.5 * (G - 1)))
    return theta, mn2 / math.sin(beta - theta)


@lru_cache(maxsize=4096)
def _shock_train(m0: float, n: int, m_terminal: float):
    """Equal-strength oblique shocks that slow m0 to m_terminal.

    Returns (normal Mach of each oblique shock, [wave angles], [turn angles], [Mach after each]).
    """
    if m0 <= m_terminal or n == 0:
        return 1.0, (), (), ()

    def after(mn):
        m = m0
        for _ in range(n):
            if mn >= m:
                return -1.0
            _, m = oblique_shock(m, math.asin(mn / m))
            if m <= 1.0:
                return -1.0
        return m

    mn = bisect_root(lambda x: after(x) - m_terminal, 1.0, min(m0, 3.0), tol=1e-9)
    betas, thetas, machs = [], [], []
    m = m0
    for _ in range(n):
        beta = math.asin(mn / m)
        theta, m = oblique_shock(m, beta)
        betas.append(beta)
        thetas.append(theta)
        machs.append(m)
    return mn, tuple(betas), tuple(thetas), tuple(machs)


class Inlet:
    def __init__(self, a):
        self.a = a

    def shocks(self, mach: float) -> dict:
        a = self.a
        mn, betas, thetas, machs = _shock_train(round(mach, 6), int(a["inlet_n_oblique"]), a["inlet_m_terminal"])
        m_terminal = machs[-1] if machs else max(mach, 1.0)
        return {"mn_oblique": mn, "betas_deg": [math.degrees(b) for b in betas],
                "turns_deg": [math.degrees(t) for t in thetas], "machs": list(machs),
                "m_terminal": m_terminal, "n_oblique": len(betas)}

    # [tutorial:inlet]
    def recovery(self, mach: float, health: float = 0.0) -> float:
        """Fraction of the free-stream total pressure that reaches the engine face."""
        a = self.a
        s = self.shocks(mach)
        oblique = normal_shock_pt(s["mn_oblique"]) ** s["n_oblique"]
        terminal = normal_shock_pt(s["m_terminal"])
        friction = 1.0 - a["inlet_visc_per_mach"] * max(mach - 1.0, 0.0)
        return oblique * terminal * a["inlet_pi_diffuser"] * friction * (1.0 + health)
    # [/tutorial]

    def capture_ratio(self, mach: float) -> float:
        """Largest fraction of the capture-area stream tube the inlet can swallow."""
        a = self.a
        md = a["cruise_mach"]
        x = clip((md - mach) / (md - 1.0), 0.0, 1.0)
        return 1.0 - (1.0 - a["inlet_mfr_m1"]) * x ** a["inlet_mfr_exp"]

    def bleed_fraction(self, mach: float) -> float:
        a = self.a
        return a["inlet_bleed_max"] * clip((mach - 1.5) / (a["cruise_mach"] - 1.5), 0.0, 1.0)

    def unstart_margin(self, mach: float, supercritical_ratio: float = 1.0):
        """Back-pressure rise [%] the terminal shock can absorb before it reaches the throat.

        None below the starting Mach number, where the inlet cannot unstart.
        """
        a = self.a
        if mach < a["inlet_m_start"]:
            return None
        s = self.shocks(mach)
        operating = normal_shock_pt(s["m_terminal"]) * supercritical_ratio
        return 100.0 * (normal_shock_pt(a["inlet_m_throat"]) / operating - 1.0)


def mil_e_5008b(mach: float) -> float:
    """Reference inlet recovery from MIL-E-5008B (sourced), used as a sanity check."""
    if mach <= 1.0:
        return 1.0
    return 1.0 - 0.075 * (mach - 1.0) ** 1.35
