"""The digital twin: the engine model, kept in step with one particular engine.

`TwinState` is the record of that engine's current condition. `DigitalTwin`
updates it from sensor data and answers questions with it: what thrust will
this engine give, and how close is it to each limit, given its wear?
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..engine import HEALTH_KEYS, HEALTH_LABELS, Engine
from .estimator import HealthEstimator
from .sources import SensorRecord


@dataclass
class TwinState:
    time: float = 0.0                 # s since the twin was started
    mach: float = 0.0
    alt: float = 0.0
    throttle: float = 0.0
    mode: str = "off"
    health: dict = field(default_factory=lambda: dict.fromkeys(HEALTH_KEYS, 0.0))        # best estimate
    health_sigma: dict = field(default_factory=dict)                                     # its 1-sigma uncertainty
    operating: dict = field(default_factory=dict)      # latest full model result at the estimated health
    hours: float = 0.0                # running time
    hot_hours: float = 0.0            # time within 50 K of the turbine temperature limit
    ram_hours: float = 0.0            # time in ramjet mode
    transitions: int = 0              # number of mode changes
    fuel_burned: float = 0.0          # kg

    def worn_components(self, threshold: float = 0.01) -> list:
        """Components whose estimated loss exceeds the threshold, worst first."""
        worn = [(HEALTH_LABELS[k], v) for k, v in self.health.items() if v < -threshold]
        return sorted(worn, key=lambda kv: kv[1])


class DigitalTwin:
    def __init__(self, engine: Engine, estimator: HealthEstimator | None = None):
        self.engine = engine
        self.estimator = estimator or HealthEstimator(engine)
        self.state = TwinState()
        self.log = []

    def ingest(self, rec: SensorRecord) -> dict:
        """Take one set of sensor readings and bring the twin up to date."""
        s = self.state
        step = self.estimator.update(rec)
        s.health.update(step["estimate"])
        s.health_sigma = step["sigma"]
        o = self.engine.run(rec.mach, rec.alt, rec.throttle, s.health)
        dt = max(rec.t - s.time, 0.0)
        if o["mode"] != s.mode and s.mode != "off":
            s.transitions += 1
        s.hours += dt / 3600.0
        s.ram_hours += dt / 3600.0 if o["mode"] == "ramjet" else 0.0
        s.hot_hours += dt / 3600.0 if (o["margin_t4"] is not None and o["margin_t4"] < 50.0) else 0.0
        s.fuel_burned += o["fuel_flow"] * dt
        s.time, s.mach, s.alt, s.throttle, s.mode, s.operating = rec.t, rec.mach, rec.alt, rec.throttle, o["mode"], o
        step["thrust"] = o["thrust"]
        step["thrust_new"] = self.engine.run(rec.mach, rec.alt, rec.throttle)["thrust"]
        self.log.append(step)
        return step

    def follow(self, source) -> list:
        return [self.ingest(rec) for rec in source]

    def predict(self, mach: float, alt: float, throttle: float) -> dict:
        """Performance of THIS engine, with its estimated wear, at any flight condition."""
        return self.engine.run(mach, alt, throttle, self.state.health)

    def margins(self) -> dict:
        return {k: v for k, v in self.state.operating.items() if k.startswith("margin_")}
