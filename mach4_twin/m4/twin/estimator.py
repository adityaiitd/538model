"""Health estimation: work out the engine's condition from its sensor readings.

Each component has a "health parameter": the fractional change from new, e.g.
compressor efficiency -0.03 means the compressor has lost 3 % of its efficiency.
The estimator keeps a best guess of every health parameter and how sure it is.
At each time step it:
    1. asks the engine model what the sensors should read for that guess,
    2. compares with what the sensors actually read,
    3. nudges the guess to shrink the difference, trusting precise sensors more.
This is an extended Kalman filter. A least-squares version is included for
single snapshots.
"""
from __future__ import annotations

import numpy as np

from ..engine import HEALTH_KEYS
from .sensors import SENSOR_BY_KEY, SENSORS, read_model, sigma
from .sources import SensorRecord

# Nozzle and main-burner health are left out: with no thrust sensor in flight they
# cannot be told apart from the others. Add a test-stand thrust channel to estimate them.
ESTIMATED = ("inlet_recovery", "comp_eff", "comp_flow", "turb_eff", "turb_flow", "ram_eff")


class HealthEstimator:
    def __init__(self, engine, params=ESTIMATED, prior_sigma: float = 0.02,
                 drift_sigma: float = 3e-4, jacobian_every: int = 10):
        self.engine = engine
        self.params = tuple(params)
        self.x = np.zeros(len(self.params))                       # best guess of each health parameter
        self.P = np.eye(len(self.params)) * prior_sigma ** 2      # its uncertainty (covariance)
        self.Q = np.eye(len(self.params)) * drift_sigma ** 2      # how fast health may drift per step
        self.jacobian_every = jacobian_every
        self.surprise_limit = 4.0        # mean squared residual, in units of its expected value
        self.surprise_sigma = 0.01
        self._jac = None
        self._jac_key = None
        self._jac_age = 0
        self._jac_x = None

    # ---- model side ----------------------------------------------------------------
    def health_dict(self, x=None) -> dict:
        x = self.x if x is None else x
        h = dict.fromkeys(HEALTH_KEYS, 0.0)
        h.update({k: float(v) for k, v in zip(self.params, x)})
        return h

    # [tutorial:estimator]
    def predict(self, x, rec: SensorRecord, keys) -> np.ndarray:
        """What the sensors should read if the health parameters were x."""
        clean = read_model(self.engine.run(rec.mach, rec.alt, rec.throttle, self.health_dict(x)))
        return np.array([np.nan if clean[k] is None else clean[k] for k in keys])
    # [/tutorial]

    def jacobian(self, x, rec: SensorRecord, keys, base) -> np.ndarray:
        """Sensitivity of every sensor to every health parameter, by finite differences."""
        H = np.zeros((len(keys), len(x)))
        step = 0.003
        for j in range(len(x)):
            xp = x.copy()
            xp[j] += step
            H[:, j] = (self.predict(xp, rec, keys) - base) / step
        return np.nan_to_num(H)

    # [tutorial:estimator]
    @staticmethod
    def kalman_update(x, P, residual, H, R):
        """Blend the model's guess with the sensor evidence."""
        S = H @ P @ H.T + R                  # uncertainty of the predicted readings
        K = P @ H.T @ np.linalg.inv(S)       # gain: how much each sensor moves each guess
        x_new = x + K @ residual
        P_new = (np.eye(len(x)) - K @ H) @ P
        return x_new, P_new
    # [/tutorial]

    # ---- one time step -----------------------------------------------------------------
    def update(self, rec: SensorRecord) -> dict:
        keys = [s.key for s in SENSORS if rec.values.get(s.key) is not None]
        z = np.array([rec.values[k] for k in keys])
        self.P = self.P + self.Q
        base = self.predict(self.x, rec, keys)
        ok = ~np.isnan(base)
        keys = [k for k, good in zip(keys, ok) if good]
        z, base = z[ok], base[ok]
        jkey = (round(rec.mach, 2), round(rec.alt, -2), round(rec.throttle, 2), tuple(keys))
        stale = (self._jac is None or jkey != self._jac_key or self._jac_age >= self.jacobian_every
                 or np.max(np.abs(self.x - self._jac_x)) > 0.004)
        if stale:
            self._jac = self.jacobian(self.x, rec, keys, base)
            self._jac_key, self._jac_age, self._jac_x = jkey, 0, self.x.copy()
        self._jac_age += 1
        sig = np.array([sigma(SENSOR_BY_KEY[k], v) for k, v in zip(keys, z)])
        residual = z - base
        R = np.diag(sig ** 2)
        # Surprise check: if the readings are far outside what the current guess allows, something
        # has changed. Re-open the uncertainty so the estimate can move quickly.
        S = self._jac @ self.P @ self._jac.T + R
        surprise = float(residual @ np.linalg.solve(S, residual)) / max(len(keys), 1)
        if surprise > self.surprise_limit:
            self.P = self.P + np.eye(len(self.x)) * self.surprise_sigma ** 2
        self.x, self.P = self.kalman_update(self.x, self.P, residual, self._jac, R)
        self.x = np.clip(self.x, -0.2, 0.1)
        return {"t": rec.t, "estimate": dict(zip(self.params, self.x.tolist())),
                "sigma": dict(zip(self.params, np.sqrt(np.diag(self.P)).tolist())),
                "residual_sigma": dict(zip(keys, (residual / sig).tolist())), "surprise": surprise}

    def run(self, source) -> list:
        return [self.update(rec) for rec in source]


def least_squares_snapshot(engine, records, params=ESTIMATED, prior_sigma: float = 0.02, iterations: int = 4):
    """Health parameters that best explain a batch of readings taken at one operating point."""
    records = list(records)
    est = HealthEstimator(engine, params)
    rec = records[0]
    keys = [s.key for s in SENSORS if all(r.values.get(s.key) is not None for r in records)]
    z = np.array([np.mean([r.values[k] for r in records]) for k in keys])
    sig = np.array([sigma(SENSOR_BY_KEY[k], v) for k, v in zip(keys, z)]) / np.sqrt(len(records))
    x = np.zeros(len(params))
    for _ in range(iterations):
        base = est.predict(x, rec, keys)
        H = est.jacobian(x, rec, keys, base)
        A = np.vstack([H / sig[:, None], np.eye(len(x)) / prior_sigma])
        b = np.concatenate([(z - base) / sig, -x / prior_sigma])
        x = x + np.linalg.lstsq(A, b, rcond=None)[0]
    return dict(zip(params, x.tolist()))
