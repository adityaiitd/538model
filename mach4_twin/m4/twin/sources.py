"""Where sensor data comes from.

The estimator only ever sees `SensorRecord` objects, and does not care who made
them. Today they come from `SyntheticSource` (the model plus noise). When test
or flight data exists, write it to a CSV with the same column names and use
`CsvSource` instead; nothing else in the twin changes.

CSV columns:  t, mach, alt, throttle, then one column per sensor key in
`sensors.SENSORS` (leave a cell empty when a channel is not valid).
"""
from __future__ import annotations

import csv
import random
from dataclasses import dataclass, field
from typing import Callable, Iterable, Iterator, Protocol

from .sensors import SENSORS, read_model, sigma


@dataclass
class SensorRecord:
    t: float                 # time [s]
    mach: float
    alt: float               # [m]
    throttle: float          # 0..1
    values: dict = field(default_factory=dict)   # sensor key -> reading, or None


class SensorSource(Protocol):
    def __iter__(self) -> Iterator[SensorRecord]: ...


class SyntheticSource:
    """Runs the engine model with a hidden 'true' health state and adds sensor noise."""

    def __init__(self, engine, schedule: Iterable[tuple], truth: Callable[[float], dict],
                 seed: int = 1, noise: bool = True):
        self.engine, self.schedule, self.truth = engine, list(schedule), truth
        self.seed, self.noise = seed, noise

    def __iter__(self):
        rng = random.Random(self.seed)
        for t, mach, alt, throttle in self.schedule:
            clean = read_model(self.engine.run(mach, alt, throttle, self.truth(t)))
            values = {}
            for s in SENSORS:
                v = clean[s.key]
                if v is not None and self.noise:
                    v += rng.gauss(0.0, sigma(s, v))
                values[s.key] = v
            yield SensorRecord(t, mach, alt, throttle, values)


class CsvSource:
    """Replays recorded data. This is the door for real test data."""

    def __init__(self, path):
        self.path = path

    def __iter__(self):
        with open(self.path, newline="") as fh:
            for row in csv.DictReader(fh):
                values = {s.key: (float(row[s.key]) if row.get(s.key) not in (None, "") else None)
                          for s in SENSORS}
                yield SensorRecord(float(row["t"]), float(row["mach"]), float(row["alt"]),
                                   float(row["throttle"]), values)


def write_csv(path, records: Iterable[SensorRecord]) -> None:
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "mach", "alt", "throttle"] + [s.key for s in SENSORS])
        for r in records:
            w.writerow([f"{r.t:.3f}", f"{r.mach:.5f}", f"{r.alt:.2f}", f"{r.throttle:.5f}"]
                       + ["" if r.values[s.key] is None else f"{r.values[s.key]:.6g}" for s in SENSORS])
