"""Static plots (PNG). One measure per axis, thin marks, quiet grid."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
SERIES = (BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED)
INK, INK2, GRID, AXIS, BAND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f4f4f4"
SEQ = LinearSegmentedColormap.from_list("blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 150, "savefig.bbox": "tight",
    "legend.frameon": False, "lines.linewidth": 2.0, "lines.solid_capstyle": "round",
})


def _style(ax, grid="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis=grid, color=GRID, linewidth=1.0)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def _mode_bands(ax, sweep, label=True):
    """Shade alternate operating modes along a Mach axis and name them."""
    spans, start, mode = [], sweep[0]["mach"], sweep[0]["mode"]
    for r in sweep[1:]:
        if r["mode"] != mode:
            spans.append((start, r["mach"], mode))
            start, mode = r["mach"], r["mode"]
    spans.append((start, sweep[-1]["mach"], mode))
    for i, (a, b, m) in enumerate(spans):
        if i % 2 == 1:
            ax.axvspan(a, b, color=BAND, zorder=0)
        if label:
            name = {"afterburning turbojet": "Turbojet + afterburner"}.get(m, m.capitalize())
            ax.text(0.5 * (a + b), 1.02, name, transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                    fontsize=8.5, color=INK2)
    return spans


def _phase_bands(ax, hist, label=False):
    spans, start, ph = [], hist[0]["t"] / 60, hist[0]["phase"]
    for r in hist[1:]:
        if r["phase"] != ph:
            spans.append((start, r["t"] / 60, ph))
            start, ph = r["t"] / 60, r["phase"]
    spans.append((start, hist[-1]["t"] / 60, ph))
    for i, (a, b, p) in enumerate(spans):
        if p == "cruise":
            ax.axvspan(a, b, color=BAND, zorder=0)
        if label and b - a > 5:
            ax.text(0.5 * (a + b), 1.02, p.capitalize(), transform=ax.get_xaxis_transform(), ha="center",
                    va="bottom", fontsize=8.5, color=INK2)


def _end_label(ax, x, y, text, dy=0.0):
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points", va="center", fontsize=8.5, color=INK)


def thrust_isp(sweep, path):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.6, 6.4), sharex=True, gridspec_kw={"hspace": 0.16})
    M = [r["mach"] for r in sweep]
    _mode_bands(a1, sweep)
    _mode_bands(a2, sweep, label=False)
    a1.plot(M, [r["thrust"] / 1e3 for r in sweep], color=BLUE, label="Full power")
    md = [r["mach"] for r in sweep if r["thrust_dry"] is not None]
    a1.plot(md, [r["thrust_dry"] / 1e3 for r in sweep if r["thrust_dry"] is not None], color=ORANGE,
            label="No afterburner")
    mq = [r["mach"] for r in sweep if r["drag_per_engine"] is not None]
    a1.plot(mq, [r["drag_per_engine"] / 1e3 for r in sweep if r["drag_per_engine"] is not None], color=AQUA,
            label="Thrust needed for level flight")
    a1.set_ylabel("Net thrust per engine, kN")
    a1.set_ylim(0, None)
    a1.set_title("Thrust along the climb path", pad=18)
    a1.legend(loc="upper right", fontsize=8.5)
    a2.plot(M, [r["isp"] for r in sweep], color=BLUE, label="Full power")
    a2.plot(md, [r["isp_dry"] for r in sweep if r["isp_dry"] is not None], color=ORANGE, label="No afterburner")
    a2.set_ylabel("Specific impulse, s")
    a2.set_xlabel("Flight Mach number")
    a2.set_ylim(0, None)
    a2.set_title("Fuel efficiency (thrust per unit of fuel burned per second)")
    a2.legend(loc="upper right", fontsize=8.5)
    for ax in (a1, a2):
        _style(ax)
        ax.set_xlim(0, 4)
    fig.savefig(path)
    plt.close(fig)


def station_temps(sweep, a, path):
    fig, ax = plt.subplots(figsize=(8.8, 5.4))
    _mode_bands(ax, sweep)
    series = (("Tt7", "Ram-burner exit (7)"), ("Tt4", "Turbine inlet (4)"), ("Tt5", "Turbine exit (5)"),
              ("Tt6", "Ram-burner entry (6)"), ("Tt3", "Compressor exit (3)"), ("Tt2", "Engine face (2)"))
    for (key, name), color in zip(series, SERIES):
        pts = [(r["mach"], r[key]) for r in sweep if r[key] is not None]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, label=name)
    for key, name in (("t4_max", "Turbine inlet limit"), ("t3_max", "Compressor exit limit"),
                      ("cit_max", "Engine-face limit (core running)")):
        ax.axhline(a[key], color=AXIS, linewidth=1.0)
        ax.text(0.04, a[key] + 14, f"{name} {a[key]:.0f} K", fontsize=8, color=INK2)
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 2300)
    ax.set_xlabel("Flight Mach number")
    ax.set_ylabel("Total temperature, K")
    ax.set_title("Gas temperature at each station, full power along the climb path", pad=18)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8.5)
    _style(ax)
    fig.savefig(path)
    plt.close(fig)


def mode_map(sweep, a, path):
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(8.6, 8.2), sharex=True, gridspec_kw={"hspace": 0.2})
    M = [r["mach"] for r in sweep]
    _mode_bands(a1, sweep)
    core = [r["m_core"] for r in sweep]
    byp = [r["m_bypass"] for r in sweep]
    dump = [r["m_dump"] for r in sweep]
    top1 = [c + b for c, b in zip(core, byp)]
    top2 = [t + d for t, d in zip(top1, dump)]
    a1.fill_between(M, 0, core, color=BLUE, alpha=0.75, linewidth=0, label="Through the turbojet core")
    a1.fill_between(M, core, top1, color=ORANGE, alpha=0.75, linewidth=0, label="Through the ram duct")
    a1.fill_between(M, top1, top2, color=AXIS, alpha=0.8, linewidth=0, label="Caught by the inlet, dumped overboard")
    a1.plot(M, core, color="white", linewidth=1.5)
    a1.plot(M, top1, color="white", linewidth=1.5)
    a1.set_ylabel("Airflow per engine, kg/s")
    a1.set_title("Where the air goes", pad=18)
    handles, labels = a1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=3, fontsize=8.5)
    fig.subplots_adjust(bottom=0.11)
    _mode_bands(a2, sweep, label=False)
    a2.plot(M, [100 * r["door_bypass"] for r in sweep], color=ORANGE, label="Ram-duct doors")
    a2.plot(M, [100 * r["door_core"] for r in sweep], color=BLUE, label="Core doors")
    a2.set_ylabel("Door opening, %")
    a2.set_title("Door positions")
    a2.legend(loc="center left", fontsize=8.5)
    _mode_bands(a3, sweep, label=False)
    pts = [(r["mach"], r["epr"]) for r in sweep if r["epr"] is not None]
    a3.plot([p[0] for p in pts], [p[1] for p in pts], color=BLUE)
    for key, txt in (("epr_door_closed", "ram-duct doors start to open"), ("epr_door_open", "doors fully open")):
        a3.axhline(a[key], color=AXIS, linewidth=1.0)
        a3.text(0.05, a[key] + 0.06, f"{a[key]:.1f}: {txt}", fontsize=8, color=INK2)
    a3.set_ylabel("Pressure out / pressure in")
    a3.set_xlabel("Flight Mach number")
    a3.set_title("Pressure boost from the turbojet core")
    a3.set_ylim(0, 4.2)
    for ax in (a1, a2, a3):
        _style(ax)
        ax.set_xlim(0, 4)
    fig.savefig(path)
    plt.close(fig)


def margins(hist, path):
    panels = (("margin_t4", "Turbine inlet temperature, K below limit"),
              ("margin_cit", "Engine-face temperature, K below limit"),
              ("margin_surge", "Compressor surge margin, %"),
              ("margin_unstart", "Inlet unstart margin, % back-pressure"),
              ("margin_material", "Hottest part, K below its material limit"),
              ("margin_fuel", "Fuel temperature, K below its limit"))
    fig, axes = plt.subplots(3, 2, figsize=(10.2, 8.4), sharex=True, gridspec_kw={"hspace": 0.32, "wspace": 0.22})
    for ax, (key, title) in zip(axes.flat, panels):
        _phase_bands(ax, hist)
        pts = [(r["t"] / 60, r[key]) for r in hist if r[key] is not None]
        # break the line where the quantity stops existing (core shut down, inlet not started)
        seg_x, seg_y, last = [], [], None
        for r in hist:
            if r[key] is None:
                if seg_x:
                    ax.plot(seg_x, seg_y, color=BLUE)
                seg_x, seg_y = [], []
            else:
                seg_x.append(r["t"] / 60)
                seg_y.append(max(r[key], -300.0))
        if seg_x:
            ax.plot(seg_x, seg_y, color=BLUE)
        ax.axhline(0, color=INK, linewidth=1.0)
        lo = min(p[1] for p in pts)
        tmin = min(pts, key=lambda p: p[1])
        ax.set_title(title, fontsize=9.5)
        text = f"lowest {max(lo, -300) + 0.0:.1f}" if abs(lo) < 10 else f"lowest {max(lo, -300):.0f}"
        ax.text(0.98, 0.94, text + (" or less" if lo < -300 else ""), transform=ax.transAxes, ha="right",
                va="top", fontsize=8.5, color=INK2)
        if key in ("margin_unstart", "margin_surge"):
            ax.set_ylim(0, None)
        _style(ax)
    for ax in axes[-1]:
        ax.set_xlabel("Time from brake release, minutes")
    fig.suptitle("Operating margins along the mission. Zero line = limit; shaded = cruise; gaps = not applicable",
                 x=0.125, ha="left", fontweight="bold",
                 fontsize=11, y=0.955)
    fig.savefig(path)
    plt.close(fig)


def mission_profile(hist, path):
    fig, axes = plt.subplots(4, 1, figsize=(8.6, 9.0), sharex=True, gridspec_kw={"hspace": 0.26})
    t = [r["t"] / 60 for r in hist]
    for i, ax in enumerate(axes):
        _phase_bands(ax, hist, label=(i == 0))
    axes[0].plot(t, [r["alt"] / 1e3 for r in hist], color=BLUE)
    axes[0].set_title("Altitude, km", pad=18)
    axes[1].plot(t, [r["mach"] for r in hist], color=BLUE)
    axes[1].set_title("Mach number")
    axes[2].plot(t, [r["thrust_total"] / 1e3 for r in hist], color=BLUE, label="Thrust, both engines")
    axes[2].plot(t, [r["drag"] / 1e3 for r in hist], color=ORANGE, label="Drag")
    axes[2].set_title("Thrust and drag, kN")
    axes[2].legend(loc="upper right", fontsize=8.5)
    axes[3].plot(t, [r["mass"] / 1e3 for r in hist], color=BLUE)
    axes[3].set_title("Aircraft mass, tonnes")
    axes[3].set_xlabel("Time from brake release, minutes")
    for ax in axes:
        _style(ax)
        ax.set_ylim(0, None)
    fig.savefig(path)
    plt.close(fig)


def tornado(sens, path, top=16):
    import textwrap
    from matplotlib.patches import Patch
    rows = [r for r in sens if r["impact"] > 0.05][:top][::-1]
    fig, ax = plt.subplots(figsize=(9.4, 0.46 * len(rows) + 1.6))
    cap = 120.0
    for i, r in enumerate(rows):
        worse = cap if not r["worse_closed"] else min(r["worse_mtow_pct"], cap)
        better = r["better_mtow_pct"] if r["better_mtow_pct"] is not None else 0.0
        ax.barh(i, worse, height=0.5, color=RED, zorder=2)
        txt = "does not close" if not r["worse_closed"] else (f"+{r['worse_mtow_pct']:.0f}%" if r["worse_mtow_pct"] <= cap
                                                             else f"+{r['worse_mtow_pct']:.0f}% (off scale)")
        if better >= 0.5:      # both directions make the aircraft heavier: the baseline is near the best value
            txt += f"  (other direction +{better:.0f}%)"
        elif better < -0.5:
            ax.barh(i, better, height=0.5, color=BLUE, zorder=2)
            ax.text(better - 2, i, f"{better:.0f}%", va="center", ha="right", fontsize=8.5, color=INK)
        ax.text(worse + 2, i, txt, va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["\n".join(textwrap.wrap(r["label"], 34)) for r in rows], fontsize=8.5, color=INK)
    ax.axvline(0, color=INK, linewidth=1.0)
    ax.set_xlim(-75, cap + 60)
    ax.set_xlabel("Change in take-off mass, %")
    ax.set_title("How much the aircraft grows when each assumption moves by its uncertainty", pad=24)
    ax.legend(handles=[Patch(color=RED, label="Unfavourable direction"), Patch(color=BLUE, label="Favourable direction")],
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=8.5)
    _style(ax, grid="x")
    fig.savefig(path)
    plt.close(fig)


def twin_tracking(mt, labels, path):
    keys = [k for k in mt["faults"]]
    fig, axes = plt.subplots(len(keys), 1, figsize=(8.6, 2.5 * len(keys) + 0.6), sharex=True,
                             gridspec_kw={"hspace": 0.3})
    t = [x / 60 for x in mt["t"]]
    for ax, k in zip(axes, keys):
        est, sg, tr = mt["estimate"][k], mt["sigma"][k], mt["truth"][k]
        band = [min(s, 1.5) for s in sg]
        ax.fill_between(t, [e - 2 * s for e, s in zip(est, band)], [e + 2 * s for e, s in zip(est, band)],
                        color=BLUE, alpha=0.12, linewidth=0, label="Twin's uncertainty (2 sigma)")
        ax.plot(t, tr, color=INK2, linewidth=1.5, label="True condition (hidden from the twin)")
        ax.plot(t, est, color=BLUE, label="Twin's estimate")
        ax.axhline(0, color=AXIS, linewidth=1.0)
        ax.set_title(f"{labels[k]}, % change from new")
        ax.set_ylim(-4.5, 2.0)
        _style(ax)
    axes[0].legend(loc="lower left", fontsize=8.5, ncol=3, bbox_to_anchor=(0.0, 1.14))
    axes[-1].set_xlabel("Time from brake release, minutes")
    fig.savefig(path)
    plt.close(fig)


def envelope_map(env, sweep, path):
    import numpy as np
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    z = np.array([[np.nan if v is None else v / 1e3 for v in row] for row in env["thrust"]])
    mesh = ax.pcolormesh(env["mach"], [h / 1e3 for h in env["alt"]], z, cmap=SEQ, shading="nearest")
    ax.plot([r["mach"] for r in sweep], [r["alt"] / 1e3 for r in sweep], color=INK, linewidth=1.5)
    ax.annotate("Climb path", (2.6, 18.7), xytext=(1.55, 23.5), fontsize=9, color=INK,
                arrowprops={"arrowstyle": "-", "color": INK2, "linewidth": 1.0})
    cb = fig.colorbar(mesh, ax=ax, pad=0.02)
    cb.set_label("Net thrust per engine at full power, kN")
    cb.outline.set_visible(False)
    ax.set_xlabel("Flight Mach number")
    ax.set_ylabel("Altitude, km")
    ax.set_title("Thrust across the flight envelope (blank = outside the flyable corridor)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    fig.savefig(path)
    plt.close(fig)


def range_cliff(rt, design_range, asked, path):
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    pts = [(r["range_km"], r["mtow"] / 1e3) for r in rt if r["mtow"]]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=BLUE, marker="o", markersize=5,
            markeredgecolor="white", markeredgewidth=1.5)
    d = next(p for p in pts if abs(p[0] - design_range) < 1)
    ax.annotate(f"Baseline: {d[0]:,.0f} km, {d[1]:.0f} t", d, xytext=(-150, 26), textcoords="offset points",
                fontsize=9, arrowprops={"arrowstyle": "-", "color": INK2, "linewidth": 1.0})
    ax.axvline(asked, color=AXIS, linewidth=1.0)
    ax.text(asked - 30, 0.94, f"Brief: {asked:,.0f} km\n(does not close)", transform=ax.get_xaxis_transform(),
            ha="right", va="top", fontsize=8.5, color=INK2)
    ax.set_xlabel("Design range, km")
    ax.set_ylabel("Take-off mass, tonnes")
    ax.set_ylim(0, 360)
    ax.set_xlim(4400, asked + 150)
    ax.set_title("Take-off mass climbs steeply as range approaches the limit of kerosene")
    _style(ax)
    fig.savefig(path)
    plt.close(fig)
