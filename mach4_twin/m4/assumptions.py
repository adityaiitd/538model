"""Every input number in the model lives here, tagged with where it came from.

kind:
  given    - stated in the brief
  assumed  - an engineering judgement made for this first pass
  sourced  - taken from a published reference (named in the note)
Numbers the model computes are "derived" and are tagged that way in the reports.

`unc` is the plausible uncertainty of the value (same unit as the value). The
sensitivity study moves each parameter by its `unc` in the unfavourable
direction (`bad` = +1 or -1) and measures how much the aircraft grows.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Param:
    key: str
    value: float
    unit: str
    kind: str
    note: str
    unc: float = 0.0   # plausible uncertainty, absolute
    bad: int = 0       # +1: larger is worse, -1: smaller is worse, 0: not in the sensitivity study
    label: str = ""


_P = Param
DEFAULTS = [
    # ---- mission (from the brief) ---------------------------------------------------
    _P("n_pax", 30, "-", "given", "Passengers"),
    _P("pax_mass", 100.0, "kg", "assumed", "Per passenger including baggage", 10.0, +1, "Passenger + bag mass"),
    _P("range_km", 7500.0, "km", "given", "Design range, brake release to touchdown"),
    _P("cruise_mach", 3.0, "-", "given", "Cruise Mach number (the brief: up to Mach 3)"),
    _P("cruise_alt_auto", 1, "-", "assumed",
       "1: cruise band starts where the climb path arrives and extends 3.5 km up (best lift/drag as fuel burns off)"),
    _P("cruise_alt_min", 24000.0, "m", "given", "Bottom of the cruise band (used only when cruise_alt_auto is 0)"),
    _P("cruise_alt_max", 27000.0, "m", "given", "Top of the cruise band (used only when cruise_alt_auto is 0)"),
    _P("n_engines", 2, "-", "given", "Engine count"),
    _P("reserve_frac", 0.08, "-", "assumed", "Reserve fuel as a fraction of trip fuel", 0.03, +1, "Reserve fuel fraction"),
    _P("closure_payload_frac", 0.04, "-", "assumed",
       "Smallest payload fraction accepted as a closed design (take-off mass 75 t, the SR-71's class)"),
    _P("taxi_fuel_frac", 0.005, "-", "assumed", "Taxi and take-off allowance, fraction of take-off mass"),
    # ---- airframe ------------------------------------------------------------------
    _P("struct_frac", 0.31, "-", "assumed",
       "Structure, systems, furnishings and crew as a fraction of take-off mass. With the engines "
       "added the empty fraction comes to about 0.42. Analogues: Concorde 0.43, SR-71 about 0.40", 0.03, +1,
       "Airframe empty-weight fraction"),
    _P("core_mass_per_flow", 16.0, "kg per kg/s", "assumed",
       "Turbojet core mass per unit design airflow. The J58 was about 18 (2,700 kg, 148 kg/s)", 3.0, +1,
       "Turbojet core weight"),
    _P("nacelle_mass_per_area", 1200.0, "kg/m2", "assumed",
       "Inlet, ram duct, nozzle and nacelle mass per unit capture area", 300.0, +1, "Inlet and nozzle weight"),
    _P("wing_loading", 400.0, "kg/m2", "assumed",
       "Take-off wing loading. Analogues: XB-70 420, SR-71 460, Concorde 517", 50.0, 0),
    _P("drag_factor", 1.0, "-", "assumed",
       "Multiplier on the whole drag polar. 1.0 gives cruise L/D 6.0 at Mach 4, "
       "about 86% of Kuchemann's 4(M+3)/M", 0.10, +1, "Airframe drag level (sets L/D)"),
    _P("k_sub", 0.25, "-", "assumed", "Subsonic induced-drag factor of a slender delta"),
    _P("k_sup_factor", 0.90, "-", "assumed", "Supersonic induced drag relative to flat-plate theory sqrt(M^2-1)/4"),
    _P("cl_max_to", 0.65, "-", "assumed", "Usable lift coefficient at rotation (slender delta, tail-strike limited)"),
    _P("ld_takeoff", 5.5, "-", "assumed", "Lift/drag at take-off safety speed, gear up", 0.7, -1, "Take-off L/D (engine-out climb)"),
    _P("oei_gradient", 0.024, "-", "sourced", "Engine-out climb gradient for twins, 14 CFR 25.121(b)"),
    _P("q_climb", 33000.0, "Pa", "assumed", "Dynamic pressure held during supersonic climb; arrives at 24 km at Mach 4", 5000.0, 0),
    _P("td_transonic_min", 1.25, "-", "assumed", "Minimum thrust/drag through Mach 0.95-1.6", 0.10, +1, "Required transonic thrust margin"),
    _P("td_climb_min", 1.15, "-", "assumed", "Minimum thrust/drag in supersonic climb", 0.07, +1, "Required climb thrust margin"),
    _P("td_cruise_min", 1.05, "-", "assumed", "Minimum thrust/drag at the start of cruise"),
    _P("takeoff_afterburner", 0, "-", "assumed",
       "1: afterburner lit at take-off. 0: dry take-off, needed to have any chance of meeting airport noise limits"),
    _P("cruise_dry", 0, "-", "assumed",
       "1: size the core so that cruise needs no afterburner (as Concorde did). 0: afterburner allowed in cruise"),
    _P("use_bypass", 0, "-", "assumed", "1: engine has the outer (ram) duct. 0: plain afterburning turbojet"),
    _P("nacelle_mass_no_bypass", 800.0, "kg/m2", "assumed", "Inlet, nozzle and nacelle mass per capture area without the outer duct"),
    _P("idle_throttle", 0.05, "-", "assumed", "Throttle setting used in descent"),
    # ---- fuel (baseline: thermally stable kerosene, JP-7 class) -----------------------
    _P("fuel_lhv", 43.5e6, "J/kg", "sourced", "Lower heating value, JP-7 class kerosene", 0.4e6, -1, "Fuel heating value"),
    _P("fuel_stoich", 0.0676, "-", "sourced", "Stoichiometric fuel/air ratio of kerosene"),
    _P("fuel_density", 790.0, "kg/m3", "sourced", "JP-7 class kerosene at 15 C"),
    _P("fuel_cp", 2500.0, "J/kg/K", "assumed", "Mean liquid specific heat between tank and injector"),
    _P("fuel_t_tank", 320.0, "K", "assumed", "Bulk fuel temperature in the tanks during cruise", 20.0, 0),
    _P("fuel_t_max", 560.0, "K", "sourced", "Thermal-stability (coking) limit of JP-7 class fuel, about 290 C"),
    # ---- inlet -----------------------------------------------------------------------
    _P("inlet_n_oblique", 4, "-", "assumed", "Oblique shocks before the terminal shock (2 external ramps + 2 internal)"),
    _P("inlet_m_terminal", 1.30, "-", "assumed", "Mach number just ahead of the terminal normal shock"),
    _P("inlet_m_throat", 1.20, "-", "assumed", "Mach number at the throat; the gap to the terminal shock is the unstart margin"),
    _P("inlet_pi_diffuser", 0.97, "-", "assumed", "Subsonic diffuser total-pressure ratio"),
    _P("inlet_visc_per_mach", 0.020, "1/Mach", "assumed",
       "Boundary-layer and bleed loss per Mach above 1. Tuned so recovery sits near MIL-E-5008B", 0.010, +1,
       "Inlet viscous loss (sets pressure recovery)"),
    _P("inlet_mfr_m1", 0.70, "-", "assumed", "Capture ratio at Mach 1; rises to 1.0 at Mach 4"),
    _P("inlet_mfr_exp", 1.2, "-", "assumed", "Shape of the capture-ratio curve"),
    _P("inlet_bleed_max", 0.04, "-", "assumed", "Boundary-layer bleed at Mach 4, fraction of captured air", 0.02, +1, "Inlet bleed flow"),
    _P("inlet_m_start", 1.8, "-", "assumed", "Flight Mach above which the inlet runs with internal supersonic compression"),
    _P("inlet_throat_frac", 0.55, "-", "assumed", "Largest throat area as a fraction of capture area (low speed)"),
    _P("inlet_aux_frac", 0.40, "-", "assumed",
       "Extra intake area from auxiliary doors that open below Mach 1, as a fraction of capture area"),
    _P("k_spill", 0.25, "-", "assumed", "Additive-drag coefficient for air spilled around the cowl", 0.12, +1, "Inlet spillage drag"),
    _P("k_dump", 0.30, "-", "assumed", "Momentum lost by captured air dumped overboard, fraction of ram drag"),
    _P("k_bleed", 0.60, "-", "assumed", "Momentum lost by bleed air, fraction of ram drag"),
    # ---- turbojet core -----------------------------------------------------------------
    _P("comp_pr", 12.0, "-", "assumed", "Design compressor pressure ratio, chosen by scanning 8 to 16 at Mach 3. Analogues: J58 8.8, Olympus 15.5", 2.0, 0),
    _P("comp_eta", 0.85, "-", "assumed", "Design compressor isentropic efficiency", 0.02, -1, "Compressor efficiency"),
    _P("comp_surge_dw", 0.05, "-", "assumed", "Flow reduction from the backbone to surge on a speed line"),
    _P("comp_line_slope", 2.5, "-", "assumed", "Speed-line steepness: fractional pressure rise per fractional flow drop"),
    _P("n_idle", 0.60, "-", "assumed", "Idle shaft speed, fraction of maximum"),
    _P("nc_max", 1.02, "-", "assumed", "Maximum corrected shaft speed"),
    _P("burner_eta", 0.995, "-", "assumed", "Main-burner combustion efficiency"),
    _P("burner_pi", 0.95, "-", "assumed", "Main-burner total-pressure ratio"),
    _P("t4_design", 1650.0, "K", "assumed", "Turbine inlet temperature at the sea-level design point"),
    _P("t4_max", 1700.0, "K", "assumed", "Turbine inlet temperature limit", 50.0, -1, "Turbine inlet temperature limit"),
    _P("t3_max", 950.0, "K", "assumed", "Compressor exit temperature limit (rear-stage and disc material)"),
    _P("cit_max", 700.0, "K", "sourced", "Compressor inlet temperature limit. J58 published limit is 427 C", 30.0, 0),
    _P("cit_close_start", 640.0, "K", "assumed", "Inlet temperature at which the core starts to close off"),
    _P("turb_eta", 0.89, "-", "assumed", "Turbine isentropic efficiency", 0.02, -1, "Turbine efficiency"),
    _P("cooling_bleed", 0.08, "-", "assumed", "Compressor air used for turbine cooling; does no turbine work"),
    _P("mech_eta", 0.99, "-", "assumed", "Shaft mechanical efficiency"),
    _P("blade_t_max", 1250.0, "K", "assumed", "Turbine blade metal temperature limit"),
    _P("blade_cooling_eff", 0.60, "-", "assumed", "Blade cooling effectiveness"),
    _P("epr_door_closed", 1.8, "-", "assumed", "Core pressure boost above which the bypass doors stay shut"),
    _P("epr_door_open", 1.5, "-", "assumed", "Core pressure boost below which the bypass doors are fully open"),
    # ---- ram duct / afterburner ------------------------------------------------------
    _P("duct_pi", 0.98, "-", "assumed", "Bypass (ram) duct total-pressure ratio"),
    _P("mixer_loss", 0.02, "-", "assumed", "Largest mixing loss, reached when the two streams are equal"),
    _P("t7_max", 2100.0, "K", "assumed", "Largest ram-burner exit temperature (liner life, dissociation not modelled)", 100.0, -1,
       "Ram-burner temperature limit"),
    _P("ram_eta", 0.93, "-", "assumed", "Ram-burner combustion efficiency", 0.03, -1, "Ram-burner efficiency"),
    _P("ram_pi_cold", 0.96, "-", "assumed", "Ram-burner cold loss (flame holders)", 0.02, -1, "Ram-burner pressure loss"),
    _P("ram_m6", 0.25, "-", "assumed", "Largest Mach number allowed at the ram-burner entry; sizes the duct"),
    _P("phi_max", 0.95, "-", "assumed", "Largest overall equivalence ratio"),
    # ---- nozzle ----------------------------------------------------------------------
    _P("nozzle_cv", 0.98, "-", "assumed", "Nozzle velocity coefficient", 0.01, -1, "Nozzle velocity coefficient"),
    _P("nozzle_cd", 0.98, "-", "assumed", "Throat discharge coefficient"),
    _P("a9_max_ratio", 1.6, "-", "assumed", "Largest nozzle exit area / inlet capture area", 0.3, 0),
    # ---- thermal management ---------------------------------------------------------------
    _P("skin_recovery", 0.89, "-", "sourced", "Turbulent boundary-layer recovery factor"),
    _P("airframe_ua", 600.0, "W/K", "assumed", "Insulated cabin and tank heat leak, whole aircraft"),
    _P("airframe_q_int", 100e3, "W", "assumed", "Avionics, hydraulics and passengers, whole aircraft"),
    _P("cabin_t", 295.0, "K", "assumed", "Cabin temperature"),
    _P("engine_q_sys", 150e3, "W", "assumed", "Lubrication, actuators and controls heat per engine"),
    _P("core_cocoon_ua", 200.0, "W/K", "assumed", "Heat leak into the closed-off core per engine"),
    _P("liner_film_eff", 0.60, "-", "assumed", "Ram-burner liner film-cooling effectiveness"),
    _P("liner_t_max", 1480.0, "K", "assumed", "Liner material limit (ceramic-matrix composite)"),
    _P("duct_t_max", 1000.0, "K", "assumed", "Inlet and ram-duct wall limit (nickel alloy)"),
]


class Assumptions(dict):
    """A dict of values, with the metadata kept alongside."""

    def __init__(self, overrides: dict | None = None):
        super().__init__({p.key: p.value for p in DEFAULTS})
        self.meta = {p.key: p for p in DEFAULTS}
        if overrides:
            for k, v in overrides.items():
                if k not in self:
                    raise KeyError(f"unknown assumption: {k}")
                self[k] = v

    def with_(self, **overrides) -> "Assumptions":
        new = Assumptions(dict(self))
        for k, v in overrides.items():
            if k not in new:
                raise KeyError(f"unknown assumption: {k}")
            new[k] = v
        return new

    @property
    def payload_kg(self) -> float:
        return self["n_pax"] * self["pax_mass"]
