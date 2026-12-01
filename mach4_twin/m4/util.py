"""Small numerical helpers (no SciPy needed)."""
from __future__ import annotations

import bisect


def solve_bracketed(f, a, b, tol=1e-6, max_iter=60, fa=None, fb=None):
    """Root of f on [a, b] by the Illinois method (bracketed, superlinear).

    f(a) and f(b) must have opposite signs. `tol` is absolute, on x.
    """
    fa = f(a) if fa is None else fa
    fb = f(b) if fb is None else fb
    if fa == 0.0:
        return a
    if fb == 0.0:
        return b
    if fa * fb > 0.0:
        raise ValueError(f"root not bracketed: f({a})={fa}, f({b})={fb}")
    side = 0
    x_prev = a
    x = b
    for _ in range(max_iter):
        x = (a * fb - b * fa) / (fb - fa)
        fx = f(x)
        if fx == 0.0 or abs(x - x_prev) < tol or abs(b - a) < tol:
            return x
        x_prev = x
        if fx * fb > 0.0:          # x replaces b
            b, fb = x, fx
            if side == -1:
                fa *= 0.5
            side = -1
        else:                      # x replaces a
            a, fa = x, fx
            if side == +1:
                fb *= 0.5
            side = +1
    return x


def bisect_root(f, a, b, tol=1e-6, max_iter=80):
    """Plain bisection. Slow but cannot fail on a bracketed, continuous function."""
    fa = f(a)
    for _ in range(max_iter):
        m = 0.5 * (a + b)
        fm = f(m)
        if (fm > 0.0) == (fa > 0.0):
            a, fa = m, fm
        else:
            b = m
        if b - a < tol:
            break
    return 0.5 * (a + b)


def clip(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def interp(x, xs, ys):
    """Piecewise-linear interpolation, flat outside the table."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    i = bisect.bisect_right(xs, x) - 1
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + t * (ys[i + 1] - ys[i])
