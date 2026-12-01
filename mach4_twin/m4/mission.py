"""Mission runner: flies take-off, climb, cruise and descent and logs the time history.

Method: the energy-state approximation. Along a prescribed Mach/altitude path,
the time to gain a slice of energy height  e = h + V^2/2g  is
    dt = W * de / ((thrust - drag) * V)
which works for climb (thrust > drag) and for descent (thrust < drag) alike.
Cruise is flown as a cruise-climb at Mach 4 with thrust equal to drag.

Simplifications: no wind, standard day, no turns, straight-line distance.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .atmosphere import altitude_from_pressure, isa
from .gas import G0
from .util import clip, solve_bracketed

LOG_KEYS = ("mode", "thrust", "isp", "fuel_flow", "Tt2", "Tt3", "Tt4", "Tt5", "Tt6", "Tt7", "T9",
            "Pt2", "Pt3", "Pt4", "Pt5", "Pt6", "Pt7", "P0", "T0", "m_core", "m_bypass", "m_dump", "m_air",
            "door_core", "door_bypass", "bypass_share", "n", "pr_comp", "epr", "a8", "a9", "phi",
            "pi_inlet", "capture_ratio", "shock_betas", "m_terminal", "V9",
            "margin_t4", "margin_cit", "margin_t3", "margin_surge", "margin_unstart", "margin_liner",
            "margin_duct", "margin_blade", "margin_fuel", "margin_material", "th_T_fuel", "th_T_skin",
            "th_q_total", "th_heat_sink_used", "limiter")


def climb_altitude(a, mach: float) -> float:
    """Altitude [m] flown at each Mach number on the way up (and back down)."""
    if mach <= 0.30:
        return 0.0
    if mach <= 0.90:
        return (mach - 0.30) / 0.60 * 9000.0
    if mach <= 1.25:
        return 9000.0 + (mach - 0.90) / 0.35 * 2000.0
    return max(11000.0, altitude_from_pressure(a["q_climb"] / (0.7 * mach * mach)))


def cruise_band(a):
    """Lowest and highest cruise altitude [m]."""
    if a["cruise_alt_auto"]:
        lo = climb_altitude(a, a["cruise_mach"])
        return lo, lo + 3500.0
    return a["cruise_alt_min"], a["cruise_alt_max"]


def energy_height(mach: float, alt: float) -> float:
    V = mach * isa(alt)[3]
    return alt + V * V / (2.0 * G0)


@dataclass
class MissionResult:
    history: list = field(default_factory=list)
    fuel: dict = field(default_factory=dict)       # kg by phase
    dist: dict = field(default_factory=dict)       # m by phase
    time: dict = field(default_factory=dict)       # s by phase
    flags: list = field(default_factory=list)
    min_td: dict = field(default_factory=dict)     # smallest thrust/drag in climb and where
    cruise: dict = field(default_factory=dict)
    mass_at_mach: list = field(default_factory=list)

    @property
    def fuel_burn(self) -> float:
        return sum(self.fuel.values())

    @property
    def total_time(self) -> float:
        return sum(self.time.values())

    @property
    def total_dist(self) -> float:
        return sum(self.dist.values())


class Mission:
    def __init__(self, a, aircraft, engine, health: dict | None = None):
        self.a, self.ac, self.eng, self.health = a, aircraft, engine, health
        self.n = a["n_engines"]

    # ------------------------------------------------------------------ helpers
    def _point(self, mach, alt, throttle):
        return self.eng.run(mach, alt, throttle, self.health)

    def _log(self, res, phase, t, s, mass, mach, alt, o, drag, ld, throttle):
        row = {"phase": phase, "t": t, "dist": s, "mass": mass, "mach": mach, "alt": alt,
               "thrust_total": self.n * o["thrust"], "drag": drag, "ld": ld, "throttle": throttle,
               "fuel_flow_total": self.n * o["fuel_flow"]}
        row.update({k: o[k] for k in LOG_KEYS})
        res.history.append(row)

    def _climb_throttle(self, mach, alt, mass):
        """Dry power while it gives a healthy margin subsonically, otherwise full burner."""
        drag, cl, ld = self.ac.drag(mach, alt, mass) if mach > 0.25 else (0.03 * mass * G0, 0.0, 0.0)
        if 0.3 < mach < 0.95:
            o = self._point(mach, alt, 0.5)
            if self.n * o["thrust"] > 1.5 * drag:
                return 0.5, o, drag, ld
        return 1.0, self._point(mach, alt, 1.0), drag, ld

    # ------------------------------------------------------------------ phases
    def _takeoff(self, res, mass):
        """Ground roll from brake release to lift-off, at full power."""
        v_lof = self.ac.liftoff_speed()
        m_lof = v_lof / isa(0.0)[3]
        power = 1.0 if self.a["takeoff_afterburner"] else 0.5
        o = self._point(0.5 * m_lof, 0.0, power)
        thrust = self.n * o["thrust"]
        # rolling friction 0.03; mean air drag over the roll taken as a quarter of lift-off drag (assumed)
        accel = thrust / mass - 0.03 * G0 - 0.25 * G0 / self.a["ld_takeoff"]
        t = v_lof / accel
        s = 0.5 * v_lof * t
        fuel = self.n * o["fuel_flow"] * t
        self._log(res, "take-off", 0.0, 0.0, mass, 0.0, 0.0, self._point(0.0, 0.0, power), 0.0, 0.0, power)
        res.fuel["take-off"], res.dist["take-off"], res.time["take-off"] = fuel, s, t
        res.cruise["v_liftoff"] = v_lof
        res.cruise["ground_roll"] = s
        return m_lof, t, s, mass - fuel

    def _path(self, res, phase, machs, alts, t, s, mass, descending, record=True):
        """Fly along a list of (Mach, altitude) nodes with the energy method."""
        fuel0, t0, s0 = mass, t, s
        worst = (9.9, 0.0)
        for i in range(len(machs) - 1):
            m_mid = 0.5 * (machs[i] + machs[i + 1])
            h_mid = 0.5 * (alts[i] + alts[i + 1])
            de = energy_height(machs[i + 1], alts[i + 1]) - energy_height(machs[i], alts[i])
            if descending:
                throttle = self.a["idle_throttle"]
                o = self._point(m_mid, h_mid, throttle)
                drag, cl, ld = self.ac.drag(m_mid, h_mid, mass)
            else:
                throttle, o, drag, ld = self._climb_throttle(m_mid, h_mid, mass)
            thrust = self.n * o["thrust"]
            net = thrust - drag
            if descending:
                net = min(net, -0.25 * drag)      # speed brakes assumed if idle thrust is too high
            else:
                td = thrust / drag
                if td < worst[0]:
                    worst = (td, m_mid)
                if net < 0.03 * drag:
                    res.flags.append(f"thrust pinch in climb at Mach {m_mid:.2f} (thrust/drag {td:.2f})")
                    net = 0.03 * drag
            V = m_mid * isa(h_mid)[3]
            dt = mass * G0 * de / (net * V)
            mass -= self.n * o["fuel_flow"] * dt
            t += dt
            s += V * dt
            if record:
                self._log(res, phase, t - 0.5 * dt, s - 0.5 * V * dt, mass, m_mid, h_mid, o, drag, ld, throttle)
            if not descending:
                res.mass_at_mach.append((m_mid, mass))
        if record:
            res.fuel[phase], res.dist[phase], res.time[phase] = fuel0 - mass, s - s0, t - t0
            if not descending:
                res.min_td = {"value": worst[0], "mach": worst[1]}
        return t, s, mass

    def _cruise_alt(self, mass):
        a, M = self.a, self.a["cruise_mach"]
        p = mass * G0 / (0.7 * M * M * self.ac.wing_area * self.ac.cl_best(M))
        return clip(altitude_from_pressure(p), *cruise_band(a))

    def cruise_point(self, mass):
        """Throttle that makes thrust equal drag at Mach 4 for the current mass."""
        M = self.a["cruise_mach"]
        alt = self._cruise_alt(mass)
        drag, cl, ld = self.ac.drag(M, alt, mass)
        full = self._point(M, alt, 1.0)
        if self.n * full["thrust"] <= drag:
            return alt, drag, ld, 1.0, full, False
        f = lambda th: self.n * self._point(M, alt, th)["thrust"] - drag
        throttle = solve_bracketed(f, 0.0, 1.0, tol=2e-4, fb=self.n * full["thrust"] - drag)
        return alt, drag, ld, throttle, self._point(M, alt, throttle), True

    def _cruise(self, res, t, s, mass, s_end, steps, record=True):
        M = self.a["cruise_mach"]
        fuel0, t0, s0 = mass, t, s
        ds = (s_end - s) / steps
        dm_prev = 0.0
        sums = {"ld": 0.0, "isp": 0.0, "throttle": 0.0}
        short = False
        for _ in range(steps):
            alt, drag, ld, throttle, o, ok = self.cruise_point(mass - 0.5 * dm_prev)
            short = short or not ok
            V = M * isa(alt)[3]
            dt = ds / V
            dm_prev = self.n * o["fuel_flow"] * dt
            if record:
                self._log(res, "cruise", t + 0.5 * dt, s + 0.5 * ds, mass - 0.5 * dm_prev, M, alt, o, drag, ld, throttle)
            mass -= dm_prev
            t += dt
            s += ds
            for k, v in (("ld", ld), ("isp", o["isp"]), ("throttle", throttle)):
                sums[k] += v / steps
        if short:
            res.flags.append("cruise thrust is less than drag at full throttle")
        if record:
            res.fuel["cruise"], res.dist["cruise"], res.time["cruise"] = fuel0 - mass, s - s0, t - t0
            res.cruise.update({"ld": sums["ld"], "isp": sums["isp"], "throttle": sums["throttle"],
                               "alt_start": res.history[-steps]["alt"], "alt_end": alt,
                               "mass_start": fuel0, "mass_end": mass})
        return t, s, mass, alt

    def _descent_nodes(self, alt_start, d_mach):
        M = self.a["cruise_mach"]
        n = max(int(round((M - 0.3) / d_mach)), 1)
        machs = [M - (M - 0.3) * i / n for i in range(n + 1)]
        alts = [climb_altitude(self.a, m) for m in machs]
        alts[0] = alt_start
        return machs, alts

    # ------------------------------------------------------------------ the whole flight
    def fly(self, d_mach: float = 0.05, cruise_steps: int = 40) -> MissionResult:
        a = self.a
        res = MissionResult()
        m_lof, t, s, mass = self._takeoff(res, self.ac.mtow)

        n = max(int(round((a["cruise_mach"] - m_lof) / d_mach)), 1)
        machs = [m_lof + (a["cruise_mach"] - m_lof) * i / n for i in range(n + 1)]
        alts = [climb_altitude(a, m) for m in machs]
        t, s, mass = self._path(res, "climb", machs, alts, t, s, mass, descending=False)

        range_m = a["range_km"] * 1e3
        # Descent distance barely depends on mass, so estimate it once, then refine once.
        dm, da = self._descent_nodes(sum(cruise_band(a)) / 2.0, 0.2)
        s_desc = self._path(res, "descent", dm, da, 0.0, 0.0, 0.7 * mass, True, record=False)[1]
        if s + s_desc >= range_m:
            res.flags.append("climb and descent alone exceed the design range")
        for attempt in range(2):
            mark = len(res.history)
            t_c, s_c, mass_c, alt_c = self._cruise(res, t, s, mass, max(range_m - s_desc, s + 1e3), cruise_steps)
            dm, da = self._descent_nodes(alt_c, d_mach * 2)
            mark_d = len(res.history)
            t_d, s_d, mass_d = self._path(res, "descent", dm, da, t_c, s_c, mass_c, True)
            if abs(s_d - range_m) < 2e3 or attempt == 1:
                break
            s_desc += s_d - range_m
            del res.history[mark:]
        o = self._point(0.3, 0.0, a["idle_throttle"])
        self._log(res, "descent", t_d, s_d, mass_d, 0.3, 0.0, o, 0.0, 0.0, a["idle_throttle"])
        res.cruise["landing_mass"] = mass_d
        return res
