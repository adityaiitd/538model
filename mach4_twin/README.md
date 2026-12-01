# Mach 4 engine digital twin (first pass)

A fast, 0-D/1-D model of the propulsion system for a 30-seat aircraft that cruises at Mach 4, with a
digital-twin layer on top and an interactive tutorial that explains every part.

**Start with the tutorial:** open `walkthrough/index.html` in a browser. It works offline.

## Run it

```
pip install numpy matplotlib pytest
python run.py            # about one minute; rebuilds every output below
python -m pytest -q      # 37 tests, about 10 seconds
```

`python run.py --quick` skips the sensitivity study. `python run.py --range 7500 --keep-range` forces the
brief's range even though it does not close. `node walkthrough/screenshots.js` retakes the chapter screenshots
(needs Playwright).

## What it found

- **Architecture:** turbine-based combined cycle. A turbojet core inside a ram duct, sharing one variable
  inlet, one burner duct and one variable nozzle, burning JP-7 class kerosene.
- **The brief's 7,500 km does not close on kerosene.** Fuel and structure use the whole take-off mass. The
  smallest change that closes it is a 6,500 km design range, and the baseline uses that: 66.5 t take-off mass,
  35.7 t of fuel, two engines of 140 kN each at take-off. The report lists the other ways to close the gap.
- **Handover:** the ram duct opens from Mach 2.5, the core closes between Mach 3.15 and 3.4.
- **Validation:** matches textbook ideal cycles to better than 0.001% and published J58 figures within 9%.
- **Twin:** recovers an injected 3% component fault to within 0.5 points from noisy synthetic sensors.

Numbers above are from the last run; `docs/design_report.md` is the source of truth.

## Where things are

| Path | What |
|---|---|
| `walkthrough/index.html` | The interactive tutorial (generated). `artifact.html` is the same page for publishing. |
| `docs/design_report.md` | Architecture trade, sizing, performance, mission, margins, validation, top risks (generated). |
| `docs/assumptions.md` | Every assumption ranked by its effect on aircraft size, and what a second pass should add (generated). |
| `outputs/plots/` | Thrust and specific impulse, station temperatures, mode-transition map, margins along the mission, and more. |
| `outputs/data/` | Tables behind every plot, the mission time history, and a sample sensor stream. |
| `outputs/screenshots/` | One screenshot per tutorial chapter. |
| `m4/` | The model. One file per component. |
| `m4/twin/` | The digital-twin layer. |
| `tests/` | Unit and system tests. |

## The model, file by file

| File | Class or function | Role |
|---|---|---|
| `m4/assumptions.py` | `Assumptions` | Every input number, tagged given / assumed / sourced, with its uncertainty. Change inputs here. |
| `m4/gas.py` | `Gas` | Air and combustion-gas properties that vary with temperature. |
| `m4/atmosphere.py` | `isa` | Standard atmosphere. |
| `m4/inlet.py` | `Inlet` | Mixed-compression inlet: shock losses, capture, bleed, unstart margin. |
| `m4/compressor.py` | `Compressor` | Analytic compressor map and compression work. |
| `m4/burner.py` | `Burner` | Main-burner energy balance. |
| `m4/turbine.py` | `Turbine` | Expansion work and choked flow. |
| `m4/ramburner.py` | `RamBurner` | Shared afterburner / ram burner. |
| `m4/nozzle.py` | `Nozzle` | Variable convergent-divergent nozzle. |
| `m4/thermal.py` | `ThermalManagement` | Fuel as heat sink, material temperature margins. |
| `m4/engine.py` | `Engine` | Assembles the components and solves any flight condition, including the mode transition. |
| `m4/aircraft.py`, `m4/mission.py`, `m4/sizing.py` | `Aircraft`, `Mission`, `find_design` | Drag, the mission runner, and the loop that sizes aircraft and engine together. |
| `m4/architecture.py`, `m4/validation.py`, `m4/studies.py` | | Architecture and fuel trade, validation checks, sweeps and sensitivity. |
| `m4/twin/state.py` | `TwinState`, `DigitalTwin` | The engine's current condition and usage; update it from data, ask it questions. |
| `m4/twin/sensors.py` | `SENSORS` | The instrument list and noise levels. |
| `m4/twin/estimator.py` | `HealthEstimator` | Extended Kalman filter and a least-squares alternative. |
| `m4/twin/sources.py` | `SyntheticSource`, `CsvSource` | Where sensor data comes from. Swap in real test data here. |

## Using real test data

Write the data to a CSV with columns `t, mach, alt, throttle` and one column per sensor key listed in
`m4/twin/sensors.py` (see `outputs/data/sensor_stream_sample.csv`). Then:

```python
from m4.twin.sources import CsvSource
from m4.twin.state import DigitalTwin

twin = DigitalTwin(engine)                 # an m4.engine.Engine
twin.follow(CsvSource("my_test_run.csv"))
print(twin.state.worn_components(), twin.margins())
```

## Conventions

SI units throughout. Temperatures in kelvin, pressures in pascals, in code and tables. Where the physics is
simplified, the docstring at the top of the file says so.
