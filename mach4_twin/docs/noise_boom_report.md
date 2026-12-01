# Noise and sonic boom against the FAA rules

![Noise and sonic boom against the FAA rules](../outputs/plots/boom_noise_bars.png)

**Three findings**

1. **The boom at Mach 3 is about 44 Pa, 8 times the FAA's proposed limit of 5.3 Pa.** No shaping of the aircraft closes a gap that size. The limit is proposed, not final.
2. **Below about Mach 1.15 the boom bends away and never reaches the ground.** That is the only kind of supersonic flight the proposal allows over land, so this design flies about Mach 1.1 over land and Mach 3 over water.
3. **Take-off is about 19 dB too loud, even with the afterburner off.** The jet leaves at 947 m/s; it would need to be about 461 m/s. That means mixing in about 105% extra air, or a bypass engine.

## The rules, as found on 1 December 2026

| Rule | What it says | Status | Source |
|---|---|---|---|
| Overland supersonic flight, today | Civil flight above Mach 1 over the United States is prohibited except under a special authorization for test and research | law | [14 CFR 91.817](https://www.ecfr.gov/current/title-14/section-91.817) (2026-11-27) |
| Overland supersonic flight, proposed | Proposed, not final: "sonic boom overpressure at the surface does not exceed 0.11 pound per square foot". 91 FR 40470; comments closed 2026-08-17; no final rule found by 2026-12-01 | proposed, not final | [FAA proposal](https://www.govinfo.gov/content/pkg/FR-2026-07-02/pdf/2026-13440.pdf) (2026-07-02) |
| Low-boom aircraft | The proposal "would not permit low-boom operations" above 0.11 psf; FAA expects first operations to be Mach cutoff | proposed | [FAA proposal](https://www.govinfo.gov/content/pkg/FR-2026-07-02/pdf/2026-13440.pdf) (2026-07-02) |
| Take-off and landing, subsonic aircraft | Stage 3 lateral limit: 103 EPNdB at 882,000 lb, less 2.56 per halving of weight, floor 94. Stage 5: 17 EPNdB cumulative below Stage 3 across the three points, and at least 1 dB at each | law | [Part 36, Appendix B](https://www.ecfr.gov/current/title-14/part-36/appendix-Appendix%20B%20to%20Part%2036) (2026-11-27) |
| Take-off and landing, new supersonic aircraft | No Part 36 limit exists for a new supersonic type. FAA would write an aircraft-specific rule. The supersonic noise proposal ordered for December 2026 is not published; the regulatory agenda lists February 2027. | no rule yet | [FAA proposal](https://www.govinfo.gov/content/pkg/FR-2026-07-02/pdf/2026-13440.pdf) (2026-07-02) |
| Pending bill | A bill passed by the House (not law) would hold supersonic aircraft to the latest subsonic take-off and landing limits | passed the House, not law | [H.R. 3410](https://www.govinfo.gov/content/pkg/BILLS-119hr3410eh/html/BILLS-119hr3410eh.htm) (2026-03-24) |

Because no limit exists yet for a new supersonic type, this report measures against the current subsonic standard (Stage 5), which is where the pending bill points.

## Sonic boom

Method: the far-field formula of Carlson's simplified method, with one shape constant fitted to Concorde's published boom ([1.94 psf at Mach 2](https://www.nasa.gov/wp-content/uploads/2021/09/120274main_fs-016-dfrc.pdf) (2003-11)). Checked against the SR-71's published boom ([0.9 psf at Mach 3](https://www.nasa.gov/wp-content/uploads/2021/09/120274main_fs-016-dfrc.pdf) (2003-11)): the model gives 50 Pa against 43 Pa, +16%. Accuracy about +/-30%. The boom is assumed unshaped. Loudness is scaled from Concorde's [105 PLdB](https://www.nasa.gov/centers-and-facilities/armstrong/sonic-boom-heads-for-a-thump/) (2012-05-08); NASA's low-boom X-59 targets [75 PLdB](https://ntrs.nasa.gov/citations/20220015668) (2022-10-18).

| Cruise Mach | Altitude, km | Boom on the ground, Pa | Loudness, PLdB | Against the proposed limit |
|---|---|---|---|---|
| 1.0 | 12.8 | none |  | inside |
| 1.1 | 12.8 | none |  | inside |
| 1.2 | 12.8 | 57 | 101 | 11 times over |
| 1.3 | 12.8 | 62 | 102 | 12 times over |
| 1.4 | 12.8 | 65 | 102 | 12 times over |
| 1.6 | 14.1 | 64 | 102 | 12 times over |
| 1.8 | 15.6 | 60 | 101 | 11 times over |
| 2.0 | 16.9 | 57 | 101 | 11 times over |
| 2.2 | 18.1 | 54 | 100 | 10 times over |
| 2.4 | 19.2 | 51 | 100 | 10 times over |
| 2.6 | 20.3 | 49 | 99 | 9 times over |
| 2.8 | 21.2 | 47 | 99 | 9 times over |
| 3.0 | 22.1 | 45 | 99 | 8 times over |

The boom-free speed depends on the weather: [Boom quotes up to Mach 1.3, typically 1.1 to 1.2](https://boomsupersonic.com/boomless-cruise) (2026-12-01). In still, standard air this model gives Mach 1.15.

**If Mach 3 cannot meet the overland limit, the options are:** fly slower over land (used here); a shaped low-boom body, which the proposal would not accept above 0.11 psf and which is unproven at this size and speed; or overwater routes only.

## One real route: Chicago to London, 6,350 km

| How it is flown | Flight time | Trip fuel | Fuel against this design's trip fuel |
|---|---|---|---|
| Fast everywhere | 2.3 h | 29.5 t | fits |
| Quiet over land | 3.9 h | 36.3 t | needs 17% more fuel than the tanks hold |
| Subsonic over land | 4.4 h | 33.3 t | needs 8% more fuel than the tanks hold |
| Today's airliner | 7.4 h |  |  |

Land and sea distances are an approximate split of the great-circle route (assumed). Slowing down over land costs time and fuel, because an aircraft shaped for Mach 3 is inefficient near Mach 1. On this route the quiet version does not fit in the tanks, so a real network would favour coastal city pairs.

## Airport noise

Method: jet noise power scales as thrust times jet speed to the sixth power, anchored to Concorde's certificated lateral level ([112.0 EPNdB](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_36-1H.pdf) (2001-11-15)) and its jet speed of 910 m/s (derived from [published thrust](https://en.wikipedia.org/wiki/Rolls-Royce/Snecma_Olympus_593) (2026-10-22) and [airflow](https://en.wikipedia.org/wiki/Rolls-Royce/Snecma_Olympus_593) (2026-10-22)). Accuracy about +/-5 dB. Only the lateral point and only jet noise are modelled.

| Case | Level, EPNdB | Against Stage 3 limit | Against Stage 5 guide |
|---|---|---|---|
| This design, afterburner off (as flown) | 109 | +13 dB | +19 dB |
| This design, afterburner on | 117 | +20 dB | +26 dB |
| Stage 3 lateral limit at this weight | 96.2 |  |  |
| Stage 5 guide (Stage 3 less a third of the 17 dB cumulative margin; assumed even split) | 90.5 |  |  |

Resizing the engine does not fix this: a turbojet's exhaust is fast by nature. The fix is in the engine type. Either a nozzle that draws in and mixes about 105% extra air at take-off, or a bypass engine whose slower exhaust is quiet to begin with. Both add weight this pass has not counted. **This is the largest open item in the design.**

Both noise margins are part of the twin's output: `m4.program.noise_study` and `m4.program.boom` take the same design object as the engine model.
