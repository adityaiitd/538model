"""Gas properties that change with temperature.

Air and kerosene combustion products are treated as thermally perfect gases:
specific heat cp depends on temperature T and on the fuel/air ratio f, but not
on pressure. The cp polynomials are sourced from Walsh & Fletcher, "Gas Turbine
Performance" (2nd ed., ch. 3), valid 200-2000 K; outside that range cp is held
constant (simplification). Dissociation is not modelled (simplification), which
is why the ram-burner temperature is capped in the assumptions.

All quantities are SI. Enthalpy h is "sensible" enthalpy above 298.15 K, per kg
of mixture, so it can be used directly with a lower heating value.
"""
from __future__ import annotations

import math

R_AIR = 287.05      # J/kg/K, sourced. Held constant for products too (simplification, <0.1% error)
T_REF = 298.15      # K, reference for enthalpy and heating value
G0 = 9.80665        # m/s2

# cp [kJ/kg/K] = sum(A_i * (T/1000)^i)  +  f/(1+f) * sum(B_i * (T/1000)^i)
_A = (0.992313, 0.236688, -1.852148, 6.083152, -8.893933, 7.097112, -3.234725, 0.794571, -0.081873)
_B = (-0.718874, 8.747481, -15.863157, 17.254096, -10.233795, 3.081778, -0.361112, -0.003919)
_Z_LO, _Z_HI = 0.2, 2.0


def _poly(c, z):
    acc = 0.0
    for a in reversed(c):
        acc = acc * z + a
    return acc


def _make(c):
    """Return cp(T), h(T), phi(T) for one polynomial, with constant-cp extrapolation."""
    c_h = tuple(a / (i + 1) for i, a in enumerate(c))
    c_p = tuple(a / i for i, a in enumerate(c) if i > 0)
    c0 = c[0]

    def cp_in(z):
        return 1e3 * _poly(c, z)

    def h_in(z):
        return 1e6 * z * _poly(c_h, z)

    def phi_in(z):
        return 1e3 * (c0 * math.log(z) + z * _poly(c_p, z))

    cp_lo, cp_hi = cp_in(_Z_LO), cp_in(_Z_HI)
    h_lo, h_hi = h_in(_Z_LO), h_in(_Z_HI)
    p_lo, p_hi = phi_in(_Z_LO), phi_in(_Z_HI)
    h_ref = h_in(T_REF / 1000.0)

    def cp(T):
        z = T * 1e-3
        if z > _Z_HI:
            return cp_hi
        if z < _Z_LO:
            return cp_lo
        return cp_in(z)

    def h(T):
        z = T * 1e-3
        if z > _Z_HI:
            return h_hi + cp_hi * (T - 1000.0 * _Z_HI) - h_ref
        if z < _Z_LO:
            return h_lo + cp_lo * (T - 1000.0 * _Z_LO) - h_ref
        return h_in(z) - h_ref

    def phi(T):
        z = T * 1e-3
        if z > _Z_HI:
            return p_hi + cp_hi * math.log(z / _Z_HI)
        if z < _Z_LO:
            return p_lo + cp_lo * math.log(z / _Z_LO)
        return phi_in(z)

    return cp, h, phi


_cpA, _hA, _phiA = _make(_A)
_cpB, _hB, _phiB = _make(_B)


class Gas:
    """Property calls used by every component.

    `Gas()` is the real, variable-property model.
    `Gas(ideal=True)` is a constant-cp gas used only to check the code against
    textbook formulas.
    """

    def __init__(self, ideal: bool = False, gamma: float = 1.4):
        self.ideal = ideal
        self.R = R_AIR
        if ideal:
            self._cp0 = gamma * R_AIR / (gamma - 1.0)

    # ---- basic properties ---------------------------------------------------------
    def cp(self, T, f=0.0):
        if self.ideal:
            return self._cp0
        return _cpA(T) + f / (1.0 + f) * _cpB(T) if f else _cpA(T)

    def gamma(self, T, f=0.0):
        c = self.cp(T, f)
        return c / (c - self.R)

    def h(self, T, f=0.0):
        """Sensible enthalpy per kg of mixture [J/kg]."""
        if self.ideal:
            return self._cp0 * (T - T_REF)
        return _hA(T) + f / (1.0 + f) * _hB(T) if f else _hA(T)

    def phi(self, T, f=0.0):
        """Entropy function: integral of cp/T dT [J/kg/K]."""
        if self.ideal:
            return self._cp0 * math.log(T)
        return _phiA(T) + f / (1.0 + f) * _phiB(T) if f else _phiA(T)

    def h_air(self, T):
        return self._cp0 * (T - T_REF) if self.ideal else _hA(T)

    def h_fuel_part(self, T):
        """Extra enthalpy of combustion products, per kg of fuel burned."""
        return 0.0 if self.ideal else _hB(T)

    # ---- inversions -----------------------------------------------------------------
    def T_from_h(self, h, f=0.0, guess=None):
        if self.ideal:
            return T_REF + h / self._cp0
        T = guess if guess else T_REF + h / 1100.0
        for _ in range(30):
            dT = (h - self.h(T, f)) / self.cp(T, f)
            T += dT
            if abs(dT) < 1e-5:
                break
        return T

    def T_from_phi(self, phi, f=0.0, guess=800.0):
        if self.ideal:
            return math.exp(phi / self._cp0)
        T = guess
        for _ in range(40):
            dT = (phi - self.phi(T, f)) * T / self.cp(T, f)
            # entropy is steep at low T: limit the step so Newton cannot overshoot
            if dT > 0.5 * T:
                dT = 0.5 * T
            elif dT < -0.4 * T:
                dT = -0.4 * T
            T += dT
            if abs(dT) < 1e-5:
                break
        return T

    # ---- processes ------------------------------------------------------------------
    def T_isentropic(self, T1, pressure_ratio, f=0.0):
        """Temperature after a loss-free pressure change P2/P1 = pressure_ratio."""
        target = self.phi(T1, f) + self.R * math.log(pressure_ratio)
        guess = T1 * pressure_ratio ** (self.R / self.cp(T1, f))
        return self.T_from_phi(target, f, guess)

    def pressure_ratio(self, T1, T2, f=0.0):
        """P2/P1 for a loss-free change from T1 to T2."""
        return math.exp((self.phi(T2, f) - self.phi(T1, f)) / self.R)

    def stagnation(self, T, P, V, f=0.0):
        """Total (stagnation) temperature and pressure of a stream moving at speed V."""
        Tt = self.T_from_h(self.h(T, f) + 0.5 * V * V, f, guess=T + 0.5 * V * V / self.cp(T, f))
        return Tt, P * self.pressure_ratio(T, Tt, f)

    def static_at_mach(self, Tt, Pt, M, f=0.0):
        """Static temperature, pressure and speed of a stream at Mach M."""
        ht = self.h(Tt, f)
        T = Tt / (1.0 + 0.5 * (self.gamma(Tt, f) - 1.0) * M * M)
        for _ in range(30):
            g = self.gamma(T, f)
            res = self.h(T, f) + 0.5 * M * M * g * self.R * T - ht
            dT = -res / (self.cp(T, f) + 0.5 * M * M * g * self.R)
            T += dT
            if abs(dT) < 1e-5:
                break
        V = M * math.sqrt(self.gamma(T, f) * self.R * T)
        return T, Pt * self.pressure_ratio(Tt, T, f), V

    def throat(self, Tt, Pt, f=0.0):
        """Conditions at a choked throat (Mach 1): T, P, V and mass flux [kg/s/m2]."""
        T, P, V = self.static_at_mach(Tt, Pt, 1.0, f)
        return T, P, V, P / (self.R * T) * V

    def mach_from_flux(self, Tt, Pt, flux, f=0.0):
        """Subsonic Mach number that passes `flux` [kg/s/m2] at the given total state."""
        g = self.gamma(Tt, f)
        k = flux * math.sqrt(self.R * Tt / g) / Pt
        M = k
        for _ in range(12):
            M = k * (1.0 + 0.5 * (g - 1.0) * M * M) ** ((g + 1.0) / (2.0 * (g - 1.0)))
            if M >= 1.0:
                return 1.0
        return M
