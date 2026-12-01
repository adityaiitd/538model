"""Cost model: development, production, operating cost and the ticket price that breaks even.

Method: the DAPCA IV cost-estimating relationships (RAND, as published in Raymer,
"Aircraft Design: A Conceptual Approach", 5th ed., in 2012 dollars). They predict
labour hours and costs from empty weight, top speed and the number built.
The coefficients below are reproduced from memory of that source and MUST be
checked against the book before anyone relies on the absolute numbers; the
report says so. DAPCA was fitted to military aircraft, so civil certification,
a new engine and cabin interiors are added as separate, assumed items.

Every cost is returned as low / likely / high. The spread is assumed and is wide
on purpose: aircraft programmes overrun far more often than they underrun.
"""
from __future__ import annotations

import math

from .atmosphere import isa
from .program import src

RATES_2012 = {"engineering": 115.0, "tooling": 118.0, "quality": 108.0, "manufacturing": 98.0}   # $/hour, sourced: Raymer
HOT_STRUCTURE = 1.5      # titanium and high-temperature composite instead of aluminium (assumed, Raymer suggests 1.1 to 1.8)
CIVIL_CERT = 1.3         # extra engineering and flight test for civil certification (assumed)
FLIGHT_TEST_AIRCRAFT = 4
ENGINE_DEV = {"low": 1.5e9, "likely": 3.0e9, "high": 6.0e9}       # new engine programme, today's dollars (assumed)
SPREAD = {"low": (0.75, 0.85), "likely": (1.0, 1.0), "high": (1.8, 1.35)}   # (development, production) multipliers, assumed
LOAD_FACTOR = 0.75
CAPITAL_RECOVERY = 0.10  # yearly payment per dollar of aircraft price: 20 years at about 7.5% (assumed)
HOURS_PER_YEAR = {"low": 3500.0, "likely": 3000.0, "high": 2200.0}  # flight hours per aircraft per year (assumed)


def inflation() -> float:
    a, b = src("cpi_2012"), src("cpi_latest")
    return b / a if a and b else 1.4       # fallback is assumed and flagged in the report


def program_cost(empty_kg: float, v_max: float, mach: float, thrust_n: float, t4_k: float, n_engines: int,
                 seats: int, quantity: int) -> dict:
    """Development and unit production cost for a production run of `quantity`, today's dollars."""
    we, v, q = empty_kg * 2.20462, v_max * 1.94384, float(quantity)
    h_eng = 4.86 * we ** 0.777 * v ** 0.894 * q ** 0.163
    h_tool = 5.99 * we ** 0.777 * v ** 0.696 * q ** 0.263
    h_mfg = 7.37 * we ** 0.82 * v ** 0.484 * q ** 0.641
    h_qc = 0.133 * h_mfg
    c_dev_support = 91.3 * we ** 0.630 * v ** 1.3
    c_flight_test = 2498.0 * we ** 0.325 * v ** 0.822 * FLIGHT_TEST_AIRCRAFT ** 1.21
    c_materials = 22.1 * we ** 0.921 * v ** 0.621 * q ** 0.799
    c_engine = 3112.0 * (0.043 * thrust_n / 4.44822 + 243.25 * mach + 0.969 * t4_k * 1.8 - 2228.0)
    cpi = inflation()
    develop = cpi * CIVIL_CERT * (h_eng * RATES_2012["engineering"] + c_dev_support + c_flight_test)
    tooling = cpi * h_tool * RATES_2012["tooling"]
    produce_all = cpi * HOT_STRUCTURE * (h_mfg * RATES_2012["manufacturing"] + h_qc * RATES_2012["quality"] + c_materials)
    engines_each = cpi * c_engine * n_engines
    fit_out = 8e6 + 0.15e6 * seats        # avionics and cabin per aircraft (assumed)
    out = {}
    for case, (k_dev, k_prod) in SPREAD.items():
        nonrecurring = k_dev * (develop + tooling) + ENGINE_DEV[case]
        unit = k_prod * (produce_all / q + engines_each + fit_out)
        out[case] = {"development": nonrecurring, "unit_production": unit,
                     "price": 1.15 * (unit + nonrecurring / q)}        # 15% margin (assumed)
    out["parts"] = {"airframe_development": develop, "tooling": tooling, "engine_development": ENGINE_DEV["likely"],
                    "engineering_hours": h_eng, "manufacturing_hours_per_aircraft": h_mfg / q,
                    "engines_per_aircraft": engines_each, "inflation_factor": cpi}
    return out


def flight_cost(price: float, case: str, seats: int, n_engines: int, trip_fuel: float, block_hours: float,
                range_km: float) -> dict:
    """Cost of one flight of the design mission, split into the parts of a ticket."""
    # [tutorial:cost]
    k = {"low": 0.75, "likely": 1.0, "high": 1.5}[case]
    fuel_price = src("jet_fuel_usd_per_kg")
    fuel = trip_fuel * fuel_price * {"low": 0.8, "likely": 1.0, "high": 1.3}[case] if fuel_price else None
    maintenance = k * block_hours * (12.0 * 110.0 + 600.0 + n_engines * 700.0)     # labour, parts, engines (assumed)
    crew = (block_hours + 1.0) * (1200.0 + 80.0 * (math.ceil(seats / 40.0) + 1))   # two pilots plus cabin crew (assumed)
    flights = HOURS_PER_YEAR[case] / block_hours
    aircraft = price * (CAPITAL_RECOVERY + 0.012) / flights                        # ownership plus 1.2% insurance
    other_base = (fuel or 0.0) + maintenance + crew + aircraft
    other = 0.10 * other_base + 5000.0 + 40.0 * seats                              # overhead, airport and navigation fees
    total = other_base + other
    paying = seats * LOAD_FACTOR
    # [/tutorial]
    return {"fuel": fuel, "maintenance": maintenance, "crew": crew, "aircraft": aircraft, "other": other,
            "total": total if fuel is not None else None, "ticket": total / paying if fuel is not None else None,
            "per_seat_km": total / (paying * range_km) if fuel is not None else None,
            "flights_per_year": flights, "per_flight_hour": total / block_hours if fuel is not None else None}


def cost_study(a, design, seats: int, quantities=(50, 100, 200, 300, 500)) -> dict:
    """Programme and ticket costs for one aircraft size across production quantities."""
    m = design.masses
    alt = 0.5 * (design.mission.cruise["alt_start"] + design.mission.cruise["alt_end"])
    v_max = a["cruise_mach"] * isa(alt)[3]
    thrust = design.engine.run(0.0, 0.0, 1.0)["thrust"]
    block = design.mission.total_time / 3600.0 + 0.4
    rows = []
    for q in quantities:
        pc = program_cost(m["empty"], v_max, a["cruise_mach"], thrust, a["t4_max"], int(a["n_engines"]), seats, q)
        row = {"quantity": q, "parts": pc["parts"]}
        for case in ("low", "likely", "high"):
            fc = flight_cost(pc[case]["price"], case, seats, int(a["n_engines"]), design.mission.fuel_burn, block, a["range_km"])
            row[case] = {**pc[case], **{"flight": fc}}
        rows.append(row)
    return {"seats": seats, "block_hours": block, "range_km": a["range_km"], "load_factor": LOAD_FACTOR, "by_quantity": rows,
            "fuel_price": src("jet_fuel_usd_per_kg"), "inflation": inflation()}
