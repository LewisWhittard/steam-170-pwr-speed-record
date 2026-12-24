#!/usr/bin/env python3
"""
stoke_bank_sim.py  --  Steam 170-PWR (Power-to-Weight Ratio) performance simulator (rev E)

Preliminary open-source concept study.  NOT a certified design.  No affiliation
with, or endorsement by, any railway operator, manufacturer or heritage body.
"The 1938 steam record" is the benchmark; no real locomotive is modelled.

Standalone: Python 3.10+, numpy and scipy only, no network access.

What it does
------------
1. Computes the steam cycle from IAPWS-IF97 (regions 1, 2 and 4 implemented
   here, self-checked against the IAPWS verification values at start-up):
   isentropic drop, specific steam consumption, heat into steam, fuel flow,
   and an indicative coil wall-thickness estimate.
2. Integrates the run (explicit RK4, dt = 0.1 s) from a standing start on level
   track onto a constant 1-in-200 descent, with cumulative water and Bio-LPG.
   A scipy solve_ivp run cross-checks the fixed-step integration.
3. Selects the overall gear ratio and lock-up point by a stated sweep.
4. Runs Cd and resistance-set sensitivities, an emergency-braking case from
   175 mph, and an indicative 240 t trailing-load case.

Model summary (every assumption is a named parameter in `Params`)
-----------------------------------------------------------------
* Vehicle: 21,400 kg (20,000 kg before the streamlined casing, 20,500 kg before the safety kit), +8 % effective mass for
  rotating inertia, A = 4.45 m2,
  rho = 1.225 kg/m3, g = 9.81 m/s2.
* Intake drag: the burners' air is taken aboard at road speed, a drag of
  (air flow) x v while firing.  Air flow = fuel flow x 15.6 x 1.15 excess air.
* Gradient: level lead-in, then 1-in-200 (0.5 %) descent over 13 miles.  This is
  a MODEL assumption; the real bank is not uniform.  Lead-in length is also an
  assumption (2.0 km).
* Rolling resistance: Davis form R = A + B v (aero v^2 term is handled
  explicitly through Cd).  Two sets, quoted for a 20,000 kg vehicle (M_REF):
    HEAVY = Davis (1926) coefficients for plain-bearing stock, converted to SI:
            1.3 lb/ton (rolling) + 29 lb/axle x 4 axles  -> A = 643 N;
            0.045 lb/ton/mph -> B = 9.87 N per m/s (for 20 t).
    LIGHT = roller bearings, welded track: judgement values A = 250 N,
            B = 5.5 N per m/s (about 40 % / 56 % of HEAVY).  Not derived from a
            test; it is the optimistic bound of the sensitivity.
  HEAVY is the baseline because it is the conservative, published form.
  For another vehicle mass the weight-dependent parts are scaled with it: all of B, and the rolling
  share of A (127.5 of the 643 N; the 29 lb/axle journal term stays fixed).  LIGHT is scaled the same
  way, a judgement.  At 21,400 kg that adds about 61 N at 170 mph (0.6 % of the total resistance).
* Adhesion: design mu(0) = 0.15 (dry, conservative).  Speed dependence follows
  the shape of the Curtius-Kniffler dry-rail curve, normalised to mu(0) = 0.15:
      mu(V) = 0.15 * (0.161 + 7.5/(V+44)) / (0.161 + 7.5/44),  V in km/h.
  Equal torque on all axles: the lightened bogie limits traction, so
      F_adh = mu m g / (1 + 2 mu h / L)          (h = CoG height, L = 5.6 m).
  Aerodynamic lift is NOT modelled (see engineering_challenges.md, risk 2).
* Turbine (non-condensing, two-stage impulse, fixed nozzles, quantity-governed):
  shaft power at full steam flow P(N) = P_rated * 4 nu (1 - nu), nu = N/N0,
  N0 = 2 N_opt (zero-torque speed).  Torque is linear in speed
  (T = T_stall (1 - nu), T_stall = 2 T_opt).  P_rated (895 kW) occurs at N_opt.
  Steam flow scales with throttle fraction phi at constant isentropic drop.
* Starting clutch: controlled slip holds the turbine at N_lock = lock_frac *
  N_opt until road speed brings the clutch-output speed up to N_lock, then it is
  locked and turbine speed follows road speed (fixed ratio).  While slipping,
  the clutch heat is T_c (w_turbine - w_input).
* Transmission: 88 % shaft to railhead (constant), including F/R box, reduction
  gearbox, cardans and final drives.
* Boiler: 85 % efficiency, feedwater 20 C, LHV 46 MJ/kg, 4 boilers.  Warm-up
  fuel is not counted.
* Governor: proportional speed governor holds the 175 mph design maximum in the
  "mission" run.  The sensitivity runs are uncapped (power-limited).
* Braking: see `run_brake`.
* The defaults are the current design: the cockpit variant (CAB_VARIANT.md)
  with its drag parachute.  For the original, smaller body:
      --area 4.1 --h-cog 0.794 --chute-cda 0 --no-intake-drag
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass, replace

import numpy as np
from scipy.integrate import solve_ivp

# --------------------------------------------------------------------------
# Units and constants
# --------------------------------------------------------------------------
MPH = 0.44704            # m/s per mph (exact)
MILE = 1609.344          # m
KMH = 1.0 / 3.6
G = 9.81                 # m/s2 (the spec's 29.4 kN = 0.15 x 20 t x 9.81)
LB_FORCE = 4.4482216     # N per lbf


def mph_to_kmh(v_mph: float) -> float:
    return v_mph * MPH * 3.6


# --------------------------------------------------------------------------
# IAPWS-IF97 (regions 1, 2, 4).  Coefficients: IAPWS-IF97 (revised release 2007).
# --------------------------------------------------------------------------
R_WATER = 0.461526  # kJ/(kg K)

# Region 1: p* = 16.53 MPa, T* = 1386 K
_R1_I = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3,
                  4, 4, 4, 5, 8, 8, 21, 23, 29, 30, 31, 32], dtype=float)
_R1_J = np.array([-2, -1, 0, 1, 2, 3, 4, 5, -9, -7, -1, 0, 1, 3, -3, 0, 1, 3, 17,
                  -4, 0, 6, -5, -2, 10, -8, -11, -6, -29, -31, -38, -39, -40, -41],
                 dtype=float)
_R1_N = np.array([
    0.14632971213167, -0.84548187169114, -0.37563603672040e1, 0.33855169168385e1,
    -0.95791963387872, 0.15772038513228, -0.16616417199501e-1, 0.81214629983568e-3,
    0.28319080123804e-3, -0.60706301565874e-3, -0.18990068218419e-1,
    -0.32529748770505e-1, -0.21841717175414e-1, -0.52838357969930e-4,
    -0.47184321073267e-3, -0.30001780793026e-3, 0.47661393906987e-4,
    -0.44141845330846e-5, -0.72694996297594e-15, -0.31679644845054e-4,
    -0.28270797985312e-5, -0.85205128120103e-9, -0.22425281908000e-5,
    -0.65171222895601e-6, -0.14341729937924e-12, -0.40516996860117e-6,
    -0.12734301741641e-8, -0.17424871230634e-9, -0.68762131295531e-18,
    0.14478307828521e-19, 0.26335781662795e-22, -0.11947622640071e-22,
    0.18228094581404e-23, -0.93537087292458e-25])

# Region 2: p* = 1 MPa, T* = 540 K
_R2_J0 = np.array([0, 1, -5, -4, -3, -2, -1, 2, 3], dtype=float)
_R2_N0 = np.array([-0.96927686500217e1, 0.10086655968018e2, -0.56087911283020e-2,
                   0.71452738081455e-1, -0.40710498223928, 0.14240819171444e1,
                   -0.43839511319450e1, -0.28408632460772, 0.21268463753307e-1])
_R2_I = np.array([1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 5, 6, 6, 6,
                  7, 7, 7, 8, 8, 9, 10, 10, 10, 16, 16, 18, 20, 20, 20, 21, 22, 23,
                  24, 24, 24], dtype=float)
_R2_J = np.array([0, 1, 2, 3, 6, 1, 2, 4, 7, 36, 0, 1, 3, 6, 35, 1, 2, 3, 7, 3, 16,
                  35, 0, 11, 25, 8, 36, 13, 4, 10, 14, 29, 50, 57, 20, 35, 48, 21,
                  53, 39, 26, 40, 58], dtype=float)
_R2_N = np.array([
    -0.17731742473213e-2, -0.17834862292358e-1, -0.45996013696365e-1,
    -0.57581259083432e-1, -0.50325278727930e-1, -0.33032641670203e-4,
    -0.18948987516315e-3, -0.39392777243355e-2, -0.43797295650573e-1,
    -0.26674547914087e-4, 0.20481737692309e-7, 0.43870667284435e-6,
    -0.32277677238570e-4, -0.15033924542148e-2, -0.40668253562649e-1,
    -0.78847309559367e-9, 0.12790717852285e-7, 0.48225372718507e-6,
    0.22922076337661e-5, -0.16714766451061e-10, -0.21171472321355e-2,
    -0.23895741934104e2, -0.59059564324270e-17, -0.12621808899101e-5,
    -0.38946842435739e-1, 0.11256211360459e-10, -0.82311340897998e1,
    0.19809712802088e-7, 0.10406965210174e-18, -0.10234747095929e-12,
    -0.10018179379511e-8, -0.80882908646985e-10, 0.10693031879409,
    -0.33662250574171, 0.89185845355421e-24, 0.30629316876232e-12,
    -0.42002467698208e-5, -0.59056029685639e-25, 0.37826947613457e-5,
    -0.12768608934681e-14, 0.73087610595061e-28, 0.55414715350778e-16,
    -0.94369707241210e-6])

# Region 4 (saturation line)
_R4_N = [0.11670521452767e4, -0.72421316703206e6, -0.17073846940092e2,
         0.12020824702470e5, -0.32325550322333e7, 0.14915108613530e2,
         -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849,
         0.65017534844798e3]


def region1_hs(p_mpa: float, t_k: float) -> tuple[float, float, float]:
    """(h kJ/kg, s kJ/kgK, v m3/kg) of compressed liquid / saturated liquid."""
    pi, tau = p_mpa / 16.53, 1386.0 / t_k
    a, b = 7.1 - pi, tau - 1.222
    gam = np.sum(_R1_N * a ** _R1_I * b ** _R1_J)
    gam_t = np.sum(_R1_N * a ** _R1_I * _R1_J * b ** (_R1_J - 1))
    gam_p = np.sum(-_R1_N * _R1_I * a ** (_R1_I - 1) * b ** _R1_J)
    h = R_WATER * t_k * tau * gam_t
    s = R_WATER * (tau * gam_t - gam)
    v = R_WATER * t_k / (p_mpa * 1000.0) * pi * gam_p * 1000.0 / 1000.0
    return float(h), float(s), float(v)


def region2_hs(p_mpa: float, t_k: float) -> tuple[float, float, float]:
    """(h kJ/kg, s kJ/kgK, v m3/kg) of superheated / saturated vapour."""
    pi, tau = p_mpa / 1.0, 540.0 / t_k
    g0 = math.log(pi) + np.sum(_R2_N0 * tau ** _R2_J0)
    g0_t = np.sum(_R2_N0 * _R2_J0 * tau ** (_R2_J0 - 1))
    b = tau - 0.5
    gr = np.sum(_R2_N * pi ** _R2_I * b ** _R2_J)
    gr_t = np.sum(_R2_N * pi ** _R2_I * _R2_J * b ** (_R2_J - 1))
    gr_p = np.sum(_R2_N * _R2_I * pi ** (_R2_I - 1) * b ** _R2_J)
    h = R_WATER * t_k * tau * (g0_t + gr_t)
    s = R_WATER * (tau * (g0_t + gr_t) - (g0 + gr))
    v = R_WATER * t_k / (p_mpa * 1000.0) * pi * (1.0 / pi + gr_p)
    return float(h), float(s), float(v)


def tsat_k(p_mpa: float) -> float:
    n = _R4_N
    beta = p_mpa ** 0.25
    e = beta ** 2 + n[2] * beta + n[5]
    f = n[0] * beta ** 2 + n[3] * beta + n[6]
    g = n[1] * beta ** 2 + n[4] * beta + n[7]
    d = 2.0 * g / (-f - math.sqrt(f * f - 4.0 * e * g))
    return 0.5 * (n[9] + d - math.sqrt((n[9] + d) ** 2 - 4.0 * (n[8] + n[9] * d)))


def psat_mpa(t_k: float) -> float:
    n = _R4_N
    th = t_k + n[8] / (t_k - n[9])
    a = th * th + n[0] * th + n[1]
    b = n[2] * th * th + n[3] * th + n[4]
    c = n[5] * th * th + n[6] * th + n[7]
    return (2.0 * c / (-b + math.sqrt(b * b - 4.0 * a * c))) ** 4


def selftest_iapws() -> float:
    """Check against the IAPWS-IF97 verification tables.  Returns max rel. error."""
    checks = [
        (region1_hs(3.0, 300.0), (115.331273, 0.392294792)),
        (region1_hs(80.0, 300.0), (184.142828, 0.368563852)),
        (region1_hs(3.0, 500.0), (975.542239, 2.58041912)),
        (region2_hs(0.0035, 300.0), (2549.91145, 8.52238967)),
        (region2_hs(0.0035, 700.0), (3335.68375, 10.1749996)),
        (region2_hs(30.0, 700.0), (2631.49474, 5.17540298)),
    ]
    worst = 0.0
    for got, ref in checks:
        for g_, r_ in zip(got[:2], ref):
            worst = max(worst, abs(g_ - r_) / abs(r_))
    for t_k, p_ref in ((300.0, 0.00353658941), (500.0, 2.63889776), (600.0, 12.3443146)):
        worst = max(worst, abs(psat_mpa(t_k) - p_ref) / p_ref)
    for p_mpa, t_ref in ((0.1, 372.755919), (1.0, 453.035632), (10.0, 584.149488)):
        worst = max(worst, abs(tsat_k(p_mpa) - t_ref) / t_ref)
    if worst > 1e-7:
        raise RuntimeError(f"IAPWS-IF97 self-check FAILED (max rel. error {worst:.2e})")
    return worst


# --------------------------------------------------------------------------
# Steam cycle
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Cycle:
    p1_mpa: float = 6.89          # 68.9 bar (1,000 psi)
    t1_k: float = 450.0 + 273.15
    p2_mpa: float = 0.1013        # exhaust, 1.013 bar
    t_fw_k: float = 20.0 + 273.15
    mdot_full: float = 1.70       # kg/s, full-power steam flow (spec)
    p_shaft_w: float = 895e3      # W at N_opt (spec: 895 kW / 1,200 bhp)
    eta_boiler: float = 0.85
    lhv: float = 46e6             # J/kg Bio-LPG


def cycle_properties(c: Cycle) -> dict:
    h1, s1, v1 = region2_hs(c.p1_mpa, c.t1_k)
    ts2 = tsat_k(c.p2_mpa)
    hf, sf, _ = region1_hs(c.p2_mpa, ts2)
    hg, sg, _ = region2_hs(c.p2_mpa, ts2)
    x2s = (s1 - sf) / (sg - sf)
    h2s = hf + x2s * (hg - hf)
    dh_s = h1 - h2s
    h_fw, _, _ = region1_hs(c.p1_mpa, c.t_fw_k)     # compressed liquid after feed pump
    h_sat_liq, _, _ = region1_hs(c.p1_mpa, tsat_k(c.p1_mpa))
    q = h1 - h_fw                                    # kJ/kg added in the boiler
    eta_t = c.p_shaft_w / (c.mdot_full * dh_s * 1000.0)
    return dict(h1=h1, s1=s1, v1=v1, tsat1_c=tsat_k(c.p1_mpa) - 273.15, ts2_c=ts2 - 273.15,
                hf2=hf, hg2=hg, x2s=x2s, h2s=h2s, dh_s=dh_s, h_fw=h_fw, q=q,
                h_sat_liq=h_sat_liq, eta_t=eta_t,
                ssc=3600.0 / (dh_s * eta_t),                        # kg/kWh
                q_steam_w=c.mdot_full * q * 1000.0,
                q_fuel_w=c.mdot_full * q * 1000.0 / c.eta_boiler,
                fuel_kg_s=c.mdot_full * q * 1000.0 / (c.eta_boiler * c.lhv))


# Allowable stress for the coil, MPa against metal temperature in C: the lowest of TP316H, TP321H and TP347H in a
# supplier's article that quotes ASME Section II Part D (vicsteelpipe.com).  A SECONDARY SOURCE, not checked against
# the code: read the code table before any tube is ordered.
COIL_S_SECONDARY = ((450.0, 83.0), (500.0, 76.0), (550.0, 64.0), (600.0, 42.0))
COIL_OD_MM = 25.4             # evaporator and superheater tube, sized in boiler_sizing.py
COIL_WALL_MM = 2.6            # its adopted nominal wall (a design choice)


def coil_wall_estimate(c: Cycle, props: dict, od_mm: float = COIL_OD_MM, wall_mm: float = COIL_WALL_MM) -> dict:
    """Indicative coil wall at design pressure, B31.1-style t = P D / (2 (S E + P y)), against the secondary-source
    stresses above, and the stress the adopted wall needs.
    """
    p_design = 1.1 * c.p1_mpa                    # MPa, >= 1.1 x working pressure
    y = 0.4                                      # austenitic, B31.1 style; a larger y would thin the wall
    e = 1.0                                      # seamless
    rows = []
    for t_c, s_mpa in COIL_S_SECONDARY:
        t_min = p_design * od_mm / (2.0 * (s_mpa * e + p_design * y))
        # mill under-tolerance 12.5 %, bend thinning ~ 12 %, +0.3 mm wastage
        t_nom = t_min / 0.875 / 0.88 + 0.3
        rows.append((t_c, s_mpa, t_min, t_nom, t_nom <= wall_mm))
    s_needed = (p_design * od_mm / (2.0 * (wall_mm - 0.3) * 0.875 * 0.88) - p_design * y) / e
    t_limit = None                               # highest metal temperature covered, by linear interpolation
    for (t0, s0), (t1, s1) in zip(COIL_S_SECONDARY, COIL_S_SECONDARY[1:]):
        if s0 >= s_needed >= s1:
            t_limit = t0 + (s0 - s_needed) / (s0 - s1) * (t1 - t0)
    id_mm = od_mm - 2.0 * wall_mm
    area = math.pi / 4.0 * (id_mm / 1000.0) ** 2
    vel_out = c.mdot_full / 4.0 * props["v1"] / area
    return dict(p_design=p_design, od_mm=od_mm, wall_mm=wall_mm, rows=rows, s_needed=s_needed, t_limit=t_limit,
                vel_out=vel_out, id_mm=id_mm)


# --------------------------------------------------------------------------
# Vehicle / run parameters
# --------------------------------------------------------------------------
RESIST_SETS = {
    "heavy": (643.0, 9.87),   # A [N], B [N per m/s]   Davis (1926), plain bearings
    "light": (250.0, 5.5),    # roller bearings, welded track (judgement values)
}
M_REF = 20000.0               # kg, the vehicle mass the coefficients above are quoted for
A_MASS_SHARE = 127.5 / 643.0  # share of A that grows with weight: the 1.3 lb/ton rolling term (the 29 lb/axle does not)


@dataclass(frozen=True)
class Params:
    # vehicle
    m: float = 21400.0                # kg, the ceiling in mass_budget.md (20,500 kg before the safety kit)
    rot: float = 1.08                 # +8 % rotating inertia
    area: float = 4.45                # m2, cockpit variant (4.1 for the original body)
    rho: float = 1.225
    cd: float = 0.52                  # design target, not measured (rev E assumed 0.30)
    resist: str = "heavy"
    r_w: float = 0.457
    h_cog: float = 0.8805             # m, from mass_budget.md
    wb_l: float = 5.6                 # bogie spacing, m
    # adhesion
    mu0: float = 0.15
    # combustion air taken aboard, kg per kg of fuel (stoichiometric 15.6 with 15 % excess; 0 = leave the drag out)
    air_per_fuel: float = 15.6 * 1.15
    # other outside air taken aboard whenever moving, kg/s: plant space 0.5 and cab 0.2 (COOLING.md)
    air_extra_kg_s: float = 0.7
    # wind along the track against the vehicle, m/s (negative = a following wind); the design case is still air
    headwind: float = 0.0
    # drive
    eta_tr: float = 0.88
    n_opt_rpm: float = 24000.0        # turbine speed for peak efficiency / rated power
    v_design_mph: float = 150.0       # road speed at which turbine is at N_opt (135 until the Cd target rose)
    lock_frac: float = 0.40           # N_lock / N_opt
    # plant
    cycle: Cycle = Cycle()
    water_kg: float = 1200.0          # usable feedwater
    fuel_kg: float = 130.0            # usable Bio-LPG
    # track
    lead_m: float = 2000.0            # level lead-in (assumption)
    bank_m: float = 13.0 * MILE       # 20.9 km descent
    grade: float = 0.005              # 1 in 200
    # governor
    v_cap: float = 1e9
    dv_gov: float = 1.0
    # trailing load (optional case)
    m_train: float = 0.0
    # idealisations used ONLY by the plausibility check (section 6)
    ideal_drive: bool = False         # constant rail power from standstill; no turbine curve/clutch
    flat_mu: bool = False             # mu = mu0 at all speeds; no load-transfer penalty
    # derived (filled by finalise)
    q_heat: float = 0.0               # J/kg added in boiler
    dh_s: float = 0.0
    eta_t: float = 0.0

    @property
    def m_eff(self) -> float:
        return self.rot * self.m + (1.05 * self.m_train)

    @property
    def m_tot(self) -> float:
        return self.m + self.m_train

    @property
    def w_opt(self) -> float:
        return self.n_opt_rpm * 2 * math.pi / 60.0

    @property
    def w0(self) -> float:
        return 2.0 * self.w_opt

    @property
    def w_lock(self) -> float:
        return self.lock_frac * self.w_opt

    @property
    def i_ratio(self) -> float:
        """Overall turbine : axle speed ratio."""
        w_axle_design = self.v_design_mph * MPH / self.r_w
        return self.w_opt / w_axle_design

    @property
    def x_end(self) -> float:
        return self.lead_m + self.bank_m


def finalise(p: Params) -> Params:
    props = cycle_properties(p.cycle)
    return replace(p, q_heat=props["q"] * 1000.0, dh_s=props["dh_s"] * 1000.0,
                   eta_t=props["eta_t"])


# --------------------------------------------------------------------------
# Physics
# --------------------------------------------------------------------------
def mu_wr(v: float, p: Params) -> float:
    """Wheel-rail adhesion coefficient (design, dry) vs speed."""
    vk = max(v, 0.0) * 3.6
    return p.mu0 * (0.161 + 7.5 / (vk + 44.0)) / (0.161 + 7.5 / 44.0)


def f_adh(v: float, p: Params, mu_scale: float = 1.0) -> float:
    if p.flat_mu:
        return p.mu0 * p.m * G
    mu = mu_wr(v, p) * mu_scale
    return mu * p.m * G / (1.0 + 2.0 * mu * p.h_cog / p.wb_l)


def drive_full(v: float, p: Params):
    """Tractive force at the rail with full steam (phi = 1) and the turbine state."""
    if p.ideal_drive:
        f = p.eta_tr * p.cycle.p_shaft_w / max(v, 0.5)
        return f, False, p.w_opt, p.w_opt, p.cycle.p_shaft_w
    w_in = p.i_ratio * v / p.r_w
    slipping = w_in < p.w_lock
    w_t = p.w_lock if slipping else w_in
    nu = min(w_t / p.w0, 1.0)
    p_t = p.cycle.p_shaft_w * 4.0 * nu * (1.0 - nu)
    t_t = p_t / w_t
    f_full = p.eta_tr * t_t * p.i_ratio / p.r_w
    return f_full, slipping, w_t, w_in, p_t


def resist_mech(v: float, p: Params) -> float:
    a, b = RESIST_SETS[p.resist]
    k = p.m / M_REF                  # the coefficients are quoted for M_REF; the weight-dependent parts scale with mass
    a, b = a * (1.0 + A_MASS_SHARE * (k - 1.0)), b * k
    ramp = min(1.0, v / 0.5)         # avoid a discontinuity at standstill
    r = (a + b * v) * ramp
    if p.m_train > 0.0:
        r += p.m_train * G * (0.0015 + 3.0e-5 * v) * ramp   # coaches (assumed, unverified)
    return r


def resist_aero(v: float, p: Params) -> float:
    cda = p.cd * p.area
    if p.m_train > 0.0:
        cda += 2.4                                           # coaches (assumed, unverified)
    air = v + p.headwind
    return 0.5 * p.rho * cda * air * abs(air)


def intake_drag(v: float, p: Params, phi: float = 1.0) -> float:
    """Momentum of the air taken aboard, N: the burners' at throttle fraction phi, and the cooling and cab air."""
    fuel = phi * p.cycle.mdot_full * p.q_heat / (p.cycle.eta_boiler * p.cycle.lhv)
    return (fuel * p.air_per_fuel + p.air_extra_kg_s) * (v + p.headwind)


def grade_at(x: float, p: Params) -> float:
    return p.grade if p.lead_m <= x < p.lead_m + p.bank_m else 0.0


def rhs(_t: float, y, p: Params):
    x, v = y[0], max(y[1], 0.0)
    f_full, slip, w_t, w_in, _ = drive_full(v, p)
    fa = f_adh(v, p)
    gov = min(1.0, max(0.0, (p.v_cap - v) / p.dv_gov))
    f = gov * min(f_full, fa)
    phi = f / f_full if f_full > 0.0 else 0.0
    net = f - resist_mech(v, p) - resist_aero(v, p) - intake_drag(v, p, phi) + p.m_tot * G * grade_at(x, p)
    a = net / p.m_eff
    mdot = phi * p.cycle.mdot_full
    fuel = mdot * p.q_heat / (p.cycle.eta_boiler * p.cycle.lhv)
    qdot = 0.0
    if slip:
        qdot = (f * p.r_w / (p.eta_tr * p.i_ratio)) * (w_t - w_in)
    return np.array([v, a, mdot, fuel, qdot])


def rk4_step(f, t, y, dt, p):
    k1 = f(t, y, p)
    k2 = f(t + dt / 2, y + dt / 2 * k1, p)
    k3 = f(t + dt / 2, y + dt / 2 * k2, p)
    k4 = f(t + dt, y + dt * k3, p)
    return y + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


MILESTONES_MPH = (125.0, 126.0, 170.0)


def run_accel(p: Params, dt: float = 0.1, t_max: float = 900.0, record: bool = False,
              stop_at_mph: float | None = None) -> dict:
    """Explicit RK4 run from standstill.  Stops at end of bank, resource
    exhaustion, t_max, or (optionally) when stop_at_mph is first reached."""
    y = np.array([0.0, 0.0, 0.0, 0.0, 0.0])
    t = 0.0
    ev: dict[str, dict] = {}
    peak_v = 0.0
    traj = []
    status = "end of bank"
    slip_end_t = None
    lock_v = None
    heat_lock = 0.0
    peak_slip_w = 0.0
    max_wt = 0.0
    min_wt = 1e30
    f_adh_limited_until = None
    while True:
        v = y[1]
        if record:
            f_full, slip, w_t, w_in, p_t = drive_full(v, p)
            fa = f_adh(v, p)
            traj.append((t, y[0], v, min(f_full, fa), f_full, fa, slip, p_t))
        if v > 1.0:
            f_full, slip, w_t, w_in_, _ = drive_full(v, p)
            max_wt = max(max_wt, w_t)
            min_wt = min(min_wt, w_t)
            if slip:
                f_app = min(f_full, f_adh(v, p))
                peak_slip_w = max(peak_slip_w, f_app * p.r_w / (p.eta_tr * p.i_ratio)
                                  * (p.w_lock - w_in_))
            if not slip and slip_end_t is None:
                slip_end_t, lock_v, heat_lock = t, v, y[4]
            if f_adh(v, p) < f_full:
                f_adh_limited_until = v
        y_new = rk4_step(rhs, t, y, dt, p)
        t_new = t + dt
        for mph in MILESTONES_MPH:
            key = f"{mph:g}"
            vt = mph * MPH
            if key not in ev and y[1] < vt <= y_new[1]:
                a = (vt - y[1]) / (y_new[1] - y[1])
                ev[key] = dict(t=t + a * dt, x=y[0] + a * (y_new[0] - y[0]),
                               water=y[2] + a * (y_new[2] - y[2]),
                               fuel=y[3] + a * (y_new[3] - y[3]),
                               heat=y[4] + a * (y_new[4] - y[4]))
        y, t = y_new, t_new
        peak_v = max(peak_v, y[1])
        if y[2] >= p.water_kg:
            status = "WATER EXHAUSTED"
            break
        if y[3] >= p.fuel_kg:
            status = "FUEL EXHAUSTED"
            break
        if y[0] >= p.x_end:
            break
        if t >= t_max:
            status = "time limit"
            break
        if stop_at_mph is not None and y[1] >= stop_at_mph * MPH:
            status = f"stopped at {stop_at_mph:g} mph"
            break
    return dict(ev=ev, t_end=t, x_end=y[0], v_end=y[1], peak_v=peak_v, water=y[2],
                fuel=y[3], heat=y[4], status=status, traj=traj, lock_t=slip_end_t,
                lock_v=lock_v, heat_lock=heat_lock, peak_slip_w=peak_slip_w, w_t_max=max_wt, w_t_min=min_wt,
                adh_limited_until=f_adh_limited_until)


def run_accel_scipy(p: Params, v_stop_mph: float = 170.0) -> dict:
    """Cross-check: scipy RK45, max_step 0.1 s, event at v_stop_mph."""
    def ev_fn(t, y, p_):
        return y[1] - v_stop_mph * MPH
    ev_fn.terminal = True
    ev_fn.direction = 1.0
    sol = solve_ivp(rhs, (0.0, 900.0), [0.0, 0.0, 0.0, 0.0, 0.0], args=(p,),
                    method="RK45", max_step=0.1, rtol=1e-7, atol=1e-6, events=ev_fn)
    if sol.t_events[0].size:
        return dict(t=float(sol.t_events[0][0]), x=float(sol.y_events[0][0][0]))
    return dict(t=float("nan"), x=float("nan"))


# --------------------------------------------------------------------------
# Emergency braking
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class BrakeModel:
    delay_s: float = 2.0         # brake build-up (emergency application) delay
    wsp_eff: float = 0.90        # wheel-slide-protection efficiency on mu(v)
    f_cap_n: float = 30000.0     # disc/caliper capacity (>= adhesion limit at v->0)
    n_discs: int = 8             # axle-mounted ventilated discs, 2 per axle
    disc_mass_kg: float = 45.0   # heat-absorbing friction-ring mass per disc
    cp: float = 500.0            # J/(kg K), steel (constant: optimistic at 400+ C)
    t0_c: float = 20.0
    chute_cda: float = 2.5       # drag parachute Cd x area, m2 (0 = no parachute; assumed value, not a design)
    chute_delay_s: float = 3.0   # parachute deployment and filling time
    cd_max: float = 0.30         # most body drag credited when stopping: less drag means a longer stop,
                                 # so the 0.52 target is not allowed to shorten it


def run_brake(p: Params, bm: BrakeModel = BrakeModel(), v0_mph: float = 175.0,
              dt: float = 0.05) -> dict:
    """Level-track emergency brake: disc braking limited by wheel-rail adhesion
    (mu_brake = wsp_eff * mu(v), same load-transfer penalty), plus aerodynamic
    drag and mechanical rolling resistance.  Tractive power is cut at t = 0.
    An optional drag parachute adds its drag after bm.chute_delay_s (its pitching
    moment and any crosswind load are ignored)."""
    v = v0_mph * MPH
    x = t = e_disc = e_aero = e_roll = e_chute = 0.0
    ke0 = 0.5 * p.m_eff * v * v
    body = replace(p, cd=min(p.cd, bm.cd_max))
    while v > 0.05:
        fa = f_adh(v, p, bm.wsp_eff)
        fb = min(bm.f_cap_n, fa) if t >= bm.delay_s else 0.0
        r_aero, r_roll = resist_aero(v, body), resist_mech(v, p)
        f_chute = 0.5 * p.rho * bm.chute_cda * v * v if t >= bm.chute_delay_s else 0.0
        a = -(fb + r_aero + r_roll + f_chute) / p.m_eff
        v_new = max(v + a * dt, 0.0)
        v_mid = 0.5 * (v + v_new)
        x += v_mid * dt
        e_disc += fb * v_mid * dt
        e_aero += r_aero * v_mid * dt
        e_roll += r_roll * v_mid * dt
        e_chute += f_chute * v_mid * dt
        v, t = v_new, t + dt
        if t > 600.0:
            break
    per_disc = e_disc / bm.n_discs
    return dict(dist=x, time=t, ke_trans=0.5 * p.m * (v0_mph * MPH) ** 2, ke_eff=ke0,
                e_disc=e_disc, e_aero=e_aero, e_roll=e_roll, e_chute=e_chute, per_disc=per_disc,
                t_peak_c=bm.t0_c + per_disc / (bm.disc_mass_kg * bm.cp))


# --------------------------------------------------------------------------
# Reporting helpers
# --------------------------------------------------------------------------
def sp(v_ms: float) -> str:
    return f"{v_ms / MPH:6.1f} mph ({v_ms * 3.6:6.1f} km/h)"


def dist_s(x_m: float) -> str:
    return f"{x_m / MILE:5.2f} mi ({x_m / 1000:5.2f} km)"


def milestone_line(name: str, e: dict | None) -> str:
    if e is None:
        return f"  {name:<18} not reached"
    return (f"  {name:<18} t = {e['t']:6.1f} s   d = {dist_s(e['x'])}   "
            f"water {e['water']:6.1f} kg   fuel {e['fuel']:5.2f} kg")


def hdr(title: str) -> None:
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


def band_check(label: str, value: float, lo: float, hi: float, unit: str) -> str:
    if lo <= value <= hi:
        verdict = "inside band"
    else:
        edge = lo if value < lo else hi
        dev = (value - edge) / edge * 100.0
        verdict = f"OUTSIDE band by {dev:+.0f} % of nearest edge" + \
                  ("  (> 25 %: explain)" if abs(dev) > 25.0 else "  (<= 25 %)")
    return f"  {label:<34} {value:7.2f} {unit:<4} band {lo:g}-{hi:g}  -> {verdict}"


# --------------------------------------------------------------------------
# Report sections
# --------------------------------------------------------------------------
def report_plant(p: Params) -> dict:
    c = p.cycle
    props = cycle_properties(c)
    hdr("1. STEAM PLANT (IAPWS-IF97; self-check max rel. error "
        f"{selftest_iapws():.1e})")
    print(f"  Inlet           {c.p1_mpa*10:5.1f} bar, {c.t1_k-273.15:5.1f} C   "
          f"h1 = {props['h1']:7.1f} kJ/kg  s1 = {props['s1']:.4f} kJ/kgK  "
          f"(Tsat {props['tsat1_c']:.1f} C, superheat {c.t1_k-273.15-props['tsat1_c']:.0f} K)")
    print(f"  Exhaust         {c.p2_mpa*10:5.3f} bar (Tsat {props['ts2_c']:.1f} C)   "
          f"isentropic x = {props['x2s']:.4f}   h2s = {props['h2s']:7.1f} kJ/kg")
    print(f"  Isentropic drop {props['dh_s']:7.1f} kJ/kg      (spec: about 885)")
    print(f"  Turbine eta     {props['eta_t']*100:5.1f} %  implied by 895 kW at {c.mdot_full:.2f} kg/s "
          f"(spec: about 60 %)")
    print(f"  Specific steam consumption  {props['ssc']:.2f} kg/kWh  (spec: about 6.8, range 6-8)")
    print(f"  Feedwater 20 C  h_fw = {props['h_fw']:6.1f} kJ/kg (compressed liquid at "
          f"{c.p1_mpa*10:.1f} bar);  heat added q = {props['q']:7.1f} kJ/kg")
    print(f"  Heat into steam {props['q_steam_w']/1e6:5.2f} MW   (spec: about 5.45)")
    print(f"  Fuel input      {props['q_fuel_w']/1e6:5.2f} MW at {c.eta_boiler*100:.0f} % boiler eff.   "
          f"(spec: about 6.4)")
    print(f"  Bio-LPG flow    {props['fuel_kg_s']:.4f} kg/s at LHV {c.lhv/1e6:.0f} MJ/kg (spec: about 0.139)")
    print(f"  Endurance at full flow: water {p.water_kg/c.mdot_full/60:.1f} min "
          f"({p.water_kg:.0f} kg / {c.mdot_full} kg/s);  fuel {p.fuel_kg/props['fuel_kg_s']/60:.1f} min "
          f"({p.fuel_kg:.0f} kg).  Single-run vehicle, refilled between runs.")
    print(f"  Rail power at full: {c.p_shaft_w*p.eta_tr/1e3:.0f} kW  "
          f"(895 kW x {p.eta_tr:.2f}; spec: about 788 kW)")

    wall = coil_wall_estimate(c, props)
    print(f"\n  Coil wall estimate (INDICATIVE).  Tube OD {wall['od_mm']:.1f} mm, design pressure "
          f"{wall['p_design']:.2f} MPa (1.1 x working).")
    print("  Allowable stress S: lowest of TP316H / 321H / 347H in a supplier's article quoting ASME II-D.\n"
          "  SECONDARY SOURCE: NOT checked against the code tables.")
    print("     metal [C]   S [MPa]   t_min [mm]   t_nom needed [mm]")
    for t_c, s_mpa, t_min, t_nom, ok in wall["rows"]:
        print(f"     {t_c:7.0f}    {s_mpa:6.0f}    {t_min:8.2f}     {t_nom:8.2f}   "
              f"{'ok' if ok else 'more than'} {wall['wall_mm']:.1f} mm")
    print("     (t_nom includes 12.5 % mill tolerance, 12 % bend thinning and 0.3 mm wastage)")
    limit = f" (by these figures, up to about {wall['t_limit']:.0f} C metal)" if wall["t_limit"] else ""
    print(f"  Adopted tube {wall['od_mm']:.1f} x {wall['wall_mm']:.1f} mm: needs S >= {wall['s_needed']:.0f} MPa "
          f"at the design metal temperature{limit}.")
    print(f"  Steam velocity at the outlet (bore {wall['id_mm']:.1f} mm), {c.mdot_full/4:.3f} kg/s per boiler, "
          f"v = {props['v1']:.4f} m3/kg: {wall['vel_out']:.0f} m/s")
    print("  This is the outlet end.  The coil's own pressure drop (boiler_sizing.py) puts the feed end higher:")
    print("  check each section at its own pressure.")
    print("  NOTE: 450 C is the STEAM outlet.  Tube metal in the fired section runs hotter "
          "(assume +50 to +100 K);\n  creep/oxidation allowables at that metal temperature "
          "govern, not the 450 C figure.")
    return props


def report_drive(p: Params) -> None:
    hdr("2. DRIVE LINE: GEAR RATIO, TURBINE SPEED RANGE, STARTING CLUTCH")
    i = p.i_ratio
    v_lock = p.lock_frac * p.v_design_mph
    print(f"  Turbine peak-efficiency speed N_opt = {p.n_opt_rpm:,.0f} rpm "
          f"(zero-torque speed N0 = {2*p.n_opt_rpm:,.0f} rpm)")
    print(f"  Overall ratio turbine:axle = {i:.2f} : 1   "
          f"(N_opt reached at {p.v_design_mph:.0f} mph = {mph_to_kmh(p.v_design_mph):.0f} km/h)")
    ax170 = 170 * MPH / p.r_w * 60 / (2 * math.pi)
    print(f"  Axle speed at 170 mph = {ax170:.0f} rpm  (spec: about 1,588)")
    print(f"  Clutch slips below {v_lock:.0f} mph ({mph_to_kmh(v_lock):.0f} km/h): turbine held at "
          f"N_lock = {p.lock_frac*p.n_opt_rpm:,.0f} rpm ({p.lock_frac*100:.0f} % of N_opt, "
          f"{4*p.lock_frac/2*(1-p.lock_frac/2)*100:.0f} % of rated power available there)")
    print("  Locked-up turbine speed vs road speed (full throttle):")
    print("     road speed            turbine rpm   nu=N/N0   shaft power   rail force")
    for mph in sorted({0, 30, 60, round(v_lock, 1), 100, 125, 126, 150, 170, 175, 200}):
        v = mph * MPH
        f_full, slip, w_t, w_in, p_t = drive_full(v, p)
        rpm = w_t * 60 / (2 * math.pi)
        tag = "(slipping)" if slip else ""
        print(f"     {mph:5.0f} mph {mph*1.609344:5.0f} km/h   {rpm:9,.0f}   {w_t/p.w0:6.3f}  "
              f"{p_t/1e3:8.0f} kW  {f_full/1e3:7.1f} kN {tag}")
    print("  Without the clutch, turbine speed would be locked to road speed: at 30 mph the turbine "
          "would turn at\n  only "
          f"{i*30*MPH/p.r_w*60/(2*math.pi):,.0f} rpm, nu = {i*30*MPH/p.r_w/p.w0:.2f}, where it "
          "passes through shaft/rotor critical-speed ranges at low efficiency.")


def sweep_ratio(base: Params) -> tuple[list, list]:
    """Sweep v_design and lock_frac; objective = time to 170 mph (baseline case)."""
    v_list = (100, 110, 120, 130, 135, 140, 150, 160, 170, 180)
    l_list = (0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.65)
    out_v, out_l = [], []
    for v_d in v_list:
        r = run_accel(replace(base, v_design_mph=float(v_d)), record=False)
        e = r["ev"].get("170")
        out_v.append((v_d, e["t"] if e else float("nan"), e["x"] if e else float("nan"),
                      r["heat"] if e is None else e["heat"], r["peak_v"]))
    for lf in l_list:
        r = run_accel(replace(base, lock_frac=lf), record=False)
        e = r["ev"].get("170")
        out_l.append((lf, e["t"] if e else float("nan"), e["x"] if e else float("nan"),
                      e["heat"] if e else r["heat"], r["peak_v"]))
    return out_v, out_l


def report_sweep(base: Params) -> None:
    hdr(f"3. GEAR-RATIO / LOCK-UP SWEEP (baseline: Cd {base.cd:.2f}, {base.resist.upper()} resistance, uncapped)")
    out_v, out_l = sweep_ratio(base)
    i_of = lambda vd: replace(base, v_design_mph=float(vd)).i_ratio
    print(f"  Varying design speed (N_opt at that road speed), lock_frac = {base.lock_frac}:")
    print("    v_design   ratio    t170 [s]   d170 [mi]   clutch heat to 170 [MJ]   peak mph (bank)")
    for vd, t, x, q, pk in out_v:
        mark = "  <== selected" if abs(vd - base.v_design_mph) < 1e-9 else ""
        print(f"    {vd:6.0f}   {i_of(vd):6.2f}   {t:8.1f}   {x/MILE:8.2f}   {q/1e6:14.1f}"
              f"            {pk/MPH:7.1f}{mark}")
    print(f"  Varying lock-up fraction N_lock/N_opt, v_design = {base.v_design_mph:.0f} mph:")
    print("    lock_frac   lock-up mph   t170 [s]   d170 [mi]   clutch heat to 170 [MJ]")
    for lf, t, x, q, pk in out_l:
        mark = "  <== selected" if abs(lf - base.lock_frac) < 1e-9 else ""
        print(f"    {lf:7.2f}   {lf*base.v_design_mph:9.0f}   {t:8.1f}   {x/MILE:8.2f}   "
              f"{q/1e6:14.1f}{mark}")
    print("  Reading: a higher ratio (lower v_design) raises launch force and lets the clutch "
          "lock earlier but\n  pushes the turbine past N_opt at 170 mph; a lower ratio keeps the "
          "turbine near N_opt at speed but\n  starves the launch and lengthens the slip phase.")


def report_mission(p: Params) -> dict:
    hdr(f"4. BASELINE RUN: Cd {p.cd:.2f}, {p.resist.upper()} resistance, {p.v_cap / MPH:.0f} mph governor, "
        f"{p.lead_m / 1000:.1f} km level lead-in + {p.bank_m / MILE:.0f} mi at 1 in {1.0 / p.grade:.0f}")
    r = run_accel(p, record=True)
    for mph in MILESTONES_MPH:
        print(milestone_line(f"{mph:g} mph ({mph_to_kmh(mph):.1f} km/h)", r["ev"].get(f"{mph:g}")))
    print(f"  Peak speed      {sp(r['peak_v'])}")
    print(f"  Run status      {r['status']}   t = {r['t_end']:.0f} s, d = {dist_s(r['x_end'])}")
    print(f"  Totals (whole run to end of bank): water {r['water']:.1f} kg of {p.water_kg:.0f},  "
          f"Bio-LPG {r['fuel']:.2f} kg of {p.fuel_kg:.0f}")
    e170 = r["ev"].get("170")
    if e170:
        print(f"  Run actually used to reach 170 mph: {dist_s(e170['x'])} in {e170['t']:.0f} s "
              f"(+402 m timed section = {dist_s(e170['x']+402)})")
    # margins at milestones
    print("\n  Tractive and adhesion margins (full steam; level-track resistance, no grade assist):")
    print("    speed                F_avail    F_resist   tractive margin   F_adh    adhesion margin*")
    for mph in (60, 100, 125, 170, 175):
        v = mph * MPH
        f_full, *_ = drive_full(v, p)
        fa = f_adh(v, p)
        f_av = min(f_full, fa)
        rr = resist_mech(v, p) + resist_aero(v, p) + intake_drag(v, p)
        f_hold = max(rr, 1.0)
        print(f"    {mph:4.0f} mph {mph_to_kmh(mph):5.0f} km/h  {f_av/1e3:7.2f} kN  {rr/1e3:7.2f} kN   "
              f"{(f_av-rr)/rr*100:9.0f} %      {fa/1e3:6.2f} kN   {(fa/f_hold-1)*100:9.0f} %")
    print("    * adhesion margin = F_adh / F_to_hold_speed - 1 (headroom for wet/contaminated rail "
          "at that speed).")
    if p.air_per_fuel > 0.0 or p.air_extra_kg_s > 0.0:
        print(f"    F_resist includes the drag of taking air aboard at full firing: for the burners, the plant space "
              f"and the cab ({intake_drag(170 * MPH, p):.0f} N at 170 mph).")
    if r["adh_limited_until"] is not None:
        print(f"    Adhesion-limited (F_adh < power-limited force) up to {sp(r['adh_limited_until'])}; "
              f"usable adhesion at launch = {f_adh(0.0,p)/1e3:.2f} kN "
              f"(vs mu m g = {p.mu0*p.m*G/1e3:.2f} kN: load-transfer loss "
              f"{(1-f_adh(0.0,p)/(p.mu0*p.m*G))*100:.1f} %).")
    else:
        print("    Never adhesion-limited: the turbine torque at N_lock (not adhesion) limits "
              f"launch force to {drive_full(0.0,p)[0]/1e3:.1f} kN "
              f"against {f_adh(0.0,p)/1e3:.1f} kN of usable adhesion.")

    # starting clutch duty (taken from the run itself)
    t_slip, q_slip, peak = r["lock_t"], r["heat_lock"], r["peak_slip_w"]
    print(f"\n  Starting-clutch duty: slips for {t_slip:.1f} s up to {r['lock_v']/MPH:.0f} mph, "
          f"dissipating {q_slip/1e6:.2f} MJ; peak slip power {peak/1e3:.0f} kW; "
          f"mean {q_slip/max(t_slip,1e-9)/1e3:.0f} kW.")
    m_plate = 80.0
    print(f"  Adiabatic temperature rise for {m_plate:.0f} kg of steel plate/oil-cooled pack "
          f"(cp 500 J/kgK): {q_slip/(m_plate*500):.0f} K per launch; needs forced oil cooling and "
          f"a cool-down interval between runs.")
    print(f"  Turbine speed range during the run: {r['w_t_min']*60/(2*math.pi):,.0f} to "
          f"{r['w_t_max']*60/(2*math.pi):,.0f} rpm ({r['w_t_min']/p.w_opt:.2f} to "
          f"{r['w_t_max']/p.w_opt:.2f} x N_opt).")

    # profile excerpt
    print("\n  Profile excerpt:")
    print("     t [s]   d [km]   speed [mph | km/h]    F_rail [kN]   regime")
    marks = [0, 10, 20, 30, 40, 60, 80, 100, 120, 150, 180, 240, 300]
    k = 0
    for t_, x_, v_, f_av, f_full, fa, slip, p_t in r["traj"]:
        if k < len(marks) and t_ >= marks[k] - 1e-9:
            reg = "clutch slip" if slip else "locked"
            lim = "adhesion-limited" if fa < f_full else "power-limited"
            print(f"    {t_:6.0f}  {x_/1000:6.2f}   {v_/MPH:6.1f} | {v_*3.6:6.1f}      {f_av/1e3:8.2f}      "
                  f"{reg}, {lim}")
            k += 1

    # integrator cross-check
    sc = run_accel_scipy(p)
    if e170 and not math.isnan(sc["t"]):
        print(f"\n  Integrator cross-check at 170 mph: RK4 dt=0.1 s  t = {e170['t']:.2f} s, d = {e170['x']:.0f} m;  "
              f"scipy RK45  t = {sc['t']:.2f} s, d = {sc['x']:.0f} m  "
              f"(delta t = {sc['t']-e170['t']:+.2f} s, delta d = {sc['x']-e170['x']:+.0f} m)")
    return r


def report_sensitivity(base: Params, bm: BrakeModel = BrakeModel()) -> list:
    hdr("5. Cd AND RESISTANCE SENSITIVITY (uncapped, power-limited, run to end of bank)")
    print("   Cd    set     t125[s] d125[mi]  t126[s]  t170[s] d170[mi]  peak[mph] (km/h)  "
          "water@170 fuel@170 [kg]  brake175 [km]")
    rows = []
    for cd in (0.24, 0.30, 0.40, 0.52, 0.60):
        for rs in ("heavy", "light"):
            pp = replace(base, cd=cd, resist=rs)
            r = run_accel(pp, record=False)
            br = run_brake(pp, bm)
            e125, e126, e170 = (r["ev"].get(k) for k in ("125", "126", "170"))
            f = lambda e, k: (f"{e[k]:7.1f}" if e else "    n/r")
            fd = lambda e: (f"{e['x']/MILE:7.2f}" if e else "    n/r")
            w = f"{e170['water']:7.0f} {e170['fuel']:6.1f}" if e170 else "    n/r    n/r"
            print(f"  {cd:4.2f}  {rs:<6} {f(e125,'t')} {fd(e125)} {f(e126,'t')} {f(e170,'t')} {fd(e170)}"
                  f"   {r['peak_v']/MPH:7.1f} ({r['peak_v']*3.6:5.0f})   {w}       {br['dist']/1000:5.2f}")
            rows.append((cd, rs, r, br))
    print("  n/r = not reached on the 13 mi model bank.  Peaks above 175 mph exceed the design maximum "
          f"used for braking and structure.\n  brake175 credits no more than Cd {bm.cd_max:.2f} of drag, the "
          "cautious case for stopping, and "
          + ("includes the drag parachute." if bm.chute_cda > 0.0 else "has no parachute."))
    return rows


def report_plausibility(base: Params) -> None:
    # the bands were written for rev E's own body, drag figure and 20 t, so check the model there
    base = replace(base, cd=0.30, area=4.1, h_cog=0.794, air_per_fuel=0.0, air_extra_kg_s=0.0, m=20000.0)
    hdr(f"6. PLAUSIBILITY BANDS (crude rev E review; NOT targets), for rev E's body at its Cd {base.cd:.2f} and 20 t")
    r = run_accel(base, record=False)
    e125, e170 = r["ev"].get("125"), r["ev"].get("170")
    print(f"  Where the difference comes from (same Cd, {base.resist.upper()} resistance, grade and lead-in in "
          "every row):")
    print("     case                                                        t125 [s] d125 [mi]  "
          "t170 [s] d170 [mi]")
    cases = (("A: constant 788 kW at rail, flat mu 0.15 (bands' presumed basis)",
              replace(base, ideal_drive=True, flat_mu=True)),
             ("B: A + speed-dependent mu and load-transfer penalty",
              replace(base, ideal_drive=True)),
             ("C: B + turbine power curve and starting clutch (FULL MODEL)", base))
    for name, pc in cases:
        rc = run_accel(pc, record=False)
        a, b = rc["ev"].get("125"), rc["ev"].get("170")
        print(f"     {name:<58} {a['t']:7.1f}  {a['x']/MILE:7.2f}   {b['t']:7.1f}  {b['x']/MILE:7.2f}")
    print("  Full model against the bands:")
    if e125:
        print(band_check("125 mph: time", e125["t"], 55, 62, "s"))
        print(band_check("125 mph: distance", e125["x"] / MILE, 1.1, 1.3, "mi"))
    if e170:
        print(band_check("170 mph: time", e170["t"], 100, 130, "s"))
        print(band_check("170 mph: distance", e170["x"] / MILE, 3.0, 4.0, "mi"))
    print("  Case A reproduces the bands, so they assume constant rail power with flat adhesion.  The later "
          "full-model\n  times come from (B) adhesion falling with speed plus the load-transfer penalty, "
          "and (C) the turbine power\n  curve P = P_rated x 4nu(1-nu), launch force limited by turbine "
          "torque at N_lock, and clutch slip loss.")


def report_brake(p: Params, bm: BrakeModel = BrakeModel()) -> None:
    hdr("7. EMERGENCY BRAKING FROM 175 mph (level track)")
    b = run_brake(p, bm)
    print("  Brake model: 2.0 s application delay; then disc braking limited by wheel-rail adhesion "
          f"mu_b = {bm.wsp_eff:.2f} x mu(v)\n  (mu(0) = {p.mu0*bm.wsp_eff:.3f}, falling with speed), "
          "with the same load-transfer penalty 1/(1+2 mu h/L); disc capacity cap 30 kN;\n  plus "
          f"aerodynamic drag (Cd {min(p.cd, bm.cd_max):.2f}, A {p.area} m2; never more than {bm.cd_max:.2f}, the "
          f"cautious case) and mechanical rolling resistance ({p.resist.upper()} set).  "
          "No dynamic brake; turbine clutch open.")
    print(f"  Initial KE: {b['ke_trans']/1e6:.1f} MJ translational, {b['ke_eff']/1e6:.1f} MJ with "
          f"rotating inertia (+8 %)")
    print(f"  Stopping distance {dist_s(b['dist'])}   time {b['time']:.0f} s")
    print(f"  Energy split: discs {b['e_disc']/1e6:.1f} MJ, aerodynamic {b['e_aero']/1e6:.1f} MJ, "
          f"rolling {b['e_roll']/1e6:.1f} MJ")
    if bm.chute_cda > 0.0:
        no_chute = run_brake(p, replace(bm, chute_cda=0.0))
        print(f"  Drag parachute (CdA {bm.chute_cda:.1f} m2 assumed, out after {bm.chute_delay_s:.0f} s): takes "
              f"{b['e_chute']/1e6:.1f} MJ.  Without it (parachute failed): {dist_s(no_chute['dist'])}, "
              f"{no_chute['per_disc']/1e6:.2f} MJ per disc, ~{no_chute['t_peak_c']:.0f} C")
        for tag, mu0 in (("damp", 0.10), ("wet", 0.075)):
            q = replace(p, mu0=mu0)
            print(f"  {tag.capitalize()} rail (mu0 {mu0}): {dist_s(run_brake(q, bm)['dist'])} with the parachute, "
                  f"{dist_s(run_brake(q, replace(bm, chute_cda=0.0))['dist'])} without")
    print(f"  {bm.n_discs} discs ({bm.disc_mass_kg:.0f} kg friction ring each, cp {bm.cp:.0f} J/kgK): "
          f"{b['per_disc']/1e6:.2f} MJ per disc, adiabatic peak ~{b['t_peak_c']:.0f} C from "
          f"{bm.t0_c:.0f} C")
    print("  Lumped, adiabatic estimate: no conduction or cooling, constant cp, uniform heating.  "
          "Real peak surface\n  temperature is higher (hot bands, thermal gradients); a thermal "
          "disc model is required before design.")


def report_trailing(p: Params, tonnes: float = 240.0) -> None:
    hdr(f"8. OPTIONAL LOAD CASE: {tonnes:.0f} t TRAILING LOAD (INDICATIVE, NOT VERIFIED)")
    pp = replace(p, m_train=tonnes * 1000.0)
    r = run_accel(pp, record=False)
    print("  Coach resistance (assumed, unverified): 1.5 N/kN + 0.03 N/kN per m/s, plus an extra CdA of "
          "2.4 m2.\n  Adhesion still limited to the vehicle's own weight.  Same drive, 175 mph "
          "governor not applied.")
    for mph in MILESTONES_MPH:
        print(milestone_line(f"{mph:g} mph", r["ev"].get(f"{mph:g}")))
    print(f"  Peak speed {sp(r['peak_v'])};  status: {r['status']}, run to {dist_s(r['x_end'])}, "
          f"{r['t_end']:.0f} s, water {r['water']:.0f} kg, fuel {r['fuel']:.1f} kg")
    print("  Consequence: if the record body requires a 240 t train, Steam 170-PWR as specified is not "
          "a candidate\n  unless it can reach and hold the target speed with that load.  "
          "Treat as a first screen only.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--cd", type=float, default=Params.cd, help="drag coefficient")
    ap.add_argument("--set", dest="rset", choices=sorted(RESIST_SETS), default="heavy")
    ap.add_argument("--v-design", type=float, default=Params.v_design_mph)
    ap.add_argument("--lock-frac", type=float, default=Params.lock_frac)
    ap.add_argument("--no-sweep", action="store_true", help="skip the gear-ratio sweep")
    ap.add_argument("--trailing-t", type=float, default=240.0)
    ap.add_argument("--area", type=float, default=Params.area, help="frontal area, m2")
    ap.add_argument("--h-cog", type=float, default=Params.h_cog, help="centre-of-gravity height, m")
    ap.add_argument("--chute-cda", type=float, default=BrakeModel.chute_cda,
                    help="drag parachute Cd x area for the emergency stop, m2 (0 = none)")
    ap.add_argument("--no-intake-drag", action="store_true",
                    help="leave out the drag of the air taken aboard (burners, plant space and cab)")
    ap.add_argument("--headwind", type=float, default=0.0, help="wind against the vehicle along the track, m/s")
    args = ap.parse_args(argv)
    bm = BrakeModel(chute_cda=args.chute_cda)

    print("STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- stoke_bank_sim.py (rev E).  Preliminary concept study; not a "
          "certified design.")
    print("Numbers below are model outputs for the stated assumptions, not measurements.")
    base = finalise(Params(cd=args.cd, resist=args.rset, v_design_mph=args.v_design,
                           lock_frac=args.lock_frac, area=args.area, h_cog=args.h_cog,
                           air_per_fuel=0.0 if args.no_intake_drag else Params.air_per_fuel,
                           air_extra_kg_s=0.0 if args.no_intake_drag else Params.air_extra_kg_s,
                           headwind=args.headwind))
    if args.headwind:
        print(f"Wind along the track: {args.headwind:+.1f} m/s against the vehicle (the design case is still air)")
    if ((args.area, args.h_cog, args.chute_cda) != (Params.area, Params.h_cog, BrakeModel.chute_cda)
            or args.no_intake_drag):
        print(f"Vehicle overrides: frontal area {args.area:.2f} m2 (default {Params.area}), CoG height "
              f"{args.h_cog:.3f} m (default {Params.h_cog}), drag parachute CdA {args.chute_cda:.1f} m2, "
              f"intake drag {'left out' if args.no_intake_drag else 'included'}")
    report_plant(base)
    report_drive(base)
    if not args.no_sweep:
        report_sweep(base)
    mission = replace(base, v_cap=175.0 * MPH)
    r = report_mission(mission)
    rows = report_sensitivity(base, bm)
    report_plausibility(base)
    report_brake(base, bm)
    report_trailing(base, args.trailing_t)
    hdr(f"SUMMARY (baseline: Cd {base.cd:.2f}, {base.resist.upper()} resistance)")
    r_unc = run_accel(base, record=False)
    for mph in MILESTONES_MPH:
        e = r_unc["ev"].get(f"{mph:g}")
        if e:
            print(f"  {mph:g} mph ({mph_to_kmh(mph):.1f} km/h): t = {e['t']:.1f} s, "
                  f"d = {e['x']/MILE:.2f} mi ({e['x']/1000:.2f} km)")
        else:
            print(f"  {mph:g} mph: not reached")
    flat = run_accel(replace(base, grade=0.0))["ev"]
    print("  Water used and the same run on level track (no gradient):")
    for mph in ("126", "170"):
        down, level = r_unc["ev"].get(mph), flat.get(mph)
        if down and level:
            print(f"    {mph} mph: down the bank {down['water']:.0f} kg of water;  level track t = {level['t']:.1f} s, "
                  f"d = {level['x']/1000:.2f} km, {level['water']:.0f} kg of water")
    kg_lb = 2.20462262
    e170 = r_unc["ev"].get("170")
    if e170:
        print(f"  To 170 mph: water {e170['water']:.0f} kg ({e170['water']*kg_lb:.0f} lb), Bio-LPG "
              f"{e170['fuel']:.1f} kg ({e170['fuel']*kg_lb:.0f} lb); run actually used {dist_s(e170['x'])}"
              f" (+402 m timed section = {dist_s(e170['x']+402)})")
    print(f"  Peak speed with the 175 mph governor:            {sp(r['peak_v'])}")
    print(f"  Peak speed over the 13 mi model bank (uncapped): {sp(r_unc['peak_v'])}")
    v170 = 170.0 * MPH
    f_av170 = min(drive_full(v170, base)[0], f_adh(v170, base))
    rr170 = resist_mech(v170, base) + resist_aero(v170, base) + intake_drag(v170, base)
    print(f"  At 170 mph, level track: tractive margin {(f_av170-rr170)/rr170*100:.0f} % "
          f"({f_av170/1e3:.2f} kN against {rr170/1e3:.2f} kN; {f_av170*0.2248089:,.0f} lbf against "
          f"{rr170*0.2248089:,.0f} lbf); adhesion margin {(f_adh(v170, base)/rr170-1)*100:.0f} %")
    b = run_brake(base, bm)
    print(f"  Emergency stop from 175 mph (dry): {dist_s(b['dist'])} in {b['time']:.0f} s; "
          f"{b['per_disc']/1e6:.2f} MJ per disc, adiabatic peak ~{b['t_peak_c']:.0f} C")
    if bm.chute_cda > 0.0:
        nc = run_brake(base, replace(bm, chute_cda=0.0))
        print(f"    with the drag parachute; without it {dist_s(nc['dist'])}, ~{nc['t_peak_c']:.0f} C")
    print(f"  Vehicle: {base.m:,.0f} kg ({base.m*kg_lb:,.0f} lb) operating mass; "
          f"endurance at full flow: water {1200.0/base.cycle.mdot_full/60:.1f} min, fuel "
          f"{base.fuel_kg/cycle_properties(base.cycle)['fuel_kg_s']/60:.1f} min (single-run vehicle)")
    print("  Not modelled: aerodynamic lift, crosswind, curves, bogie hunting, boiler warm-up, "
          "turbine inertia and\n  clutch dynamics, wet rail, and track-circuit shunting.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
