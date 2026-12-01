# Cost model and business case

![Cost model and business case](../outputs/plots/cost_ticket.png)

**Three findings**

1. **Development costs about $19.9 billion** (range $14.2 billion to $36.4 billion), most of it airframe engineering. No supersonic start-up has raised a tenth of that.
2. **Each aircraft sells for about $302 million if 200 are built**, and $648 million if only 50 are. Numbers built matter more than any design choice.
3. **A one-way ticket must be about $4,834 to break even**, against about $2,370 for business class on New York to London today.

## By number built

| Aircraft built | Development, low / likely / high | Price per aircraft, low / likely / high | Break-even one-way ticket, low / likely / high |
|---|---|---|---|
| 50 | $11.8 billion / $16.7 billion / $30.7 billion | $495 million / $648 million / $1.1 billion | $5,009 / $6,836 / $12,333 |
| 100 | $12.9 billion / $18.2 billion / $33.4 billion | $337 million / $431 million / $683 million | $4,222 / $5,577 / $9,336 |
| 200 | $14.2 billion / $19.9 billion / $36.4 billion | $241 million / $302 million / $463 million | $3,749 / $4,834 / $7,603 |
| 300 | $15.0 billion / $21.0 billion / $38.4 billion | $204 million / $252 million / $379 million | $3,561 / $4,544 / $6,939 |
| 500 | $16.1 billion / $22.5 billion / $41.1 billion | $168 million / $206 million / $303 million | $3,385 / $4,275 / $6,335 |

## One flight, 30 seats, 7,250 km, 200 built, likely case

| Cost | Per flight | Share |
|---|---|---|
| Fuel | $41,182 | 38% |
| Owning the aircraft | $35,848 | 33% |
| Maintenance | $10,539 | 10% |
| Crew | $5,677 | 5% |
| Fees and overhead | $15,525 | 14% |
| **Total** | $108,770 | 100% |

Per flight hour: $34,266. Per seat-kilometre: $0.67. For comparison, a large business jet costs about [$8,260 per flight hour](https://www.guardianjet.com/jet-aircraft-online-tools/compare-jet-aircraft) (2026).

## Cost by aircraft size (200 built, likely case)

| Seats | Development | Price per aircraft | Break-even ticket | Cost per seat-km |
|---|---|---|---|---|
| 30 | $19.9 billion | $302 million | $4,834 | $0.67 |
| 50 | $25.6 billion | $404 million | $3,868 | $0.53 |
| 80 | $33.7 billion | $551 million | $3,325 | $0.46 |
| 120 | $39.3 billion | $661 million | $2,686 | $0.37 |

## One-page business case

| Route | Business class one way today | This aircraft, break-even one way (low to high) | Source |
|---|---|---|---|
| New York to London | $2,370 | $3,749 to $7,603 | [fare](https://www.fondtravels.com/blog/travel-tips/how-much-is-business-class-to-london) (2026-11-06) |
| Miami to Sao Paulo | $1,700 | $3,749 to $7,603 | [fare](https://www.businessclasssignal.com/routes/mia-to-gru) (2026-11) |
| Seattle to Tokyo | $1,980 | $3,749 to $7,603 | [fare](https://www.kayak.com/flight-routes/Business-Class-Seattle-Tacoma-Intl-SEA/Tokyo-TYO) (2026-12-01) |

- **The offer:** cross an ocean in about 2.8 hours instead of seven or eight.
- **The price:** break-even sits above business class and below Concorde's fare ([12,000 dollars return in 2003](https://en.wikipedia.org/wiki/Boom_Overture) (2026-11-19)).
- **What makes it work:** a larger aircraft (the table above), a long production run, and high use per aircraft.
- **What breaks it:** a short production run. At 50 aircraft the ticket price rises by about 41%.
- **Fares are from travel sites, not airline quotes, and move week to week.** Treat them as indicative.

## Method and anchors

Development and production use the DAPCA IV cost relationships (RAND; Raymer, *Aircraft Design: A Conceptual Approach*), converted from 2012 dollars with the consumer price index ([BLS](https://www.bls.gov/news.release/archives/cpi_11102026.htm) (2026-11-10), factor 1.47). **The coefficients were reproduced from memory of that source and must be checked against the book before the absolute numbers are relied on.** Added on top, all assumed: 30% for civil certification, 50% on manufacturing for hot structure, a new engine programme (1.5 / 3 / 6 billion dollars), cabin and avionics, a 15% margin. Fuel is priced at $1.33 per kg ([EIA](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=EER_EPJK_PF4_RGC_DPG&f=W) (2026-11-25)).

Published programme costs, for scale:

| Programme | Published figure | Source |
|---|---|---|
| Boom Overture and its engine, company estimate | $8.0 billion | [The Air Current](https://theaircurrent.com/aircraft-development/united-airlines-boom-supersonic-overture/) (2021-06-03) |
| Boom Overture, analysts | over $10 to $15 billion | [Contrary Research](https://research.contrary.com/report/boom-supersonic) (2025-02-23) |
| Aerion AS2 (12-seat, Mach 1.4) | $4.0 billion | [Aviation Week](https://aviationweek.com/business-aviation/aerion-as2-5-billion-supersonic-bet) (2020-11-16) |
| Airbus A220 (clean-sheet small airliner) | $7.0 billion | [Wikipedia](https://en.wikipedia.org/wiki/Airbus_A220) (2026-12-01) |
| Airbus A350 | $15.0 billion | [Wikipedia](https://en.wikipedia.org/wiki/Airbus_A350) (2026-12-01) |
| Pratt & Whitney geared turbofan (clean-sheet engine) | $10.0 billion | [Wikipedia](https://en.wikipedia.org/wiki/Pratt_%26_Whitney_PW1000G) (2026-12-01) |
| Concorde | 1.5 to 2.1 billion GBP at 1976 prices | [Wikipedia](https://en.wikipedia.org/wiki/Concorde) (2026-11-25) |
| Boom Overture list price | $200 million | [The War Zone](https://www.twz.com/36952/boom-rolls-out-its-xb-1-baby-boom-supersonic-demonstrator) (2020-10-07) |

This model's likely development figure sits above the companies' own estimates and near the analysts' and the A350's. That is the direction history supports.
