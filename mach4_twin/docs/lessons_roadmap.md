# Lessons from earlier programmes, and the roadmap

![Lessons from earlier programmes, and the roadmap](../outputs/plots/roadmap.png)

**Three findings**

1. **In 6 months:** A reviewed concept: outer shape, engine cycle, weights, boom, noise and cost, all computed and checked against real aircraft. **In 12 months:** Possibly a reduced-scale demonstrator engine running on the ground, and a first full design review of the aircraft. The nearest example of such an engine took 21 months.
2. **Not in 12 months:** A passenger aircraft. First flight of anything passenger-sized has taken every earlier programme many years, and approval to carry passengers several more. The nine-year date in this plan assumes every gate goes right, which has never happened. Boom's one-third-scale XB-1 first flew 7.4 years after it was unveiled and went supersonic 10.3 years after the company was founded. From FAA application to type certificate: Gulfstream G500 6.3 years, Bombardier CSeries 6.5 years, HondaJet 9.2 years.
3. **Earlier programmes died of engines, money and rules, not of aerodynamics.** All three still apply here. The plan below is built around retiring them in that order.

## Why earlier programmes failed or ran late

| Programme | Started | Physics | Engine supply | Money | Regulation | Market | Execution | Outcome |
|---|---|---|---|---|---|---|---|---|
| Concorde (BAC / Aerospatiale) | 1962 | X |  | X | X | X |  | Flew and entered service 13.1 years after the treaty; technical success, commercial failure (14 aircraft in airline service with two state-linked airl |
| Tupolev Tu-144 | 1963 | X | X |  |  | X | X | Flew first (two months before Concorde) but carried passengers for only seven months: 55 passenger flights (Wikipedia; NASA fact sheet says 102 passen |
| Boeing 2707 (US SST) | 1963 | X |  | X | X | X |  | Cancelled in 1971 after 7.8 years and about USD 868 million of federal spending, before any prototype flew. 122 delivery positions from 26 airlines ha |
| Aerion (SBJ, then AS2) | 2003 |  | X | X |  | X | X | Shut down 2021-05-21, about 18 years after launch, without building an aircraft, despite an USD 11.2 billion claimed backlog. |
| Spike Aerospace S-512 | 2013 |  |  | X | X |  | X | About 13 years after first announcement, no S-512 has been built or flown; every promised date (2018, 2021, 2023) was missed; company still active wit |
| Exosonic | 2019 |  |  | X |  | X |  | Wound down in November 2024 after about five years, having flown only a subscale subsonic drone. |
| Hermeus (Chimera engine, Quarterhorse) | 2018 | X |  |  |  |  | X | Active. Supersonic (Mach 1.21) about 8 years after founding; original near-Mach 5 by 2026 goal not met; fastest achieved speed is far below the Mach 5 |
| NASA X-59 (QueSST / Quesst) | 2016 |  |  | X |  |  | X | Flew 7.6 years after the build contract (about 4 years later than promised) and went supersonic 8.2 years after contract; acoustic validation and comm |
| Boom Supersonic (XB-1, Overture, Symphony) | 2014 | X | X | X | X | X | X | Active. XB-1 went supersonic 10.3 years after founding. Overture has no prototype; 2029 service judged unachievable by United; company now leads with  |
| **This design: does it still apply?** |  | **yes** | **yes** | **yes** | **partly** | **unknown** | **ours to control** |  |

- **Physics: yes.** A Mach 3 boom is far above the proposed overland limit, and the turbojet is far too loud at take-off even with its afterburner off. Both need a design answer, not an exemption.
- **Engine supply: yes.** No Mach 3 engine approved for passenger service exists. Boom lost its engine supplier in 2022 and had to start its own; its first core ran four years later.
- **Money: yes.** The cost model puts development in the tens of billions of dollars; no supersonic start-up has raised a tenth of that.
- **Regulation: partly.** Better than at any time since the US ban began, but the overland rule is only proposed and the airport-noise rule is unwritten.
- **Market: unknown.** The break-even ticket is well above business class on the routes checked. Demand at that price is unproven.
- **Execution: ours to control.** The only cause a team fully owns: scope discipline and testing early.

## What has changed that could make this faster

| Change | What it saves | Evidence | How solid | What it does not fix |
|---|---|---|---|---|
| Design and simulation software | Months of concept and preliminary design; fewer wind-tunnel entries. | This project: a validated engine, mission and twin model in days. | proven | Hardware still has to be built and tested; simulation does not certify anything. |
| 3D printing of engine and structural parts | Tooling lead time on demonstrators. | [Hermeus designed, built and ground-tested its Chimera engine in 21 months for 18 million dollars, around an existing J85 turbojet](https://www.defenseone.com/technology/2022/11/engine-tests-move-hypersonic-aircraft-closer-first-flight/379836/) (2022-11-17) | plausible | Production-rate manufacturing and certified material properties. |
| Existing engine cores for demonstrators | Years on the first running engine. | [Hermeus designed, built and ground-tested its Chimera engine in 21 months for 18 million dollars, around an existing J85 turbojet](https://www.defenseone.com/technology/2022/11/engine-tests-move-hypersonic-aircraft-closer-first-flight/379836/) (2022-11-17) | proven | No existing core is a certifiable Mach 3 civil engine. The production engine is still new. |
| The FAA's proposal to lift the overland ban | Would open US overland routes to boom-free flight at about Mach 1.1 to 1.3. | [FAA proposed on 2 July 2026 to replace the overland ban with a 0.11 psf surface overpressure limit. Not final.](https://www.govinfo.gov/content/pkg/FR-2026-07-02/pdf/2026-13440.pdf) (2026-07-02) | plausible | It is not final, it covers the United States only, it does not allow Mach 3 over land, and airport noise rules for new supersonic aircraft are unwritten. |
| Private capital for hard-tech aviation | Nothing on the calendar by itself. | [Boom has raised over 600 million dollars; developing Overture and its engine is estimated at 6 to 15 billion](https://research.contrary.com/report/boom-supersonic) (2025-02-23) | plausible | The sums raised so far are a small fraction of what an airliner programme has cost. |

## Roadmap

| Gate | Month | What is delivered | Status | Evidence | Test that stops the programme |
|---|---|---|---|---|---|
| G1: Requirements and digital twin frozen | 3 | Mission, seat count and cruise speed fixed. This model extended to a bypass engine, the kind airport noise limits call for. | **proven** | This project: the present model was built in days and matches the share of take-off mass that is fuel for Concorde and the SR-71 within 10%. | The extended twin cannot reproduce the published fuel burn of a real bypass-engine aircraft within 10%. |
| G2: Concept review | 6 | Aircraft and engine concept on paper: outer shape, engine type and size, weights, boom and noise predictions, cost, and a set of routes that work with a slow leg over land. | **proven** | This is the standard first phase of aircraft design; small teams routinely finish it in months. | No set of routes makes money when the aircraft must fly at about Mach 1.1 or slower over land. The first route tested here, Chicago to London, does not even fit in the tanks that way. |
| G3: Engine demonstrator on a test stand | 12 | An existing turbojet with this design's afterburner and nozzle at reduced scale, run on the ground. A first full design review of the aircraft. | **plausible** | [Hermeus designed, built and ground-tested its Chimera engine in 21 months for 18 million dollars, around an existing J85 turbojet](https://www.defenseone.com/technology/2022/11/engine-tests-move-hypersonic-aircraft-closer-first-flight/379836/) (2022-11-17) The nearest example took 21 months, so 12 is faster than anyone has done it. | The demonstrator misses its thrust or fuel target by more than 10%, or a rig test of the quiet nozzle misses its noise target by more than 5 decibels. |
| G4: Subscale flight demonstrator | 24 | An uncrewed aircraft flying the inlet, engine and nozzle supersonically, with boom measurements on the ground. | **needs a breakthrough** | [Hermeus built its non-flying Quarterhorse Mk 0 in six months, flew the uncrewed Mk 1 in May 2025, and reached Mach 1.21 with Mk 2.1 in 2026, about eight years after the company was founded](https://hermeus.com/article/hermeus-achieves-its-first-unmanned-supersonic-flight) (2026-05-26) Nobody has done this in two years: the two examples took about 8 and 10 years from founding. | Measured boom is more than 30% worse, or fuel burn more than 10% worse, than the twin predicts. |
| G5: Full-scale engine certified for flight test; prototype rolls out | 48 | A new Mach 3 civil engine at full size, and the first passenger-size airframe. | **needs a breakthrough** | [Boom announced its Symphony engine in December 2022. The first core fired on 21 November 2026, 3.9 years later and about a year late; no complete engine has run](https://www.aerospacetestinginternational.com/news/boom-supersonic-runs-symphony-engine-core-for-first-time.html) (2026-11-24) | Engine fuel consumption misses by more than 5%, which the range cannot absorb. |
| G6: First flight of the passenger aircraft | 66 | Prototype in the air; flight-test campaign begins. | **needs a breakthrough** | [Boom's one-third-scale XB-1 first flew 7.4 years after it was unveiled and went supersonic 10.3 years after the company was founded](https://en.wikipedia.org/wiki/Boom_XB-1) (2026-10-30) | Empty weight comes in more than 5% over, which the design cannot absorb at this range. |
| G7: Approval to carry passengers, and first passengers | 108 | The regulator's approval that the design is safe (a type certificate), including noise rules that do not exist yet, then airline service. | **needs a breakthrough** | [From FAA application to type certificate: Gulfstream G500 6.3 years, Bombardier CSeries 6.5 years, HondaJet 9.2 years](https://gd.com/Articles/2018/07/20/gulfstream-g500-earns-both-type-and-production-certificates-from-faa) (2018-07-20) Concorde took 13 years from start to service. | The final noise rules require a different engine, or overland rules stay at the proposed limit and no route network works. |

Cost to the last gate, from the cost model: about $19.9 billion (range $14.2 billion to $36.4 billion). The critical path is the engine: nothing passenger-sized flies until a full-size engine exists, and the quiet-take-off problem has to be solved inside it. Longest-lead items: the engine, the airport-noise rule, and launch orders.

Proven means others have done it in about this time. Plausible means nobody has done it this fast, but nothing known forbids it. Needs a breakthrough means faster than anything on record by a wide margin. For scale: Concorde entered service 13.1 years after the treaty that started it, with two governments paying ([source](https://en.wikipedia.org/wiki/Concorde) (2026-12-01)).

## The case for winning, and against

| Cause | The claim | The strongest counter-argument | What would settle it |
|---|---|---|---|
| Engine supply | Design the aircraft around an engine we can demonstrate in 12 months on an existing core, instead of waiting for a supplier. | A demonstrator on a borrowed core is not a certifiable engine. Boom reached the same point and still has no flight engine. | A full-size core run meeting fuel-consumption and noise targets by month 48. |
| Physics | Fly boom-free at about Mach 1.1 over land and Mach 3 over water, so the boom rule is met by how the aircraft is flown, not by an unproven quiet-boom shape. | Slow overland legs erase much of the time saving on routes that start inland, and the fast design is inefficient at Mach 1.1. On the first route tested, Chicago to London, it needs more fuel than the aircraft carries. | A route-by-route time, fuel and cost table against today's flights. Routes that are almost all ocean are the ones that work today. |
| Money | Stage the spend behind test results: each gate is funded only when the previous kill test passes. | The last two gates still cost billions, and staged programmes take longer, which is itself what kills them. | Signed launch orders with deposits before the full-scale engine is committed. |
| Regulation | Design to the stricter of the limits now proposed, and seek approval under rules as they are written. | The design does not meet those limits today, and the airport-noise rule for new supersonic aircraft does not exist; designing to a guess can mean redesigning the engine. | A published FAA noise standard, or an agreed aircraft-specific rule, before the engine design is fixed. |
| Market | Start at 30 seats, where the aircraft is smallest and cheapest to prove. The engine can carry over to larger aircraft; the body and wing cannot. | Thirty seats spreads the cost over few tickets, the break-even price assumes 200 aircraft sold, and only 20 Concordes were ever built. | The cost per seat at 30, 50 and 80 seats in this report, tested against what customers will sign for. |
| Execution | A living digital twin keeps every design decision tied to a number that is re-computed in a minute. | Tools did not sink earlier programmes; engines, money and rules did. | Whether gate dates are met. |

## Evidence, programme by programme

**Concorde (BAC / Aerospatiale)** (from 1962). Flew and entered service 13.1 years after the treaty; technical success, commercial failure (14 aircraft in airline service with two state-linked airlines); retired 2003.
- 1962-11-29: [Anglo-French treaty signed (programme start)](https://heritage.baesystems.com/page/bac-concorde)
- 1969-03-02: [First flight (Concorde 001, Toulouse)](https://heritage.baesystems.com/page/bac-concorde)
- 1969-10-01: [First supersonic flight (Concorde 001)](https://heritage.baesystems.com/page/bac-concorde)
- 1975-10-09: [French certificate of airworthiness](https://en.wikipedia.org/wiki/Concorde)
- 1975-12-05: [UK CAA certification](https://en.wikipedia.org/wiki/Concorde)
- 1976-01-21: [Entry into passenger service (British Airways and Air France)](https://en.wikipedia.org/wiki/Concorde)
- Cause (money): Development estimate rose from GBP 150-170 million (1962) to GBP 1,137 million (1978 figure); governments carried the cost. [source](https://api.parliament.uk/historic-hansard/written-answers/1978/may/08/concorde) (1978-05-08)
- Cause (regulation): Sonic boom limited flights over land; the US, India and Malaysia restricted supersonic overflight on noise grounds. [source](https://en.wikipedia.org/wiki/Concorde) (page edit date not retrieved; accessed 2026-12-01)
- Cause (market): 74 options from 16 airlines at first flight were mostly cancelled 1972-75, linked to the 1973 oil crisis and efficient wide-bodies like the 747. [source](https://en.wikipedia.org/wiki/Concorde) (page edit date not retrieved; accessed 2026-12-01)
- Cause (physics): High fuel use hurt sales, alongside high development costs and rising ticket-price competition. [source](https://en.wikipedia.org/wiki/Concorde) (page edit date not retrieved; accessed 2026-12-01)

**Tupolev Tu-144** (from 1963). Flew first (two months before Concorde) but carried passengers for only seven months: 55 passenger flights (Wikipedia; NASA fact sheet says 102 passenger flights). Cancelled 1983.
- 1963-07-26: [Development begins](https://en.wikipedia.org/wiki/Tupolev_Tu-144)
- 1968-12-31: [First flight (prototype)](https://www.nasa.gov/centers/dryden/pdf/120315main_FS-062-DFRC.pdf)
- 1969-06-05: [First supersonic flight](https://en.wikipedia.org/wiki/Tupolev_Tu-144)
- 1970-05-26: [First commercial transport to exceed Mach 2](https://en.wikipedia.org/wiki/Tupolev_Tu-144)
- 1973-06-03: [Paris Air Show crash of first production Tu-144S](https://en.wikipedia.org/wiki/Tupolev_Tu-144)
- 1975-12-26: [Cargo/mail service starts (Moscow-Alma-Ata)](https://en.wikipedia.org/wiki/Tupolev_Tu-144)
- Cause (execution): Tu-144S logged more than 226 failures in 102 flights and 181 flight hours, 80 of them in flight; two fatal accidents (1973, 1978). [source](https://en.wikipedia.org/wiki/Tupolev_Tu-144) (2026-11-21 (page last edited))
- Cause (engine supply): NK-144 afterburning turbofan burned too much fuel, limiting range to about 2,500 km; replacement RD-36-51 took long to reach acceptable efficiency and reliability. [source](https://en.wikipedia.org/wiki/Tupolev_Tu-144) (2026-11-21 (page last edited))
- Cause (physics): Range with full payload reached 5,330 km versus 6,470 km for Concorde; airframe cracking found at 70% of design load in 1976 tests. [source](https://en.wikipedia.org/wiki/Tupolev_Tu-144) (2026-11-21 (page last edited))
- Cause (market): Only one route flown about weekly; Aeroflot favoured the Il-86; high fuel prices and weak Western interest hurt the case. [source](https://en.wikipedia.org/wiki/Tupolev_Tu-144) (2026-11-21 (page last edited))

**Boeing 2707 (US SST)** (from 1963). Cancelled in 1971 after 7.8 years and about USD 868 million of federal spending, before any prototype flew. 122 delivery positions from 26 airlines had been reserved (1969).
- 1963-06-05: [Kennedy announces US SST program](https://en.wikipedia.org/wiki/Boeing_2707)
- 1967-01-01: [Boeing selected over Lockheed L-2000](https://en.wikipedia.org/wiki/Boeing_2707)
- 1968-10: [Swing-wing abandoned for fixed delta after weight and range problems](https://en.wikipedia.org/wiki/Boeing_2707)
- 1969-09: [Work on mock-up and two prototypes begins, two years behind schedule](https://en.wikipedia.org/wiki/Boeing_2707)
- 1971-03-24: [Senate takes up the SST funding question (Congressional Record: before the Senate today)](https://abacus.bates.edu/muskie-archives/ajcr/1971/SST%20Debate.html)
- 1971-03: [Senate votes 51-46 to end funding; Boeing cancels development](https://jalopnik.com/president-kennedy-s-pursuit-for-a-supersonic-airliner-w-1851264827)
- Cause (physics): Swing-wing mechanism became too heavy (titanium pivot section 4,600 lb); range fell short; redesign to fixed delta put the prototype two years behind. [source](https://en.wikipedia.org/wiki/Boeing_2707) (2026-11-25 (page last edited))
- Cause (regulation): Sonic boom opposition (1964 Oklahoma City tests drew 9,594 complaints), ozone and airport-noise concerns drove political opposition. [source](https://en.wikipedia.org/wiki/Boeing_2707) (2026-11-25 (page last edited))
- Cause (money): Senate refused another USD 134 million after USD 868 million had been spent; at least USD 500 million more was needed to fly prototypes. [source](https://abacus.bates.edu/muskie-archives/ajcr/1971/SST%20Debate.html) (1971-03-24)
- Cause (market): Doubts about commercial prospects and reliance on government money; the market to repay development costs was questioned. [source](https://jalopnik.com/president-kennedy-s-pursuit-for-a-supersonic-airliner-w-1851264827) (2024-02-19)

**Aerion (SBJ, then AS2)** (from 2003). Shut down 2021-05-21, about 18 years after launch, without building an aircraft, despite an USD 11.2 billion claimed backlog.
- 2003: [Company launched](https://www.bjtonline.com/business-jet-news/what-happened-at-aerion)
- 2004: [SBJ unveiled at NBAA](https://en.wikipedia.org/wiki/Aerion_SBJ)
- 2014-05: [AS2 announced (redesign of SBJ)](https://en.wikipedia.org/wiki/Aerion_AS2)
- 2014-09: [Airbus partnership](https://en.wikipedia.org/wiki/Aerion_AS2)
- 2015-11: [Flexjet firm order for 20 AS2 (USD 2.4 billion)](https://en.wikipedia.org/wiki/Aerion_AS2)
- 2017-12: [Lockheed Martin MoU replaces Airbus](https://en.wikipedia.org/wiki/Aerion_AS2)
- Cause (money): Company statement: it proved hugely challenging to close the scheduled, necessary large new capital requirements to start AS2 production. [source](https://www.cnbc.com/2021/05/21/aerion-supersonic-shuts-down-ending-plans-for-silent-business-jets.html) (2021-05-21)
- Cause (execution): Partner churn: Airbus (2014), Lockheed Martin (2017), Boeing (2019); Boeing and Spirit disbanded AS2 teams in June 2020. [source](https://en.wikipedia.org/wiki/Aerion_AS2) (2026-11-07 (page last edited))
- Cause (market): Pandemic hit partners and suppliers; Boeing, a 40% holder, faced 737 MAX grounding and a nearly USD 12 billion 2020 loss. [source](https://www.bjtonline.com/business-jet-news/what-happened-at-aerion) (2021-05 (day not shown))
- Cause (engine supply): About USD 1 billion had been spent on engine development by January 2020. [source](https://www.cnbc.com/2021/05/21/aerion-supersonic-shuts-down-ending-plans-for-silent-business-jets.html) (2021-05-21)

**Spike Aerospace S-512** (from 2013). About 13 years after first announcement, no S-512 has been built or flown; every promised date (2018, 2021, 2023) was missed; company still active with no schedule.
- 2013-12-27: [First dated public coverage of S-512](https://en.wikipedia.org/wiki/Spike_S-512)
- 2017-10: [Seven short flights of subsonic, subscale SX-1.2 demonstrator reported](https://www.airport-technology.com/news/newsspike-aerospace-conducts-test-flight-of-sx-12-demonstrator-aircraft-5946216)
- 2025-05: [Programme revived by founder; S-512 described as never built nor flown](https://www.ainonline.com/aviation-news/business-aviation/2025-05-15/spike-aerospace-resurfaces-supersonic-bizjet-candidate)
- 2025-08: [Company says it is continuing S-512 Diplomat studies; no dates given](https://avweb.com/aviation-news/spike-aerospace-proceeds-with-supersonic-jet/)
- never (not achieved as of 2026-12-01): [First flight of S-512](https://www.ainonline.com/aviation-news/business-aviation/2025-05-15/spike-aerospace-resurfaces-supersonic-bizjet-candidate)
- Cause (execution): Stated cause not found. AIN reports earlier plans for first flight in 2021 and deliveries in 2023 did not happen; aircraft never built. [source](https://www.ainonline.com/aviation-news/business-aviation/2025-05-15/spike-aerospace-resurfaces-supersonic-bizjet-candidate) (2025-05-15)
- Cause (money): Funding level not found in public sources; no disclosed investment round located. [source](https://www.ainonline.com/aviation-news/business-aviation/2025-05-15/spike-aerospace-resurfaces-supersonic-bizjet-candidate) (2025-05-15)
- Cause (regulation): Design aims to meet strict limits on supersonic flight over land; no stated link between regulation and the delays was found. [source](https://avweb.com/aviation-news/spike-aerospace-proceeds-with-supersonic-jet/) (2025-08-18)

**Exosonic** (from 2019). Wound down in November 2024 after about five years, having flown only a subscale subsonic drone.
- 2019: [Founded](https://techcrunch.com/?p=2912756)
- 2020-09-01 (reported): [US Air Force contract for low-boom executive transport concept (value undisclosed in source)](https://flightglobal.com/fixed-wing/exosonic-developing-low-boom-supersonic-jet-possibly-to-serve-as-air-force-one/139972.article)
- 2024-04: [Subscale, subsonic EX-3M Trident UAV demonstrator test flight](https://www.aerotime.aero/articles/supersonic-flight-startup-exosonic-closes-down-after-running-out-of-funds/amp)
- 2024-11-08: [Company announces it is winding down](https://techcrunch.com/?p=2912756)
- Cause (money): Company said that without further customer support it could not sustain the cash needs to make further advancements. [source](https://techcrunch.com/?p=2912756) (2024-11-08)
- Cause (market): Cited the valley of death between R&D and commercialization; only small Air Force SBIR grants, no larger contract. [source](https://techcrunch.com/?p=2912756) (2024-11-08)

**Hermeus (Chimera engine, Quarterhorse)** (from 2018). Active. Supersonic (Mach 1.21) about 8 years after founding; original near-Mach 5 by 2026 goal not met; fastest achieved speed is far below the Mach 5 target.
- 2018: [Company founded](https://en.wikipedia.org/wiki/Hermeus)
- 2021: [USD 60 million Air Force/venture funding for Quarterhorse flight test programme](https://www.defensenews.com/air/2025/05/27/hermeus-notches-first-flight-of-quarterhorse-high-speed-aircraft/)
- 2022-11-17 (announced): [Chimera turbojet-to-ramjet transition demonstrated on ground (Notre Dame Turbomachinery Laboratory)](https://www.defenseone.com/technology/2022/11/engine-tests-move-hypersonic-aircraft-closer-first-flight/379855/)
- 2024-01-04 (reported): [Quarterhorse Mk 0 (non-flying) ground test campaign completed](https://www.twz.com/iron-bird-rig-for-quarterhourse-hypersonic-jet-completes-tests)
- 2025-05-21: [Quarterhorse Mk 1 first flight (subsonic, Edwards AFB)](https://www.defensenews.com/air/2025/05/27/hermeus-notches-first-flight-of-quarterhorse-high-speed-aircraft/)
- 2026-03-02: [Quarterhorse Mk 2.1 first flight (subsonic, Spaceport America)](https://aiaa.org/2026/03/03/hermeus-achieves-first-flight-of-mk-2-1-supersonic-aircraft/)
- Cause (execution): First flight slipped from 2023 to summer 2024 to May 2025; Mk 2 supersonic target slipped from end-2025 to May 2026. Stated causes not found. [source](https://www.defensenews.com/air/2025/05/27/hermeus-notches-first-flight-of-quarterhorse-high-speed-aircraft/) (2025-05-27)
- Cause (physics): Mk 2 uses a precooled F100 targeting Mach 2.5; ramjet flight above Mach 3.3 with Chimera II is left to the later, unflown Mk 3. [source](https://en.wikipedia.org/wiki/Hermeus) (2026-11-22 (page last edited))

**NASA X-59 (QueSST / Quesst)** (from 2016). Flew 7.6 years after the build contract (about 4 years later than promised) and went supersonic 8.2 years after contract; acoustic validation and community overflights still ahead.
- 2018-04-03: [USD 247.5 million cost-plus-incentive-fee build contract to Lockheed Martin (sole bidder)](https://www.nasa.gov/news-release/nasa-awards-contract-to-build-quieter-supersonic-aircraft)
- 2023-10-13 (reported): [NASA delays first flight to 2024](https://aiaa.org/2023/10/13/nasa-delays-test-flights-of-x-59-to-2024/)
- 2025-10-28: [First flight (subsonic, Palmdale to Edwards)](https://news.lockheedmartin.com/2025-10-28-X-59-Soars-A-New-Era-in-Supersonic-Flight-Begins)
- 2026-06-05: [First supersonic flight (about Mach 1.1, 43,400 ft)](https://www.nasa.gov/aeronautics/x-59-first-supersonic-flight/)
- 2026-06-12: [First flight at mission conditions (Mach 1.4, 55,000 ft)](https://www.nasa.gov/blogs/quesst/2026/06/12/x-59-blog-061226/)
- not yet started as of June 2026 sources; date not found: [Community overflights](https://www.nasa.gov/aeronautics/x-59-first-supersonic-flight/)
- Cause (execution): NASA IG: delays resulted primarily from Lockheed Martin's inability to accurately define and execute near-term schedule plans. [source](https://oig.nasa.gov/docs/IG-20-015.pdf) (2020-05-06)
- Cause (money): Contract payments reached USD 518 million, more than double the USD 247.5 million budget cited in 2018. [source](https://aopa.org/news-and-media/all-news/2025/october/30/nasa-x59-makes-first-flight) (2025-10-30)

**Boom Supersonic (XB-1, Overture, Symphony)** (from 2014). Active. XB-1 went supersonic 10.3 years after founding. Overture has no prototype; 2029 service judged unachievable by United; company now leads with Superpower turbines sharing the Symphony core.
- 2014-09-26: [Company founded](https://en.wikipedia.org/wiki/Boom_Technology)
- 2016-11-15: [XB-1 design unveiled](https://en.wikipedia.org/wiki/Boom_XB-1)
- 2020-10-07: [XB-1 rollout](https://en.wikipedia.org/wiki/Boom_XB-1)
- 2022-09-08 (reported): [Rolls-Royce withdraws from Overture engine work](https://www.bloomberg.com/news/articles/2022-09-08/supersonic-flight-dealt-blow-as-rolls-royce-pulls-out-of-boom)
- 2022-12-13: [Boom announces its own Symphony engine](https://en.wikipedia.org/wiki/Boom_Overture)
- 2024-03-22: [XB-1 first flight (Mojave)](https://en.wikipedia.org/wiki/Boom_XB-1)
- Cause (engine supply): Symphony was announced after Rolls-Royce, Pratt & Whitney, GE, CFM and Safran declined to develop a new engine, citing high capital costs. [source](https://en.wikipedia.org/wiki/Boom_Overture) (page edit date not retrieved; accessed 2026-12-01)
- Cause (money): Development and certification of airliner and engine were estimated at USD 6 billion in 2019, requiring further investors. [source](https://en.wikipedia.org/wiki/Boom_Overture) (page edit date not retrieved; accessed 2026-12-01)
- Cause (market): Launch turbine customer Crusoe ended its USD 1.25 billion order in September 2026; replacement deliveries are company projections. [source](https://www.techrepublic.com/article/news-crusoe-boom-turbine-deal/) (2026-09-28)
- Cause (execution): XB-1 first flight slipped from late 2017 to March 2024 through engine change, added stability augmentation and safety upgrades. [source](https://en.wikipedia.org/wiki/Boom_XB-1) (2026-10-30 (page last edited))
- Cause (physics): XB-1 2018 delay attributed to challenging aerodynamics and an engine variant change (J85-21 to J85-15). [source](https://en.wikipedia.org/wiki/Boom_XB-1) (2026-10-30 (page last edited))
- Cause (regulation): United's CEO cited development and FAA certification hurdles when saying 2029 service will not happen. [source](https://www.aerotime.aero/articles/united-ceo-boom-overture-supersonic-jet-delay) (2026-11-02)
