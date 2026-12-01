"""Architecture and fuel trade: the numbers behind the choice of engine type.

Three ways to get from a runway to Mach 4 on air-breathing engines:
  TBCC      turbine-based combined cycle: a turbojet and a ramjet sharing one inlet and nozzle
  PRECOOLED a turbojet whose inlet air is chilled by the fuel so it can keep running at Mach 4
  ATR       air turbo-ramjet: a fan driven by a turbine that runs on fuel-rich gas, not on the airstream

What can be computed at this level is computed here. The scores are judgement
and are marked as assumed.
"""
from __future__ import annotations

from .atmosphere import isa
from .engine import Engine, EngineSize
from .gas import Gas
from .mission import climb_altitude
from .sizing import payload_fraction

# name: (heating value J/kg, stoichiometric fuel/air, liquid density kg/m3, heat sink J/kg, storage)
FUELS = {
    "JP-7 class kerosene": {"lhv": 43.5e6, "stoich": 0.0676, "density": 790.0, "sink": 0.6e6,
                            "empty_penalty": 0.0, "drag_penalty": 0.0, "storage": "Ambient tanks, existing airports",
                            "sink_note": "sensible heat from 320 K to its 560 K stability limit"},
    "Liquid methane": {"lhv": 50.0e6, "stoich": 0.0582, "density": 422.0, "sink": 2.0e6,
                       "empty_penalty": 0.02, "drag_penalty": 0.04, "storage": "Cryogenic, 112 K; LNG supply exists",
                       "sink_note": "boil-off plus heating from 112 K to about 700 K"},
    "Liquid hydrogen": {"lhv": 120.0e6, "stoich": 0.0292, "density": 71.0, "sink": 11.6e6,
                        "empty_penalty": 0.08, "drag_penalty": 0.20, "storage": "Cryogenic, 20 K; no airport supply",
                        "sink_note": "boil-off plus heating from 20 K to about 800 K"},
}

# Judgement scores, 1 (poor) to 5 (good). All assumed.
CRITERIA = ("Runs at Mach 4 on a storable fuel", "Efficiency in climb", "Efficiency in cruise",
            "Flight heritage", "Mechanical simplicity", "Airport compatibility")
SCORES = {
    "TBCC (turbojet + ramjet)": (5, 4, 4, 4, 3, 5),
    "Precooled turbojet": (1, 4, 3, 1, 2, 1),
    "Air turbo-ramjet": (3, 2, 4, 1, 3, 3),
}
NOTES = {
    "TBCC (turbojet + ramjet)": "Each engine does the job it is good at. The hard part is the handover "
                                "between them. Closest flown relative: the J58 in the SR-71, to Mach 3.3.",
    "Precooled turbojet": "One engine for the whole flight, but the precooler needs far more cooling than "
                          "a storable fuel can give (see the heat-sink numbers). Works only with hydrogen.",
    "Air turbo-ramjet": "Light and compact, but its fan is driven by a separate gas generator or by heated "
                        "fuel instead of by the airstream, which costs fuel efficiency on a hydrocarbon fuel. "
                        "Ground-tested only.",
}


def trade(a, range_asked: float, range_design: float) -> dict:
    gas = Gas()
    M = a["cruise_mach"]
    T0, P0, rho0, snd = isa(a["cruise_alt_min"])
    Tt, Pt = gas.stagnation(T0, P0, M * snd)
    cool_to_limit = gas.h(Tt) - gas.h(a["cit_max"])
    eng = Engine(a, EngineSize(2.0, 150.0, 1.2))
    epr = [{"mach": mach, "epr": eng.run(mach, climb_altitude(a, mach), 1.0)["epr"]}
           for mach in (0.0, 1.0, 2.0, 3.0)]
    facts = {"Tt_cruise": Tt, "cit_max": a["cit_max"], "cool_to_limit": cool_to_limit, "core_boost": epr}

    fuels = []
    for name, f in FUELS.items():
        sink_per_kg_air = f["stoich"] * f["sink"]
        row = {"fuel": name, "lhv": f["lhv"], "density": f["density"], "storage": f["storage"],
               "sink_per_kg_fuel": f["sink"], "sink_per_kg_air": sink_per_kg_air,
               "precool_coverage": sink_per_kg_air / cool_to_limit, "sink_note": f["sink_note"],
               "empty_penalty": f["empty_penalty"], "drag_penalty": f["drag_penalty"]}
        for label, rng in (("asked", range_asked), ("design", range_design)):
            b = a.with_(fuel_lhv=f["lhv"], fuel_stoich=f["stoich"], fuel_density=f["density"], range_km=rng,
                        struct_frac=a["struct_frac"] + f["empty_penalty"],
                        drag_factor=a["drag_factor"] * (1.0 + f["drag_penalty"]))
            pf = payload_fraction(b)
            row[f"payload_frac_{label}"] = pf
            row[f"mtow_{label}"] = a.payload_kg / pf if pf > 0.005 else None
        fuels.append(row)

    # the same aircraft and range with each engine arrangement this model can represent
    variants = []
    for name, ov in (("Afterburning turbojet, quiet take-off (baseline)", {}),
                     ("Same, with afterburner at take-off", {"takeoff_afterburner": 1}),
                     ("Turbojet inside a ram duct (the Mach 4 arrangement)", {"use_bypass": 1}),
                     ("Ram duct and afterburner at take-off", {"use_bypass": 1, "takeoff_afterburner": 1})):
        variants.append({"name": name, "payload_frac": payload_fraction(a.with_(range_km=range_asked, **ov))})

    options = []
    for name, scores in SCORES.items():
        options.append({"name": name, "scores": dict(zip(CRITERIA, scores)), "total": sum(scores),
                        "note": NOTES[name]})
    needs_ram = Tt > a["cit_close_start"]
    return {"facts": facts, "fuels": fuels, "options": options, "criteria": list(CRITERIA), "variants": variants,
            "needs_ram": needs_ram,
            "choice": "TBCC (turbojet + ramjet)" if needs_ram else "Afterburning turbojet, no ram duct",
            "fuel_choice": "JP-7 class kerosene"}
