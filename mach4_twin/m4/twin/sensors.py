"""The instruments a real engine would carry, and how noisy each one is.

Each sensor reads one quantity the engine model also predicts. That pairing is
what makes a twin possible: where the reading and the prediction disagree, the
difference says something about the engine's condition.

Noise levels are assumed, typical of flight-quality instrumentation.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Sensor:
    key: str            # channel name, also the CSV column name
    label: str
    unit: str
    model_key: str      # the engine-model output this channel measures
    scale: float        # multiply the model value (SI) by this to get the channel unit
    noise_rel: float    # 1-sigma noise as a fraction of reading
    noise_abs: float    # 1-sigma noise floor, in channel units
    needs_core: bool    # only valid while the turbojet core is running


SENSORS = (
    Sensor("P2", "Engine-face pressure", "kPa", "Pt2", 1e-3, 0.0025, 0.02, False),
    Sensor("N", "Shaft speed", "%", "n", 100.0, 0.0005, 0.02, True),
    Sensor("P3", "Compressor exit pressure", "kPa", "Pt3", 1e-3, 0.0025, 0.05, True),
    Sensor("T3", "Compressor exit temperature", "K", "Tt3", 1.0, 0.0, 2.0, True),
    Sensor("T5", "Turbine exit temperature", "K", "Tt5", 1.0, 0.0, 4.0, True),
    Sensor("P5", "Turbine exit pressure", "kPa", "Pt5", 1e-3, 0.0025, 0.05, True),
    Sensor("WF_CORE", "Core fuel flow", "kg/s", "fuel_core", 1.0, 0.004, 0.002, True),
    Sensor("WF_RAM", "Afterburner fuel flow", "kg/s", "fuel_ram", 1.0, 0.004, 0.002, False),
    Sensor("P7", "Afterburner pressure", "kPa", "Pt7", 1e-3, 0.0025, 0.05, False),
    Sensor("A8", "Nozzle throat area", "m2", "a8", 1.0, 0.004, 0.0005, False),
)
SENSOR_BY_KEY = {s.key: s for s in SENSORS}


def read_model(o: dict) -> dict:
    """Noise-free sensor readings for one engine-model result. None = channel not valid."""
    out = {}
    for s in SENSORS:
        v = o.get(s.model_key)
        out[s.key] = None if (v is None or (s.needs_core and not o["core_on"])) else v * s.scale
    return out


def sigma(sensor: Sensor, value: float) -> float:
    return max(abs(value) * sensor.noise_rel, sensor.noise_abs)
