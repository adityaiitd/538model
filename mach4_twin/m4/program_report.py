"""Reports and figures for the aircraft-level work: body and seats, boom and noise, cost, lessons and plan.

Each report opens with one picture and three findings, then gives the detail.
Every published figure is shown with its source link and date.
"""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from .plots import AXIS, BAND, BLUE, GRID, INK, INK2, ORANGE, RED, _style  # noqa: E402
from .program import cite, src
from .report import _n, _table

GOOD, WARN, BAD = "#0a8f24", "#b97a00", "#d22f30"
STATUS_COLOR = {"proven": GOOD, "plausible": WARN, "needs a breakthrough": BAD}


def link(key: str, label: str | None = None) -> str:
    c = cite(key)
    if not c.get("url"):
        return f"{label or key}: not found"
    return f"[{label or c.get('text') or key}]({c['url']}) ({c.get('date', '')})"


def usd(x, d=0):
    if x is None:
        return "not found"
    if abs(x) >= 1e9:
        return f"${x / 1e9:,.1f} billion"
    if abs(x) >= 1e6:
        return f"${x / 1e6:,.0f} million"
    return f"${x:,.{d}f}"


# ----------------------------------------------------------------------------- at a glance
def glance(R) -> list:
    d, a, c = R["design"], R["design"].a, R["closure"]
    b, nz, cost, growth = R["boom"], R["noise"], R["cost"], R["growth"]
    q200 = next(r for r in cost["by_quantity"] if r["quantity"] == 200)
    ticket = q200["likely"]["flight"]["ticket"]
    fare = src("fare_nyc_lon")
    limit = src("faa_boom_limit_pa")
    dp = b["cruise"]["overpressure"]
    same_engine = max([r["seats"] for r in growth if r["closed"] and r["baseline_engines_needed"] <= 4], default=None)
    tiles = [
        {"q": "Does it carry 30 or more?", "status": "yes", "chapter": "body",
         "answer": f"Yes: {a['n_pax']:.0f} seats at {d.mtow / 1e3:.0f} tonnes. Larger versions up to {same_engine} seats were sized too; each needs a new body and wing."},
        {"q": "Does the range close?", "chapter": "mission",
         "status": "yes" if c["closes_as_asked"] else "close" if c["range_design"] >= 0.9 * c["range_asked"] else "no",
         "answer": (f"Yes, it can fly the {c['range_asked']:,.0f} km asked." if c["closes_as_asked"] else
                    f"Nearly, flying Mach {a['cruise_mach']:.0f} all the way: {c['range_design']:,.0f} km of the {c['range_asked']:,.0f} km asked. "
                    + ("With a slow leg over land, the route tested needs more fuel than it carries."
                       if R["route"]["cases"]["quiet over land"] and R["route"]["cases"]["quiet over land"]["fuel"] > R["route"]["fuel_available"] else ""))},
        {"q": "Is the boom inside the limit?", "status": "no", "chapter": "boom",
         "answer": (f"No. At Mach {a['cruise_mach']:.0f} it is about {dp / limit:.0f} times the limit proposed by the US regulator, the FAA. Over land it must slow to about Mach {R['route']['quiet_mach']:.1f}."
                    if dp and limit else "Not found: the limit or the calibration is missing.")},
        {"q": "Is airport noise inside the limit?", "status": "no" if nz.get("ok") and nz["over_stage5"] > 0 else "yes", "chapter": "boom",
         "answer": (f"No. Roughly {nz['over_stage3']:.0f} to {nz['over_stage5']:.0f} decibels too loud at take-off, even with the afterburner off. It needs a different nozzle or a different kind of engine."
                    if nz.get("ok") else "Not found: the reference noise figure is missing.")},
        {"q": "What does a ticket cost?", "chapter": "cost",
         "status": ("yes" if fare and ticket <= fare / 2 else "close" if fare and ticket <= fare else "no"),
         "answer": (f"About {usd(ticket)} one way to break even on a full-range ocean flight, if 200 aircraft are sold (range {usd(q200['low']['flight']['ticket'])} to {usd(q200['high']['flight']['ticket'])}). "
                    + (f"Business class today is about {usd(fare / 2)}." if fare else ""))},
        {"q": "What is finished in 12 months?", "status": "close", "chapter": "plan",
         "answer": "Possibly a small demonstrator engine running on the ground (the nearest example took 21 months) and a reviewed design. Not a passenger aircraft."},
    ]
    return tiles


# ----------------------------------------------------------------------------- drawings
def _top_view(ax, g, x0, y0, color=INK, fill="#dfe6f2"):
    L, d, b = g["length"], g["diameter"], g["span"]
    n = 40
    xs = [L * i / n for i in range(n + 1)]
    def half(x):
        nose, tail = 3.0 * d, 4.5 * d
        if x < nose:
            return 0.5 * d * math.sqrt(max(1 - (1 - x / nose) ** 2, 0))
        if x > L - tail:
            return 0.5 * d * max((L - x) / tail, 0.02) ** 0.7
        return 0.5 * d
    apex, cr, ct = g["wing_apex"], g["root_chord"], g["tip_chord"]
    wing = [(apex, 0), (apex + cr - ct, b / 2), (apex + cr, b / 2), (apex + cr, 0)]
    for s in (1, -1):
        ax.fill([x0 + p[0] for p in wing], [y0 + s * p[1] for p in wing], color=fill, ec=color, lw=1.0, zorder=2)
        for k in range(g["n_engines"] // 2):
            yy = (0.28 + 0.24 * k) * b / 2
            xe = apex + cr - 0.75 * g["nacelle_length"]
            ax.fill([x0 + xe, x0 + xe + g["nacelle_length"], x0 + xe + g["nacelle_length"], x0 + xe],
                    [y0 + s * (yy - g["nacelle_diameter"] / 2)] * 2 + [y0 + s * (yy + g["nacelle_diameter"] / 2)] * 2,
                    color="#b9c3d6", ec=color, lw=0.8, zorder=3)
    ax.fill([x0 + x for x in xs] + [x0 + x for x in reversed(xs)], [y0 + half(x) for x in xs] + [y0 - half(x) for x in reversed(xs)],
            color="white", ec=color, lw=1.0, zorder=4)


def _side_view(ax, g, x0, y0, color=INK):
    L, d = g["length"], g["diameter"]
    n = 40
    xs = [L * i / n for i in range(n + 1)]
    def top(x):
        nose, tail = 3.0 * d, 4.5 * d
        if x < nose:
            return 0.5 * d * math.sqrt(max(1 - (1 - x / nose) ** 2, 0))
        if x > L - tail:
            return 0.5 * d
        return 0.5 * d
    def bot(x):
        nose, tail = 3.0 * d, 4.5 * d
        if x < nose:
            return -0.5 * d * math.sqrt(max(1 - (1 - x / nose) ** 2, 0))
        if x > L - tail:
            return 0.5 * d - d * max((L - x) / tail, 0.03) ** 0.8
        return -0.5 * d
    fin = [(L - 0.9 * g["fin_height"] - 2.2 * d, 0.5 * d), (L - 0.6 * d, 0.5 * d + g["fin_height"]), (L - 0.1 * d, 0.5 * d + g["fin_height"]), (L - 0.5 * d, 0.5 * d)]
    ax.fill([x0 + p[0] for p in fin], [y0 + p[1] for p in fin], color="#dfe6f2", ec=color, lw=1.0, zorder=2)
    ax.fill([x0 + x for x in xs] + [x0 + x for x in reversed(xs)], [y0 + top(x) for x in xs] + [y0 + bot(x) for x in reversed(xs)],
            color="white", ec=color, lw=1.0, zorder=3)
    apex, cr = g["wing_apex"], g["root_chord"]
    ax.plot([x0 + apex, x0 + apex + cr], [y0 - 0.32 * d, y0 - 0.38 * d], color=color, lw=2.2, zorder=4)
    xe = apex + cr - 0.75 * g["nacelle_length"]
    ax.fill([x0 + xe, x0 + xe + g["nacelle_length"], x0 + xe + g["nacelle_length"], x0 + xe],
            [y0 - 0.42 * d] * 2 + [y0 - 0.42 * d - g["nacelle_diameter"]] * 2, color="#b9c3d6", ec=color, lw=0.8, zorder=5)
    for i in range(g["rows"]):
        ax.plot(x0 + g["cabin_start"] + 2.0 + i * 0.97, y0 + 0.12 * d, marker="s", ms=1.6, color=BLUE, zorder=6)


def airframe_sheet(R, path, seats=(30, 50, 80, 120)):
    rows = [r for r in R["growth"] if r["seats"] in seats and r["closed"]]
    fig, ax = plt.subplots(figsize=(11, 2.6 * len(rows) + 1.6))
    y = 0.0
    for r in rows:
        g = r["geometry"]
        _top_view(ax, g, 0, y)
        _side_view(ax, g, 82, y)
        ax.text(0, y + g["span"] / 2 + 2.5, f"{r['seats']} seats: {r['mtow'] / 1e3:.0f} t, {g['length']:.0f} m long, {g['span']:.0f} m span, "
                f"{g['abreast']} across, {r['baseline_engines_needed']} of the 30-seat engines", fontsize=9.5, fontweight="bold")
        y -= g["span"] / 2 + 26
    refs = (("Concorde", "concorde"), ("Boom Overture", "overture"), ("Gulfstream G700", "g700"))
    x = 0.0
    for name, key in refs:
        L, b = src(f"{key}_length_m"), src(f"{key}_span_m")
        if L and b:
            ax.plot([x, x + L], [y, y], color=INK2, lw=3)
            ax.plot([x + L * 0.55, x + L * 0.55], [y - b / 2, y + b / 2], color=INK2, lw=3)
            ax.text(x, y - b / 2 - 5, f"{name}\n{L:.0f} m long, {b:.0f} m span", fontsize=8.5, color=INK2, va="top")
            x += max(L, 34) + 8
    ax.text(0, y + 22, "For scale (length and span only, from published figures):", fontsize=9, color=INK2)
    ax.plot([150, 160], [6, 6], color=INK, lw=2)
    ax.text(155, 4, "10 m", ha="center", va="top", fontsize=8.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Top and side views at one scale", loc="left", fontweight="bold")
    fig.savefig(path)
    plt.close(fig)


def boom_noise_bars(R, path):
    b, nz, a = R["boom"], R["noise"], R["design"].a
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 5.6), gridspec_kw={"hspace": 0.75})
    limit = src("faa_boom_limit_pa")
    items = [(f"This design, Mach {a['cruise_mach']:.0f}", b["cruise"]["overpressure"], RED),
             ("Concorde, Mach 2 (published)", src("concorde_boom_pa"), INK2), ("SR-71, Mach 3 (published)", src("sr71_boom_pa"), INK2),
             (f"This design, Mach {R['route']['quiet_mach']:.1f} over land", 0.0, GOOD)]
    items = [i for i in items if i[1] is not None]
    for i, (name, v, col) in enumerate(items[::-1]):
        a1.barh(i, v, height=0.5, color=col, zorder=2)
        a1.text(v + 1.5, i, f"{v:.0f} Pa" if v else "no boom reaches the ground", va="center", fontsize=9)
    a1.set_yticks(range(len(items)))
    a1.set_yticklabels([i[0] for i in items[::-1]], fontsize=9, color=INK)
    if limit:
        a1.axvline(limit, color=INK, lw=1.5)
        a1.text(limit + 1, len(items) - 0.35, f"FAA proposed limit {limit:.1f} Pa (0.11 psf), not final", fontsize=8.5, va="bottom")
    a1.set_xlabel("Peak pressure of the boom on the ground, Pa")
    a1.set_title("Sonic boom")
    a1.set_xlim(0, 115)
    _style(a1, grid="x")
    if nz.get("ok"):
        items = [("This design, afterburner off", nz["level"], RED), ("This design, afterburner on", nz["level_with_afterburner"], RED),
                 ("Concorde (certificated)", src("concorde_noise_lateral_epndb"), INK2)]
        for i, (name, v, col) in enumerate(items[::-1]):
            a2.barh(i, v - 70, left=70, height=0.5, color=col, zorder=2)
            a2.text(v + 0.5, i, f"{v:.0f} EPNdB", va="center", fontsize=9)
        a2.set_yticks(range(len(items)))
        a2.set_yticklabels([i[0] for i in items[::-1]], fontsize=9, color=INK)
        for v, txt in ((nz["stage3_lateral"], "Stage 3 limit"), (nz["stage5_guide"], "Stage 5 guide")):
            a2.axvline(v, color=INK, lw=1.5)
            a2.text(v - 0.4, len(items) - 0.35, f"{txt} {v:.0f}", fontsize=8.5, va="bottom", ha="right" if "5" in txt else "left")
        a2.set_xlim(70, 125)
    a2.set_xlabel("Take-off noise beside the runway (lateral point), EPNdB")
    a2.set_title("Airport noise")
    _style(a2, grid="x")
    fig.savefig(path)
    plt.close(fig)


def cost_ticket(R, path):
    cost = R["cost"]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    parts = (("fuel", "Fuel", "#257de0"), ("aircraft", "The aircraft itself", "#f47230"), ("maintenance", "Maintenance", "#00b894"),
             ("crew", "Crew", "#f2a600"), ("other", "Fees and overhead", "#ee7fac"))
    paying = cost["seats"] * cost["load_factor"]
    for i, row in enumerate(cost["by_quantity"]):
        left = 0.0
        for key, name, col in parts:
            v = row["likely"]["flight"][key] / paying
            ax.barh(i, v, left=left, height=0.5, color=col, edgecolor="white", linewidth=2, zorder=2)
            left += v
        lo, hi = row["low"]["flight"]["ticket"], row["high"]["flight"]["ticket"]
        ax.plot([lo, hi], [i + 0.36, i + 0.36], color=INK, lw=1.5)
        ax.text(hi + 100, i, f"${left:,.0f}  (${lo:,.0f} to ${hi:,.0f})", va="center", fontsize=9)
    ax.set_yticks(range(len(cost["by_quantity"])))
    ax.set_yticklabels([f"{r['quantity']} built" for r in cost["by_quantity"]], color=INK)
    for key, name in (("fare_nyc_lon", "Business class, New York to London"),):
        if src(key):
            ax.axvline(src(key) / 2, color=INK, lw=1.5)
            ax.text(src(key) / 2 + 60, len(cost["by_quantity"]) - 0.45, f"{name}: ${src(key) / 2:,.0f} one way", fontsize=8.5, va="bottom")
    ax.set_xlabel(f"Break-even one-way ticket, {cost['seats']} seats, {100 * cost['load_factor']:.0f}% full, USD")
    ax.set_xlim(0, max(r["high"]["flight"]["ticket"] for r in cost["by_quantity"]) * 1.45)
    ax.legend(handles=[Patch(color=c, label=n) for _, n, c in parts], loc="lower right", fontsize=8.5, ncol=1)
    ax.set_title("What a ticket has to cover (thin line: low to high range)")
    _style(ax, grid="x")
    fig.savefig(path)
    plt.close(fig)


def roadmap(R, path):
    plan = R["plan"]
    progs = [p for p in plan["programs"] if p["start"] and p["milestones"]]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10.5, 3.2 + 0.42 * len(progs) + 2.0),
                                 gridspec_kw={"height_ratios": [2.2, 0.42 * len(progs) + 0.8], "hspace": 0.5})
    gates = plan["gates"][::-1]
    for i, g in enumerate(gates):
        col = STATUS_COLOR[g["status"]]
        a1.plot([0, g["month"] / 12], [i, i], color=GRID, lw=1, zorder=1)
        a1.plot(g["month"] / 12, i, marker="o", ms=9, color=col, mec="white", mew=2, zorder=3)
        a1.text(g["month"] / 12 + 0.15, i, f"{g['id']}, month {g['month']}: {g['name']}  [{g['status']}]", fontsize=8.5, va="center", color=INK)
    for m in (6, 12):
        a1.axvline(m / 12, color=INK, lw=1)
        a1.text(m / 12, len(gates) - 0.35, f" month {m}", fontsize=8, va="bottom", ha="left" if m == 12 else "right")
    a1.set_ylim(-0.6, len(gates) + 0.2)
    a1.set_xlim(0, 13.5)
    a1.set_yticks([])
    a1.set_xlabel("Years from start")
    a1.set_title("This plan: gates, with months 6 and 12 marked")
    a1.legend(handles=[Patch(color=c, label=s_) for s_, c in STATUS_COLOR.items()], loc="lower right", fontsize=8.5)
    _style(a1, grid="x")
    for i, p in enumerate(progs[::-1]):
        end = max(m["year"] for m in p["milestones"]) - p["start"]
        a2.barh(i, end, height=0.45, color=BAND, edgecolor=AXIS, zorder=2)
        for m in p["milestones"]:
            a2.plot(m["year"] - p["start"], i, marker="|", ms=9, color=INK, zorder=3)
    a2.set_yticks(range(len(progs)))
    a2.set_yticklabels([p["name"].split(" (")[0][:28] for p in progs[::-1]], fontsize=8.5, color=INK)
    a2.set_xlim(0, 24)
    a2.set_xlabel("Years from each programme's start (ticks: dated milestones)")
    a2.set_title("How long earlier programmes took")
    _style(a2, grid="x")
    fig.savefig(path)
    plt.close(fig)


# ----------------------------------------------------------------------------- reports
def _head(title, picture, findings):
    out = [f"# {title}\n", f"![{title}](../outputs/plots/{picture})\n", "**Three findings**\n"]
    out += [f"{i}. {f}" for i, f in enumerate(findings, 1)]
    return out + [""]


def airframe_report(R) -> str:
    a, growth = R["design"].a, [r for r in R["growth"] if r["closed"]]
    base, last = growth[0], growth[-1]
    g = base["geometry"]
    same = max(r["seats"] for r in growth if r["baseline_engines_needed"] <= 4)
    L = _head(f"Airframe sizing: {base['seats']} to {last['seats']} seats at Mach {a['cruise_mach']:.0f}", "airframe_sheet.png", [
        f"**{base['seats']} seats needs a {base['mtow'] / 1e3:.0f} tonne aircraft**, {g['length']:.0f} m long with a {g['span']:.0f} m wing, two seats across. Its fuel fits with {100 * g['fuel_volume_margin']:.0f}% of tank volume to spare.",
        f"**Bigger is better per seat.** Fuel per seat-kilometre falls from {1e3 * base['fuel_per_seat_km']:.0f} g at {base['seats']} seats to {1e3 * last['fuel_per_seat_km']:.0f} g at {last['seats']}, because a longer cabin adds seats faster than it adds drag and structure.",
        f"**Every size is a new aircraft.** Each step up needs a new wing, and past 36 seats a wider body. By the take-off rule alone, three or four of the 30-seat engines could lift sizes up to {same} seats, but those versions were sized here with two larger engines and have not been flown through the model with small ones."])
    L.append("## What changes at each size\n")
    L.append(_table(["Seats", "Take-off mass, t", "Tonnes per seat", "Length, m", "Span, m", "Seats across", "30-seat engines needed", "What has to change"],
                    [[r["seats"], _n(r["mtow"] / 1e3), _n(r["mtow"] / r["seats"] / 1e3, 2), _n(r["geometry"]["length"], 1), _n(r["geometry"]["span"], 1),
                      r["geometry"]["abreast"], r["baseline_engines_needed"], "; ".join(r["changes"])] for r in growth]))
    L.append("\n\"30-seat engines needed\" keeps the rule that the aircraft must still climb with one engine failed. "
             "Two larger engines would also work; the table's masses assume two engines sized to fit.\n")
    L.append("## Detail\n")
    L.append(_table(["Seats", "Wing area, m2", "Thrust per engine, kN (two engines)", "Fuel, t", "Fuel volume needed / available, m3", "Fuel per seat-km, g", "Trip time, min"],
                    [[r["seats"], _n(r["wing_area"]), _n(r["takeoff_thrust_each"] / 1e3), _n(r["masses"]["fuel_total"] / 1e3, 1),
                      f"{r['geometry']['fuel_volume_needed']:.0f} / {r['geometry']['fuel_volume_available']:.0f}",
                      _n(1e3 * r["fuel_per_seat_km"]), _n(r["trip_time"] / 60)] for r in growth]))
    L.append("\n## Cruise speed: what each 0.2 of Mach costs\n")
    L.append(_table(["Cruise Mach", f"Payload fraction at {R['closure']['range_asked']:,.0f} km", f"Take-off mass at {a['range_km']:,.0f} km, t", "Trip time, min", "Cruise lift/drag", "Cruise specific impulse, s"],
                    [[_n(r["mach"], 1), f"{100 * r['payload_frac_at_asked_range']:.1f}%", _n(r["mtow"] / 1e3) if r.get("closed") else "does not close",
                      _n(r["trip_time"] / 60) if r.get("closed") else "", _n(r.get("cruise_ld"), 2), _n(r.get("cruise_isp"))] for r in R["mach_sweep"]]))
    L.append("\nBetween Mach 2.6 and 3.0 the aircraft's size barely changes, and each 0.2 of Mach saves about ten minutes. "
             "Below Mach 2.4 this model's turbojet becomes thirsty and the aircraft grows quickly. Treat that slow end as "
             "pessimistic: a bypass engine, which this model does not have, is the right choice there. "
             f"**Recommended cruise: Mach {a['cruise_mach']:.0f}**, the fastest allowed, since speed is what the ticket is selling.\n")
    L.append("## How well the model reproduces real aircraft\n")
    rows = []
    for r in R["aircraft_checks"]:
        if not r["ok"]:
            rows.append([r["aircraft"], "not found: " + ", ".join(r["missing"]), "", "", ""])
        else:
            rows.append([r["aircraft"], f"Mach {r['mach']:.1f}, {r['range_km']:,.0f} km", f"{100 * r['fuel_fraction_model']:.1f}%",
                         f"{100 * r['fuel_fraction_published']:.1f}%", f"{r['error_pct']:+.0f}%"])
    L.append(_table(["Aircraft", "Published mission", "Fuel as share of take-off mass, model", "Published", "Error"], rows))
    L.append("\nThe model was given each aircraft's published speed, range and payload, with engine settings of its era "
             "(pressure ratio 15.5 and dry cruise for Concorde; 8.8 and afterburning cruise for the SR-71) and this "
             "project's structure and drag assumptions. Published fuel is tank capacity, so a small positive error is expected. "
             f"Sources: {link('concorde_mtow_kg', 'Concorde')}, {link('sr71_mtow_kg', 'SR-71')}.\n")
    L.append("## Assumptions specific to the body\n")
    L.append("- Seat pitch 0.97 m, seat width 0.56 m, aisle 0.50 m; two seats across to 36 seats, three to 72, four beyond. *Assumed.*\n"
             "- Slender delta wing, aspect ratio 1.9, sized by the same wing loading at every size. *Assumed.*\n"
             "- Larger aircraft carry less fuselage surface per unit of wing than the 30-seat baseline; drag and structure are "
             "scaled by a quarter and three-tenths of that difference. *Assumed.*\n"
             "- Fuel volume is the wing box plus tanks behind and under the cabin. *Assumed proportions.*\n")
    return "\n".join(L)


def noise_report(R) -> str:
    a, b, nz, rt = R["design"].a, R["boom"], R["noise"], R["route"]
    limit, dp = src("faa_boom_limit_pa"), b["cruise"]["overpressure"]
    f1 = (f"**The boom at Mach {a['cruise_mach']:.0f} is about {dp:.0f} Pa, {dp / limit:.0f} times the FAA's proposed limit of {limit:.1f} Pa.** "
          "No shaping of the aircraft closes a gap that size. The limit is proposed, not final." if dp and limit else "**Boom: not found.** A reference figure is missing.")
    f2 = (f"**Below about Mach {b['cutoff_mach']:.2f} the boom bends away and never reaches the ground.** That is the only kind of "
          f"supersonic flight the proposal allows over land, so this design flies about Mach {rt['quiet_mach']:.1f} over land and Mach {a['cruise_mach']:.0f} over water.")
    f3 = (f"**Take-off is about {nz['over_stage5']:.0f} dB too loud, even with the afterburner off.** The jet leaves at {nz['jet_speed']:.0f} m/s; "
          f"it would need to be about {nz['jet_speed_needed']:.0f} m/s. That means mixing in about {100 * nz['extra_air_needed']:.0f}% extra air, or a bypass engine."
          if nz.get("ok") else "**Airport noise: not found.** A reference figure is missing.")
    L = _head("Noise and sonic boom against the FAA rules", "boom_noise_bars.png", [f1, f2, f3])
    L.append("## The rules, as found on 1 December 2026\n")
    L.append(_table(["Rule", "What it says", "Status", "Source"], [
        ["Overland supersonic flight, today", cite("faa_law_today")["value"], "law", link("faa_law_today", "14 CFR 91.817")],
        ["Overland supersonic flight, proposed", cite("faa_boom_limit_pa")["text"], "proposed, not final", link("faa_boom_limit_pa", "FAA proposal")],
        ["Low-boom aircraft", cite("faa_low_boom")["value"], "proposed", link("faa_low_boom", "FAA proposal")],
        ["Take-off and landing, subsonic aircraft", cite("stage3_rule")["value"] + ". " + cite("stage5_rule")["value"], "law", link("stage3_rule", "Part 36, Appendix B")],
        ["Take-off and landing, new supersonic aircraft", cite("supersonic_noise_rule")["value"], "no rule yet", link("supersonic_noise_rule", "FAA proposal")],
        ["Pending bill", cite("house_bill_noise")["value"], "passed the House, not law", link("house_bill_noise", "H.R. 3410")]]))
    L.append("\nBecause no limit exists yet for a new supersonic type, this report measures against the current subsonic "
             "standard (Stage 5), which is where the pending bill points.\n")
    L.append("## Sonic boom\n")
    cal = b["calibration"]
    L.append(f"Method: the far-field formula of Carlson's simplified method, with one shape constant fitted to Concorde's published boom "
             f"({link('concorde_boom_pa', '1.94 psf at Mach 2')}). "
             + (f"Checked against the SR-71's published boom ({link('sr71_boom_pa', '0.9 psf at Mach 3')}): the model gives "
                f"{cal['check']['model']:.0f} Pa against {cal['check']['published']:.0f} Pa, {cal['check']['error_pct']:+.0f}%. " if cal.get("check") else "")
             + f"Accuracy about +/-{b['accuracy_pct']}%. The boom is assumed unshaped. Loudness is scaled from Concorde's "
               f"{link('concorde_boom_pldb', '105 PLdB')}; NASA's low-boom X-59 targets {link('x59_pldb', '75 PLdB')}.\n")
    L.append(_table(["Cruise Mach", "Altitude, km", "Boom on the ground, Pa", "Loudness, PLdB", "Against the proposed limit"],
                    [[_n(r["mach"], 1), _n(r["alt"] / 1e3, 1), _n(r["overpressure"]) if r["reaches_ground"] else "none",
                      _n(r["pldb"]) if r["pldb"] else "", (f"{r['overpressure'] / limit:.0f} times over" if r["reaches_ground"] and limit and r["overpressure"] else "inside")]
                     for r in b["by_mach"] if round(r["mach"] * 10) % 2 == 0 or r["mach"] < 1.4]))
    L.append(f"\nThe boom-free speed depends on the weather: {link('boomless_mach', 'Boom quotes up to Mach 1.3, typically 1.1 to 1.2')}. "
             "In still, standard air this model gives Mach " + f"{b['cutoff_mach']:.2f}.\n")
    L.append("**If Mach 3 cannot meet the overland limit, the options are:** fly slower over land (used here); a shaped low-boom "
             "body, which the proposal would not accept above 0.11 psf and which is unproven at this size and speed; or "
             "overwater routes only.\n")
    L.append(f"## One real route: {rt['route']}, {rt['distance'] / 1e3:,.0f} km\n")
    rows = []
    for name, c in rt["cases"].items():
        rows.append([name.capitalize(), "cannot hold speed" if c is None else f"{c['time'] / 3600:.1f} h",
                     "" if c is None else f"{c['fuel'] / 1e3:.1f} t",
                     "" if c is None else ("fits" if c["fuel"] <= rt["fuel_available"] else f"needs {c['fuel'] / rt['fuel_available'] - 1:.0%} more fuel than the tanks hold")])
    rows.append(["Today's airliner", f"{rt['airliner_time'] / 3600:.1f} h", "", ""])
    L.append(_table(["How it is flown", "Flight time", "Trip fuel", "Fuel against this design's trip fuel"], rows))
    L.append(f"\n{rt['note']} Slowing down over land costs time and fuel, because an aircraft shaped for Mach 3 is inefficient near Mach 1. "
             "On this route the quiet version does not fit in the tanks, so a real network would favour coastal city pairs.\n")
    L.append("## Airport noise\n")
    if nz.get("ok"):
        L.append(f"Method: jet noise power scales as thrust times jet speed to the sixth power, anchored to Concorde's certificated "
                 f"lateral level ({link('concorde_noise_lateral_epndb', '112.0 EPNdB')}) and its jet speed of {nz['concorde_jet_speed']:.0f} m/s "
                 f"(derived from {link('concorde_thrust_kn', 'published thrust')} and {link('concorde_airflow_kg_s', 'airflow')}). "
                 f"Accuracy about +/-{nz['accuracy_db']} dB. Only the lateral point and only jet noise are modelled.\n")
        L.append(_table(["Case", "Level, EPNdB", "Against Stage 3 limit", "Against Stage 5 guide"], [
            ["This design, afterburner off (as flown)", _n(nz["level"]), f"{nz['over_stage3']:+.0f} dB", f"{nz['over_stage5']:+.0f} dB"],
            ["This design, afterburner on", _n(nz["level_with_afterburner"]), f"{nz['level_with_afterburner'] - nz['stage3_lateral']:+.0f} dB", f"{nz['level_with_afterburner'] - nz['stage5_guide']:+.0f} dB"],
            ["Stage 3 lateral limit at this weight", _n(nz["stage3_lateral"], 1), "", ""],
            ["Stage 5 guide (Stage 3 less a third of the 17 dB cumulative margin; assumed even split)", _n(nz["stage5_guide"], 1), "", ""]]))
        L.append(f"\nResizing the engine does not fix this: a turbojet's exhaust is fast by nature. The fix is in the engine type. "
                 f"Either a nozzle that draws in and mixes about {100 * nz['extra_air_needed']:.0f}% extra air at take-off, or a bypass "
                 "engine whose slower exhaust is quiet to begin with. Both add weight this pass has not counted. "
                 "**This is the largest open item in the design.**\n")
    L.append("Both noise margins are part of the twin's output: `m4.program.noise_study` and `m4.program.boom` take the same design object as the engine model.\n")
    return "\n".join(L)


def cost_report(R) -> str:
    cost, a, d = R["cost"], R["design"].a, R["design"]
    q = {r["quantity"]: r for r in cost["by_quantity"]}
    r200 = q[200]
    fare = src("fare_nyc_lon")
    L = _head("Cost model and business case", "cost_ticket.png", [
        f"**Development costs about {usd(r200['likely']['development'])}** (range {usd(r200['low']['development'])} to {usd(r200['high']['development'])}), most of it airframe engineering. No supersonic start-up has raised a tenth of that.",
        f"**Each aircraft sells for about {usd(r200['likely']['price'])} if 200 are built**, and {usd(q[50]['likely']['price'])} if only 50 are. Numbers built matter more than any design choice.",
        f"**A one-way ticket must be about {usd(r200['likely']['flight']['ticket'])} to break even**" + (f", against about {usd(fare / 2)} for business class on New York to London today." if fare else ".")])
    L.append("## By number built\n")
    L.append(_table(["Aircraft built", "Development, low / likely / high", "Price per aircraft, low / likely / high", "Break-even one-way ticket, low / likely / high"],
                    [[r["quantity"], " / ".join(usd(r[c]["development"]) for c in ("low", "likely", "high")),
                      " / ".join(usd(r[c]["price"]) for c in ("low", "likely", "high")),
                      " / ".join(usd(r[c]["flight"]["ticket"]) for c in ("low", "likely", "high"))] for r in cost["by_quantity"]]))
    f = r200["likely"]["flight"]
    L.append(f"\n## One flight, {cost['seats']} seats, {cost['range_km']:,.0f} km, 200 built, likely case\n")
    tot = f["total"]
    L.append(_table(["Cost", "Per flight", "Share"], [[n, usd(f[k]), f"{100 * f[k] / tot:.0f}%"] for k, n in
                    (("fuel", "Fuel"), ("aircraft", "Owning the aircraft"), ("maintenance", "Maintenance"), ("crew", "Crew"), ("other", "Fees and overhead"))]
                    + [["**Total**", usd(tot), "100%"]]))
    L.append(f"\nPer flight hour: {usd(f['per_flight_hour'])}. Per seat-kilometre: ${f['per_seat_km']:.2f}. "
             f"For comparison, a large business jet costs about {link('g700_cost_per_hour', usd(src('g700_cost_per_hour')) + ' per flight hour')}.\n")
    L.append("## Cost by aircraft size (200 built, likely case)\n")
    rows = []
    for r in R["growth"]:
        if r["closed"] and r["seats"] in (30, 50, 80, 120):
            c = next(x for x in r["cost"]["by_quantity"] if x["quantity"] == 200)["likely"]
            rows.append([r["seats"], usd(c["development"]), usd(c["price"]), usd(c["flight"]["ticket"]), f"${c['flight']['per_seat_km']:.2f}"])
    L.append(_table(["Seats", "Development", "Price per aircraft", "Break-even ticket", "Cost per seat-km"], rows))
    L.append("\n## One-page business case\n")
    fares = [(k, n) for k, n in (("fare_nyc_lon", "New York to London"), ("fare_mia_gru", "Miami to Sao Paulo"), ("fare_sea_tyo", "Seattle to Tokyo")) if src(k)]
    L.append(_table(["Route", "Business class one way today", "This aircraft, break-even one way (low to high)", "Source"],
                    [[n, usd(src(k) / 2), f"{usd(r200['low']['flight']['ticket'])} to {usd(r200['high']['flight']['ticket'])}", link(k, "fare")] for k, n in fares]))
    L.append(f"\n- **The offer:** cross an ocean in about {d.mission.total_time / 3600:.1f} hours instead of seven or eight.\n"
             f"- **The price:** break-even sits above business class and below Concorde's fare ({link('concorde_fare', '12,000 dollars return in 2003')}).\n"
             "- **What makes it work:** a larger aircraft (the table above), a long production run, and high use per aircraft.\n"
             "- **What breaks it:** a short production run. At 50 aircraft the ticket price rises by about "
             f"{100 * (q[50]['likely']['flight']['ticket'] / r200['likely']['flight']['ticket'] - 1):.0f}%.\n"
             "- **Fares are from travel sites, not airline quotes, and move week to week.** Treat them as indicative.\n")
    L.append("## Method and anchors\n")
    L.append("Development and production use the DAPCA IV cost relationships (RAND; Raymer, *Aircraft Design: A Conceptual Approach*), "
             f"converted from 2012 dollars with the consumer price index ({link('cpi_latest', 'BLS')}, factor {cost['inflation']:.2f}). "
             "**The coefficients were reproduced from memory of that source and must be checked against the book before the absolute "
             "numbers are relied on.** Added on top, all assumed: 30% for civil certification, 50% on manufacturing for hot structure, "
             "a new engine programme (1.5 / 3 / 6 billion dollars), cabin and avionics, a 15% margin. "
             f"Fuel is priced at ${cost['fuel_price']:.2f} per kg ({link('jet_fuel_usd_per_kg', 'EIA')}).\n")
    L.append("Published programme costs, for scale:\n")
    L.append(_table(["Programme", "Published figure", "Source"], [
        ["Boom Overture and its engine, company estimate", usd(src("overture_dev_cost_company")), link("overture_dev_cost_company", "The Air Current")],
        ["Boom Overture, analysts", "over $10 to $15 billion", link("overture_dev_cost_analysts", "Contrary Research")],
        ["Aerion AS2 (12-seat, Mach 1.4)", usd(src("aerion_dev_cost")), link("aerion_dev_cost", "Aviation Week")],
        ["Airbus A220 (clean-sheet small airliner)", usd(src("a220_dev_cost")), link("a220_dev_cost", "Wikipedia")],
        ["Airbus A350", usd(src("a350_dev_cost")), link("a350_dev_cost", "Wikipedia")],
        ["Pratt & Whitney geared turbofan (clean-sheet engine)", usd(src("gtf_dev_cost")), link("gtf_dev_cost", "Wikipedia")],
        ["Concorde", str(src("concorde_dev_cost")), link("concorde_dev_cost", "Wikipedia")],
        ["Boom Overture list price", usd(src("overture_price_usd")), link("overture_price_usd", "The War Zone")]]))
    L.append("\nThis model's likely development figure sits above the companies' own estimates and near the analysts' "
             "and the A350's. That is the direction history supports.\n")
    return "\n".join(L)


def lessons_report(R) -> str:
    plan = R["plan"]
    progs = plan["programs"]
    L = _head("Lessons from earlier programmes, and the roadmap", "roadmap.png", [
        f"**In 6 months:** {plan['in_6_months']} **In 12 months:** {plan['in_12_months']}",
        f"**Not in 12 months:** {plan['not_in_12_months']} {cite('xb1_timeline')['text']}. {cite('cert_time')['text']}.",
        "**Earlier programmes died of engines, money and rules, not of aerodynamics.** All three still apply here. The plan below is built around retiring them in that order."])
    L.append("## Why earlier programmes failed or ran late\n")
    head = ["Programme", "Started"] + [c.capitalize() for c in plan["causes"]] + ["Outcome"]
    rows = [[p["name"], p["start"] or ""] + ["X" if c in p["causes"] else "" for c in plan["causes"]] + [p["outcome"][:150]] for p in progs]
    rows.append(["**This design: does it still apply?**", ""] + [f"**{plan['still_applies'][c][0]}**" for c in plan["causes"]] + [""])
    L.append(_table(head, rows))
    L.append("")
    for c in plan["causes"]:
        L.append(f"- **{c.capitalize()}: {plan['still_applies'][c][0]}.** {plan['still_applies'][c][1]}")
    L.append("\n## What has changed that could make this faster\n")
    L.append(_table(["Change", "What it saves", "Evidence", "How solid", "What it does not fix"],
                    [[c["what"], c["saves"], (f"[{c['evidence']}]({c['url']}) ({c['date']})" if c.get("url") else c["evidence"]), c["real"], c["does_not_fix"]]
                     for c in plan["what_changed"]]))
    L.append("\n## Roadmap\n")
    L.append(_table(["Gate", "Month", "What is delivered", "Status", "Evidence", "Test that stops the programme"],
                    [[f"{g['id']}: {g['name']}", g["month"], g["deliver"], f"**{g['status']}**",
                      (f"[{g['evidence']}]({g['url']}) ({g['date']})" if g.get("url") else g["evidence"]) + (" " + g["caveat"] if g.get("caveat") else ""), g["kill"]] for g in plan["gates"]]))
    r200 = next(r for r in R["cost"]["by_quantity"] if r["quantity"] == 200)
    L.append(f"\nCost to the last gate, from the cost model: about {usd(r200['likely']['development'])} "
             f"(range {usd(r200['low']['development'])} to {usd(r200['high']['development'])}). "
             "The critical path is the engine: nothing passenger-sized flies until a full-size engine exists, and the quiet-take-off "
             "problem has to be solved inside it. Longest-lead items: the engine, the airport-noise rule, and launch orders.\n")
    L.append(plan["labels"] + f" For scale: {cite('concorde_time')['text']} ({link('concorde_time', 'source')}).\n")
    L.append("## The case for winning, and against\n")
    L.append(_table(["Cause", "The claim", "The strongest counter-argument", "What would settle it"],
                    [[w["cause"].capitalize(), w["claim"], w["counter"], w["settles"]] for w in plan["why_we_win"]]))
    L.append("\n## Evidence, programme by programme\n")
    for p in progs:
        L.append(f"**{p['name']}** (from {p['start']}). {p['outcome']}")
        for m in p["milestones"][:6]:
            L.append(f"- {m['date']}: [{m['what']}]({m['url']})" if m["url"] else f"- {m['date']}: {m['what']}")
        for cat, c in p["causes"].items():
            L.append(f"- Cause ({cat}): {c['why']} " + (f"[source]({c['url']}) ({c['date']})" if c["url"] else "source not found"))
        L.append("")
    return "\n".join(L)


def write_all(R, docs, plots_dir):
    airframe_sheet(R, plots_dir / "airframe_sheet.png")
    boom_noise_bars(R, plots_dir / "boom_noise_bars.png")
    cost_ticket(R, plots_dir / "cost_ticket.png")
    roadmap(R, plots_dir / "roadmap.png")
    (docs / "airframe_sizing.md").write_text(airframe_report(R))
    (docs / "noise_boom_report.md").write_text(noise_report(R))
    (docs / "cost_model.md").write_text(cost_report(R))
    (docs / "lessons_roadmap.md").write_text(lessons_report(R))
