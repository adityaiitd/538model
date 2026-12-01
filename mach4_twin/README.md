# Mach 3 jet digital twin (first pass)

A fast, first-order model of a 30-seat aircraft that cruises at Mach 3 and of the engine that powers it, with a
digital-twin layer on the engine, studies of the body, sonic boom, airport noise, cost and the programme plan,
and an interactive tutorial that explains every part.

**Start with the tutorial:** open `walkthrough/index.html` in a browser. It works offline.

## Run it

```
pip install numpy matplotlib pytest
python run.py            # about three minutes; rebuilds every output below
python -m pytest -q      # about 30 seconds
```

`python run.py --quick` skips the sensitivity study. `python run.py --range 7500 --keep-range` forces the
brief's range even though it does not quite close. `node walkthrough/screenshots.js` retakes the chapter
screenshots (needs Playwright).

## What it found

Numbers are from the last run; the reports in `docs/` are the source of truth.

- **Engine:** an afterburning turbojet. At Mach 3 the ram duct of the earlier Mach 4 design does not pay for
  itself, so it and the turbojet-to-ramjet handover are gone.
- **Aircraft:** 30 seats at about 63 t take-off mass. The brief's 7,500 km nearly closes; the baseline is
  7,250 km. The same engine, in threes and fours, carries a family up to 120 seats.
- **Sonic boom:** at Mach 3 about eight times the FAA's proposed overland limit (proposed July 2026, not final).
  Over land the aircraft must fly at about Mach 1.1, where the boom does not reach the ground.
- **Airport noise:** a plain turbojet is about 19 dB too loud at take-off even without afterburner. This is
  the largest open problem; it needs a quiet nozzle or a bypass engine.
- **Cost:** development about 20 billion dollars (range 14 to 36); a break-even one-way ticket of about 4,800
  dollars at 30 seats and 200 aircraft built, roughly twice business class.
- **Plan:** twelve months can put an engine demonstrator on a test stand. A certified passenger aircraft took
  every earlier programme the better part of a decade or more.

## Where things are

| Path | What |
|---|---|
| `walkthrough/index.html` | The interactive tutorial (generated). `artifact.html` is the same page for publishing. |
| `docs/design_report.md` | The engine: architecture trade, sizing, performance, mission, margins, validation, risks. |
| `docs/airframe_sizing.md` | The body at 30 to 120 seats, cruise-speed trade, checks against Concorde and the SR-71. |
| `docs/noise_boom_report.md` | Sonic boom and airport noise against the FAA rules as found, with one real route. |
| `docs/cost_model.md` | Development, production and operating cost with ranges, and a one-page business case. |
| `docs/lessons_roadmap.md` | Why earlier programmes failed, what has changed, the gated roadmap, the case for and against. |
| `docs/assumptions.md` | Every assumption ranked by its effect on aircraft size, and what a second pass should add. |
| `research/` | Published figures with their source links and dates. `curated.json` is what the model reads. |
| `outputs/plots/`, `outputs/data/`, `outputs/screenshots/` | Figures, tables, and one screenshot per tutorial chapter. |
| `m4/` | The model. One file per engine component; `program.py`, `cost.py`, `plan.py` for the aircraft-level work. |
| `m4/twin/` | The digital-twin layer. |
| `tests/` | Unit and system tests. |

## Rules the model follows

- SI units throughout. Every input is tagged given, assumed or sourced in `m4/assumptions.py`.
- Published figures are never typed into the code. They live in `research/curated.json` with a link and a
  date, and a missing figure produces "not found", not an estimate.
- Where the physics is simplified, the docstring at the top of the file says so.

## Known limits

- The engine model is a turbojet. It cannot represent the bypass engine that airport noise really calls for,
  and it is pessimistic below about Mach 2.
- The cost formulas (DAPCA IV) were reproduced from memory and must be checked against Raymer's book before
  the absolute numbers are relied on.
- Boom and noise are first-order estimates anchored to Concorde: about +/-30% and +/-5 dB.
- Land and sea distances on the example route are an approximate split.

## Using real test data in the twin

Write the data to a CSV with columns `t, mach, alt, throttle` and one column per sensor key listed in
`m4/twin/sensors.py` (see `outputs/data/sensor_stream_sample.csv`). Then:

```python
from m4.twin.sources import CsvSource
from m4.twin.state import DigitalTwin

twin = DigitalTwin(engine)                 # an m4.engine.Engine
twin.follow(CsvSource("my_test_run.csv"))
print(twin.state.worn_components(), twin.margins())
```
