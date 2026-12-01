# Assumptions, ranked by how much the result depends on them

Method: each assumption was moved by its plausible uncertainty, in both directions, and the whole aircraft was re-sized each time (162 complete re-designs). The ranking is by the growth in take-off mass in the unfavourable direction. Baseline: 62.8 t at 7,250 km.

Uncertainties marked * were not set individually: they use a default of +/-0.02 for fractions and +/-5% for other values.

The percentages are large because the design sits close to the point where it stops closing (see section 2 of the design report). That closeness is itself the main finding.

![Sensitivity](../outputs/plots/sensitivity_tornado.png)

| Rank | Assumption | Key | Value | Uncertainty | Kind | Unfavourable value | Take-off mass, unfavourable | Take-off mass, favourable |
|---|---|---|---|---|---|---|---|---|
| 1 | Airframe drag level (sets L/D) | `drag_factor` | 1 | 0.1 | assumed | 1.1 | does not close | -47% |
| 2 | Airframe empty-weight fraction | `struct_frac` | 0.31 | 0.03 | assumed | 0.34 | +169% | -39% |
| 3 | Compressor exit temperature limit (rear-stage and disc material) | `t3_max` | 950 K | 47.5* | assumed | 902.5 | +76% | +0% |
| 4 | Reserve fuel fraction | `reserve_frac` | 0.08 | 0.03 | assumed | 0.11 | +45% | -24% |
| 5 | Turbojet core weight | `core_mass_per_flow` | 16 kg per kg/s | 3 | assumed | 19 | +42% | -23% |
| 6 | Take-off wing loading | `wing_loading` | 400 kg/m2 | 50 | assumed | 350 | +38% | -19% |
| 7 | Nozzle velocity coefficient | `nozzle_cv` | 0.98 | 0.01 | assumed | 0.97 | +32% | -18% |
| 8 | Design compressor pressure ratio, chosen by scanning 8 to 16 at Mach 3 | `comp_pr` | 12 | 2 | assumed | 14 | +28% | +5% |
| 9 | Inlet bleed flow | `inlet_bleed_max` | 0.04 | 0.02 | assumed | 0.06 | +23% | -14% |
| 10 | Turbine inlet temperature at the sea-level design point | `t4_design` | 1650 K | 82.5* | assumed | 1732 | +23% | +13% |
| 11 | Idle shaft speed, fraction of maximum | `n_idle` | 0.6 | 0.02* | assumed | 0.62 | +20% | -7% |
| 12 | Maximum corrected shaft speed | `nc_max` | 1.02 | 0.051* | assumed | 0.969 | +16% | -0% |
| 13 | Take-off L/D (engine-out climb) | `ld_takeoff` | 5.5 | 0.7 | assumed | 4.8 | +12% | +1% |
| 14 | Turbine inlet temperature limit | `t4_max` | 1700 K | 50 | assumed | 1650 | +11% | +0% |
| 15 | Passenger + bag mass | `pax_mass` | 100 kg | 10 | assumed | 110 | +10% | -10% |
| 16 | Inlet temperature at which the core starts to close off | `cit_close_start` | 640 K | 32* | assumed | 608 | +9% | +0% |
| 17 | Inlet viscous loss (sets pressure recovery) | `inlet_visc_per_mach` | 0.02 1/Mach | 0.01 | assumed | 0.03 | +9% | -6% |
| 18 | Supersonic induced drag relative to flat-plate theory sqrt(M^2-1)/4 | `k_sup_factor` | 0.9 | 0.02* | assumed | 0.92 | +8% | -7% |
| 19 | Fuel heating value | `fuel_lhv` | 4.35e+07 J/kg | 4e+05 | sourced | 4.31e+07 | +8% | -7% |
| 20 | Largest nozzle exit area / inlet capture area | `a9_max_ratio` | 1.6 | 0.3 | assumed | 1.3 | +8% | -0% |
| 21 | Ram-burner efficiency | `ram_eta` | 0.93 | 0.03 | assumed | 0.9 | +8% | -6% |
| 22 | Dynamic pressure held during supersonic climb | `q_climb` | 3.3e+04 Pa | 5e+03 | assumed | 2.8e+04 | +7% | -6% |
| 23 | Subsonic diffuser total-pressure ratio | `inlet_pi_diffuser` | 0.97 | 0.015* | assumed | 0.955 | +6% | -3% |
| 24 | Turbine efficiency | `turb_eta` | 0.89 | 0.02 | assumed | 0.87 | +5% | -3% |
| 25 | Compressor efficiency | `comp_eta` | 0.85 | 0.02 | assumed | 0.83 | +5% | -2% |
| 26 | Mach number just ahead of the terminal normal shock | `inlet_m_terminal` | 1.3 | 0.065* | assumed | 1.365 | +4% | -1% |
| 27 | Main-burner total-pressure ratio | `burner_pi` | 0.95 | 0.02* | assumed | 0.93 | +4% | -1% |
| 28 | Ram-burner pressure loss | `ram_pi_cold` | 0.96 | 0.02 | assumed | 0.94 | +4% | -1% |
| 29 | Inlet, nozzle and nacelle mass per capture area without the outer duct | `nacelle_mass_no_bypass` | 800 kg/m2 | 40* | assumed | 840 | +3% | -3% |
| 30 | Throttle setting used in descent | `idle_throttle` | 0.05 | 0.005* | assumed | 0.055 | +3% | -2% |
| 31 | Momentum lost by captured air dumped overboard, fraction of ram drag | `k_dump` | 0.3 | 0.03* | assumed | 0.33 | +2% | -2% |
| 32 | Shaft mechanical efficiency | `mech_eta` | 0.99 | 0.005* | assumed | 0.985 | +2% | -2% |
| 33 | Compressor air used for turbine cooling | `cooling_bleed` | 0.08 | 0.008* | assumed | 0.088 | +2% | +1% |
| 34 | Main-burner combustion efficiency | `burner_eta` | 0.995 | 0.0025* | assumed | 0.9925 | +1% | -1% |
| 35 | Engine-out climb gradient for twins, 14 CFR 25 | `oei_gradient` | 0.024 | 0.0024* | sourced | 0.0216 | +1% | +0% |
| 36 | Inlet spillage drag | `k_spill` | 0.25 | 0.12 | assumed | 0.37 | +1% | -1% |
| 37 | Momentum lost by bleed air, fraction of ram drag | `k_bleed` | 0.6 | 0.02* | assumed | 0.62 | +1% | -1% |
| 38 | Taxi and take-off allowance, fraction of take-off mass | `taxi_fuel_frac` | 0.005 | 0.0005* | assumed | 0.0055 | +1% | -1% |
| 39 | Ram-burner temperature limit | `t7_max` | 2100 K | 100 | assumed | 2200 | +1% | -1% |
| 40 | Subsonic induced-drag factor of a slender delta | `k_sub` | 0.25 | 0.025* | assumed | 0.275 | +0% | +0% |
| 41 | Largest Mach number allowed at the ram-burner entry | `ram_m6` | 0.25 | 0.025* | assumed | 0.275 | +0% | -0% |
| 42 | Capture ratio at Mach 1 | `inlet_mfr_m1` | 0.7 | 0.02* | assumed | 0.72 | +0% | -0% |
| 43 | Usable lift coefficient at rotation (slender delta, tail-strike limited) | `cl_max_to` | 0.65 | 0.02* | assumed | 0.67 | +0% | -0% |
| 44 | Shape of the capture-ratio curve | `inlet_mfr_exp` | 1.2 | 0.06* | assumed | 1.26 | +0% | -0% |

## Assumptions that do not change the aircraft's size

These affect margins, cooling or the twin, not the fuel burn. They still need checking.

| Assumption | Key | Value | Kind |
|---|---|---|---|
| 1: cruise band starts where the climb path arrives and extends 3.5 km up (best lift/drag as fuel burns off) | `cruise_alt_auto` | 1 | assumed |
| Inlet, ram duct, nozzle and nacelle mass per unit capture area | `nacelle_mass_per_area` | 1200 kg/m2 | assumed |
| Minimum thrust/drag through Mach 0.95-1.6 | `td_transonic_min` | 1.25 | assumed |
| Minimum thrust/drag in supersonic climb | `td_climb_min` | 1.15 | assumed |
| Minimum thrust/drag at the start of cruise | `td_cruise_min` | 1.05 | assumed |
| 1: afterburner lit at take-off | `takeoff_afterburner` | 0 | assumed |
| 1: size the core so that cruise needs no afterburner (as Concorde did) | `cruise_dry` | 0 | assumed |
| 1: engine has the outer (ram) duct | `use_bypass` | 0 | assumed |
| Stoichiometric fuel/air ratio of kerosene | `fuel_stoich` | 0.0676 | sourced |
| JP-7 class kerosene at 15 C | `fuel_density` | 790 kg/m3 | sourced |
| Mean liquid specific heat between tank and injector | `fuel_cp` | 2500 J/kg/K | assumed |
| Bulk fuel temperature in the tanks during cruise | `fuel_t_tank` | 320 K | assumed |
| Thermal-stability (coking) limit of JP-7 class fuel, about 290 C | `fuel_t_max` | 560 K | sourced |
| Mach number at the throat; the gap to the terminal shock is the unstart margin | `inlet_m_throat` | 1.2 | assumed |
| Flight Mach above which the inlet runs with internal supersonic compression | `inlet_m_start` | 1.8 | assumed |
| Largest throat area as a fraction of capture area (low speed) | `inlet_throat_frac` | 0.55 | assumed |
| Extra intake area from auxiliary doors that open below Mach 1, as a fraction of capture area | `inlet_aux_frac` | 0.4 | assumed |
| Flow reduction from the backbone to surge on a speed line | `comp_surge_dw` | 0.05 | assumed |
| Speed-line steepness: fractional pressure rise per fractional flow drop | `comp_line_slope` | 2.5 | assumed |
| Compressor inlet temperature limit | `cit_max` | 700 K | sourced |
| Turbine blade metal temperature limit | `blade_t_max` | 1250 K | assumed |
| Blade cooling effectiveness | `blade_cooling_eff` | 0.6 | assumed |
| Core pressure boost above which the bypass doors stay shut | `epr_door_closed` | 1.8 | assumed |
| Core pressure boost below which the bypass doors are fully open | `epr_door_open` | 1.5 | assumed |
| Bypass (ram) duct total-pressure ratio | `duct_pi` | 0.98 | assumed |
| Largest mixing loss, reached when the two streams are equal | `mixer_loss` | 0.02 | assumed |
| Largest overall equivalence ratio | `phi_max` | 0.95 | assumed |
| Throat discharge coefficient | `nozzle_cd` | 0.98 | assumed |
| Turbulent boundary-layer recovery factor | `skin_recovery` | 0.89 | sourced |
| Insulated cabin and tank heat leak, whole aircraft | `airframe_ua` | 600 W/K | assumed |
| Avionics, hydraulics and passengers, whole aircraft | `airframe_q_int` | 1e+05 W | assumed |
| Cabin temperature | `cabin_t` | 295 K | assumed |
| Lubrication, actuators and controls heat per engine | `engine_q_sys` | 1.5e+05 W | assumed |
| Heat leak into the closed-off core per engine | `core_cocoon_ua` | 200 W/K | assumed |
| Ram-burner liner film-cooling effectiveness | `liner_film_eff` | 0.6 | assumed |
| Liner material limit (ceramic-matrix composite) | `liner_t_max` | 1480 K | assumed |
| Inlet and ram-duct wall limit (nickel alloy) | `duct_t_max` | 1000 K | assumed |

## Requirements and fixed choices (not varied)

| Item | Key | Value | Kind | Note |
|---|---|---|---|---|
| Passengers | `n_pax` | 30 | given |  |
| Design range, brake release to touchdown | `range_km` | 7250 km | given |  |
| Cruise Mach number (the brief: up to Mach 3) | `cruise_mach` | 3 | given |  |
| Bottom of the cruise band (used only when cruise_alt_auto is 0) | `cruise_alt_min` | 2.4e+04 m | given |  |
| Top of the cruise band (used only when cruise_alt_auto is 0) | `cruise_alt_max` | 2.7e+04 m | given |  |
| Engine count | `n_engines` | 2 | given |  |
| Smallest payload fraction accepted as a closed design (take-off mass 75 t, the SR-71's class) | `closure_payload_frac` | 0.04 | assumed |  |
| Oblique shocks before the terminal shock (2 external ramps + 2 internal) | `inlet_n_oblique` | 4 | assumed |  |

## Assumptions built into the code rather than the table

- Drag polar shape: zero-lift drag coefficient against Mach number (`m4/aircraft.py`), anchored to published lift/drag of Concorde, SR-71 and XB-70. *Assumed.*
- Climb path: Mach against altitude up to the constant dynamic-pressure line (`m4/mission.py`). *Assumed.*
- Compressor map shape and its loss of surge margin at low speed (`m4/compressor.py`). *Assumed.*
- Gas property polynomials (`m4/gas.py`). *Sourced:* Walsh and Fletcher, Gas Turbine Performance.
- Standard atmosphere (`m4/atmosphere.py`). *Sourced:* ISA 1976.
- Sensor noise levels (`m4/twin/sensors.py`). *Assumed.*
- Architecture scores and fuel tank penalties (`m4/architecture.py`). *Assumed.*
- Liner heat transfer: Stanton number 0.003 and liner area 8 times duct area (`m4/thermal.py`, `m4/engine.py`). *Assumed.*

## What the second-pass model should add, in order

1. **A real airframe model.** Drag build-up from geometry, a weight build-up by component, and a volume check for the fuel. The top of the ranking above is airframe, not engine.
2. **Transient mode transition.** Spool dynamics, door rates, shock position and burner fuel scheduling through Mach 2.4 to 3.4, with unstart and surge as explicit failure cases.
3. **Rig-based component maps.** Compressor and turbine maps from a comparable machine, with variable stators and bleed, replacing the analytic curves.
4. **Inlet from geometry.** Ramp angles, shock positions, capture and spillage computed from a defined shape instead of schedules; bleed and bypass sized.
5. **Chemistry in the burners.** Equilibrium products with dissociation, and combustion efficiency as a function of pressure and loading.
6. **A thermal network.** Tank heating over the flight, fuel recirculation, liner and nozzle cooling flows taken from the cycle, and endothermic fuel capacity.
7. **Engine count and take-off.** Three or four engines against two, noise, and a balanced field length.
8. **Trajectory optimisation.** The climb burns nearly half the trip fuel and was flown on a fixed path.
9. **Twin upgrades.** Sensor bias and failure handling, life-usage models (creep, cycles), and calibration against test-stand data through the CSV interface.
