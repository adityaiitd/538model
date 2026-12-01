# Airframe sizing: 30 to 120 seats at Mach 3

![Airframe sizing: 30 to 120 seats at Mach 3](../outputs/plots/airframe_sheet.png)

**Three findings**

1. **30 seats needs a 63 tonne aircraft**, 38 m long with a 17 m wing, two seats across. Its fuel fits with 18% of tank volume to spare.
2. **Bigger is better per seat.** Fuel per seat-kilometre falls from 142 g at 30 seats to 100 g at 120, because a longer cabin adds seats faster than it adds drag and structure.
3. **Every size is a new aircraft.** Each step up needs a new wing, and past 36 seats a wider body. By the take-off rule alone, three or four of the 30-seat engines could lift sizes up to 120 seats, but those versions were sized here with two larger engines and have not been flown through the model with small ones.

## What changes at each size

| Seats | Take-off mass, t | Tonnes per seat | Length, m | Span, m | Seats across | 30-seat engines needed | What has to change |
|---|---|---|---|---|---|---|---|
| 30 | 63 | 2.09 | 37.6 | 17.3 | 2 | 2 | none: this is the baseline |
| 40 | 84 | 2.10 | 41.1 | 20.0 | 3 | 3 | wider body (3 seats across); new, larger wing; 3 of the 30-seat engines, or 2 larger ones |
| 50 | 94 | 1.87 | 44.3 | 21.1 | 3 | 3 | wider body (3 seats across); new, larger wing; 3 of the 30-seat engines, or 2 larger ones |
| 60 | 104 | 1.74 | 47.5 | 22.3 | 3 | 3 | wider body (3 seats across); new, larger wing; 3 of the 30-seat engines, or 2 larger ones |
| 70 | 116 | 1.66 | 51.7 | 23.5 | 3 | 3 | wider body (3 seats across); new, larger wing; 3 of the 30-seat engines, or 2 larger ones |
| 80 | 141 | 1.77 | 52.4 | 25.9 | 4 | 4 | wider body (4 seats across); new, larger wing; 4 of the 30-seat engines, or 2 larger ones |
| 90 | 151 | 1.68 | 55.6 | 26.8 | 4 | 4 | wider body (4 seats across); new, larger wing; 4 of the 30-seat engines, or 2 larger ones |
| 100 | 158 | 1.58 | 57.8 | 27.4 | 4 | 4 | wider body (4 seats across); new, larger wing; 4 of the 30-seat engines, or 2 larger ones |
| 110 | 171 | 1.55 | 61.0 | 28.5 | 4 | 4 | wider body (4 seats across); new, larger wing; 4 of the 30-seat engines, or 2 larger ones |
| 120 | 179 | 1.49 | 63.2 | 29.2 | 4 | 4 | wider body (4 seats across); new, larger wing; 4 of the 30-seat engines, or 2 larger ones |

"30-seat engines needed" keeps the rule that the aircraft must still climb with one engine failed. Two larger engines would also work; the table's masses assume two engines sized to fit.

## Detail

| Seats | Wing area, m2 | Thrust per engine, kN (two engines) | Fuel, t | Fuel volume needed / available, m3 | Fuel per seat-km, g | Trip time, min |
|---|---|---|---|---|---|---|
| 30 | 157 | 127 | 33.8 | 43 / 50 | 142 | 166 |
| 40 | 210 | 170 | 45.2 | 57 / 87 | 143 | 166 |
| 50 | 234 | 189 | 50.0 | 63 / 96 | 127 | 167 |
| 60 | 261 | 211 | 55.5 | 70 / 106 | 117 | 167 |
| 70 | 290 | 234 | 61.5 | 78 / 118 | 111 | 167 |
| 80 | 354 | 285 | 75.3 | 95 / 175 | 119 | 167 |
| 90 | 379 | 306 | 80.5 | 102 / 187 | 113 | 167 |
| 100 | 395 | 319 | 83.7 | 106 / 196 | 106 | 167 |
| 110 | 428 | 345 | 90.4 | 114 / 212 | 104 | 167 |
| 120 | 448 | 362 | 94.6 | 120 / 222 | 100 | 167 |

## Cruise speed: what each 0.2 of Mach costs

| Cruise Mach | Payload fraction at 7,500 km | Take-off mass at 7,250 km, t | Trip time, min | Cruise lift/drag | Cruise specific impulse, s |
|---|---|---|---|---|---|
| 2.0 | -0.3% | 267 | 230 | 7.59 | 2,345 |
| 2.2 | 1.2% | 122 | 213 | 7.33 | 2,307 |
| 2.4 | 2.6% | 78 | 198 | 7.12 | 2,282 |
| 2.6 | 3.8% | 61 | 185 | 6.92 | 2,257 |
| 2.8 | 3.7% | 62 | 175 | 6.75 | 2,179 |
| 3.0 | 3.6% | 63 | 166 | 6.60 | 2,112 |

Between Mach 2.6 and 3.0 the aircraft's size barely changes, and each 0.2 of Mach saves about ten minutes. Below Mach 2.4 this model's turbojet becomes thirsty and the aircraft grows quickly. Treat that slow end as pessimistic: a bypass engine, which this model does not have, is the right choice there. **Recommended cruise: Mach 3**, the fastest allowed, since speed is what the ticket is selling.

## How well the model reproduces real aircraft

| Aircraft | Published mission | Fuel as share of take-off mass, model | Published | Error |
|---|---|---|---|---|
| Concorde | Mach 2.0, 7,223 km | 53.8% | 51.7% | +4% |
| SR-71A | Mach 3.2, 5,230 km | 42.6% | 46.7% | -9% |

The model was given each aircraft's published speed, range and payload, with engine settings of its era (pressure ratio 15.5 and dry cruise for Concorde; 8.8 and afterburning cruise for the SR-71) and this project's structure and drag assumptions. Published fuel is tank capacity, so a small positive error is expected. Sources: [Concorde](https://en.wikipedia.org/wiki/Concorde) (2026-11-25), [SR-71](https://en.wikipedia.org/wiki/Lockheed_SR-71_Blackbird) (2026-12-01).

## Assumptions specific to the body

- Seat pitch 0.97 m, seat width 0.56 m, aisle 0.50 m; two seats across to 36 seats, three to 72, four beyond. *Assumed.*
- Slender delta wing, aspect ratio 1.9, sized by the same wing loading at every size. *Assumed.*
- Larger aircraft carry less fuselage surface per unit of wing than the 30-seat baseline; drag and structure are scaled by a quarter and three-tenths of that difference. *Assumed.*
- Fuel volume is the wing box plus tanks behind and under the cabin. *Assumed proportions.*
