"""Axial compressor with a simple analytic map.

A compressor "map" says, for each shaft speed, how much air it passes and how
much pressure it adds. Real maps come from rig tests. This first pass uses
analytic curves with the right shape:

  backbone   - the best-efficiency point at each corrected speed Nc.
               Ideal work ~ Nc^2. Flow is chosen so that the backbone is also the
               working line a healthy engine follows (choked turbine, fixed
               turbine expansion ratio), so off-design points stay on the map.
  speed line - at fixed speed, less flow gives more pressure (straight line)
  surge line - the lowest-flow end of each speed line; beyond it the flow breaks
               down. The distance to surge shrinks at low corrected speed, as it
               does in fixed-geometry compressors when the front stages stall.

All flows are "corrected" (referred to sea-level standard conditions) and are
expressed relative to the design flow, so the same map serves any engine size.
"""
from __future__ import annotations

from .atmosphere import P_SL, T_SL
from .util import bisect_root, clip

K = 0.2857  # (gamma-1)/gamma for cold air, used only to shape the map


class Compressor:
    def __init__(self, a):
        self.a = a
        self.pr_d = a["comp_pr"]
        self.eta_d = a["comp_eta"]
        self.m = a["comp_line_slope"]
        self.dw = a["comp_surge_dw"]

    # ---- the map ----------------------------------------------------------------
    # [tutorial:compressor]
    def backbone(self, nc: float):
        """Relative corrected flow and pressure ratio at the best-efficiency point."""
        pr = (1.0 + (self.pr_d ** K - 1.0) * nc * nc) ** (1.0 / K)
        if nc >= 0.5:
            w = pr / (self.pr_d * nc)
        else:                       # below half speed the map is only a placeholder (assumed shape)
            w = self.backbone(0.5)[0] * (nc / 0.5) ** 1.5
        return w, pr
    # [/tutorial]

    def surge_dw(self, nc: float) -> float:
        """Flow reduction from the backbone to surge; shrinks at low corrected speed."""
        return self.dw * clip(0.25 + 0.75 * (nc - 0.6) / 0.3, 0.25, 1.0)

    def speed_line(self, nc: float, w: float, flow_health: float = 0.0) -> float:
        """Pressure ratio on the speed line nc at relative corrected flow w."""
        w_bb, pr_bb = self.backbone(nc)
        w_bb *= 1.0 + flow_health
        return pr_bb * (1.0 + self.m * (1.0 - w / w_bb))

    def surge_pr(self, w: float, flow_health: float = 0.0) -> float:
        """Pressure ratio on the surge line at relative corrected flow w."""
        def surge_flow(nc):
            return self.backbone(nc)[0] * (1.0 + flow_health) * (1.0 - self.surge_dw(nc)) - w
        nc = bisect_root(surge_flow, 0.2, 1.4, tol=1e-6)
        return self.backbone(nc)[1] * (1.0 + self.m * self.surge_dw(nc))

    def efficiency(self, nc: float, w: float, flow_health: float = 0.0, eff_health: float = 0.0) -> float:
        w_bb = self.backbone(nc)[0] * (1.0 + flow_health)
        off_speed = 0.20 * (1.0 - nc) ** 2 if nc < 1.0 else 1.0 * (nc - 1.0) ** 2
        off_flow = 4.0 * (w / w_bb - 1.0) ** 2
        return (self.eta_d - off_speed - off_flow) * (1.0 + eff_health)

    # ---- the thermodynamics -------------------------------------------------------
    # [tutorial:compressor]
    def compress(self, gas, T_in: float, pressure_ratio: float, efficiency: float):
        """Exit temperature [K] and shaft work [J per kg of air] for a pressure ratio."""
        T_ideal = gas.T_isentropic(T_in, pressure_ratio)
        work_ideal = gas.h(T_ideal) - gas.h(T_in)
        work = work_ideal / efficiency
        T_out = gas.T_from_h(gas.h(T_in) + work, guess=T_ideal)
        return T_out, work
    # [/tutorial]

    def surge_margin(self, w: float, pr: float, flow_health: float = 0.0) -> float:
        """Surge margin [%] at constant flow."""
        return 100.0 * (self.surge_pr(w, flow_health) / pr - 1.0)

    @staticmethod
    def corrected_to_actual(w_corrected: float, T: float, P: float) -> float:
        return w_corrected * (P / P_SL) / (T / T_SL) ** 0.5
