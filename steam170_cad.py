#!/usr/bin/env python3
"""
steam170_cad.py  --  Steam 170-PWR (Power-to-Weight Ratio) parametric CAD (CadQuery), rev E

Preliminary open-source concept study.  NOT a certified design.  No affiliation
with, or endorsement by, any railway operator, manufacturer or heritage body.
The body is an original streamlined casing (smooth sides, skirts down to 0.20 m, a belly pan, a teardrop canopy and
removable end caps over the buffers and draw hooks), defined in casing_geometry.py and described in CASING.md.
Cab variant: raised cockpit canopy, longer ends with crush zones and space allowances for safety systems
(see CAB_VARIANT.md).  The earlier wedge-nose shell is still here and is built with --body legacy.

Run:
    python steam170_cad.py                 # checks, mass/CoG report, build, export
    python steam170_cad.py --skip-build    # checks and mass report only (no CadQuery needed)
    python steam170_cad.py --body legacy   # build the earlier wedge-nose shell instead of the casing
    python steam170_cad.py --emit-scad steam170.scad   # regenerate the OpenSCAD file
    python steam170_cad.py --check-scad steam170.scad  # verify the .scad param block

Outputs (current directory): Steam170_PWR_assembly.step, Steam170_PWR_assembly.stl, and an optional
Steam170_PWR_assembly.glb (named, coloured parts for steam170_blender.py; a failure of the
optional GLB export does not change the exit code).

Units: SI in the parameter block (metres, kilograms).  CadQuery geometry and the
exported files are in millimetres.  +x is toward the cab end, z is above railhead.

Single source of truth: the PARAMETER BLOCK below and the solid definitions that
follow it.  Every solid is declared with arithmetic expressions of the named
parameters, so the same text is evaluated here and emitted into steam170.scad.

Checks that fail loudly (exit code 2, nothing is built):
  * every body-mounted solid vs the bogie keep-out (section 5.1);
  * pairwise clearance >= CLR (20 mm) between all placed solids that are not bonded
    (zero-clearance contact counts as a failure);
  * wheel/disc cylinders vs body solids (true circle distance, not just AABB);
  * placed equipment inside the shell envelope (the earlier shell, which the casing contains);
  * placed equipment inside the casing, the bogies clear of its skirts on an 80 m curve, the parachute canister
    inside the rear cap, and no roof opening under the canopy fairing (casing_geometry.py);
  * the yaw dampers and their brackets clear of the bogie turned, swayed and moved up and down (casing_geometry.py);
  * both crew boxes clear of the floor, canopy, side walls and fire bulkhead, with a 1.88 m seated
    figure inside them and helmet headroom;
  * nothing but structure, crash absorbers and the parachute canister inside the end crush zones;
  * the water tank (less its flange pockets) holds the water, and the ballast pocket holds the
    lead at 92 % fill;
  * every mass item's centre of gravity inside its host solids;
  * longitudinal CoG within 1.5 mm of zero, bogie loads within 25 kg of half the operating mass (10,700 kg).
"""
from __future__ import annotations

import argparse
import fnmatch
import math
import sys
from dataclasses import dataclass

if __name__ == "__main__":
    # casing_geometry.py imports this file by name; without this it would load a second copy of the running script
    sys.modules.setdefault("steam170_cad", sys.modules[__name__])

# ============================================================================
# --- PARAM BLOCK BEGIN ---   (simple "NAME = expression  # comment" lines only)
# ============================================================================
# Reference track
GAUGE = 1.435            # standard gauge, m
RAIL_HEAD_W = 0.070      # m
RAIL_H = 0.150           # m (shown below railhead)
RAIL_LEN = 18.0          # m, reference length (the casing with its end caps is 12.9 m long)
# Vehicle envelope
BODY_L = 9.50            # shell length, m (cab variant: 0.475 m added at each end for crush zones)
BODY_W = 2.28            # overall width, m
BODY_H = 2.10            # height above rail at the top of the cockpit canopy, m
LOA = 10.70              # length over buffers, m
HALF_L = BODY_L / 2      # body end, x = +/-4.75
# Bogies and wheels
BOGIE_X = 2.8            # bogie centres at x = +/-BOGIE_X
WB = 2.2                 # bogie wheelbase
WHEEL_R = 0.457          # 914 mm wheel
FLANGE_H = 0.028         # flange height beyond the tread
WHEEL_BB = 1.360         # back-to-back
TREAD_W = 0.135          # tread width
FLANGE_T = 0.030         # flange thickness
AXLE_R = 0.090
AXLE_HALF = 0.950        # axle half length
AXLE_IN = BOGIE_X - WB / 2    # inner axle x = 1.7
AXLE_OUT = BOGIE_X + WB / 2   # outer axle x = 3.9
WHEEL_Y0 = WHEEL_BB / 2       # inner wheel face, 0.680
WHEEL_Y1 = WHEEL_Y0 + TREAD_W # outer wheel face, 0.815
FLANGE_R = WHEEL_R + FLANGE_H
# Packaging rules (section 5.1)
KEEP_Z = 0.98            # body-mounted solids may not go below this inside a bogie keep-out
KEEP_HALF = WB / 2 + WHEEL_R  # keep-out half length about each bogie centre = 1.557
CLR = 0.020              # minimum clearance between placed solids, m
# Wheel and axle detail (revolved profiles; every point lies inside the tread/flange and axle envelopes)
AXLE_BODY_R = 0.080      # axle body radius between the seats
AXLE_JOURNAL_R = 0.066   # journal radius inside the axlebox
WHEEL_RIM_IN = 0.395     # rim underside radius
WHEEL_HUB_R = 0.170      # hub boss outer radius
WHEEL_HUB_Y0 = 0.705     # hub boss inner face
WHEEL_HUB_Y1 = 0.800     # hub boss outer face
WHEEL_WEB_T = 0.032      # web thickness at the rim
WHEEL_WEB_TH = 0.050     # web thickness at the hub
TREAD_TAPER = 0.05       # 1:20 tread cone: radius falls 1 mm per 20 mm toward the outer face (simplified, not a verified profile)
# Bogie details (illustrative: springs and dampers are drawn for packaging, not sized)
AXLEBOX_L = 0.250
AXLEBOX_Y0 = 0.830
AXLEBOX_Y1 = 0.980
AXLEBOX_Z0 = 0.332
AXLEBOX_Z1 = 0.582
AXLEBOX_CAP_R = 0.075    # journal end-cap radius
AXLEBOX_CAP_L = 0.030    # end-cap length, outboard of the box body
PSPR_L = 0.220           # primary spring envelope length: two coils side by side
PSPR_Y0 = 0.860
PSPR_Y1 = 0.960
PSPR_Z1 = 0.700
PSPR_RW = 0.008          # primary coil wire radius
PSPR_TURNS = 5           # primary coil turns drawn
PDAMP_X = 0.147          # primary damper offset from the axle line, toward the bogie centre
PDAMP_R = 0.022          # damper body radius
PDAMP_ROD_R = 0.010      # damper rod radius
PDAMP_Y = 0.910          # damper y (under the side frame)
PDAMP_Z0 = 0.470         # damper foot height
SFRAME_HL = 1.400        # bogie side-frame half length
SFRAME_Y0 = 0.860
SFRAME_Y1 = 0.960
SFRAME_Z0 = 0.700
SFRAME_Z1 = 0.880        # raised centre section carries the bolster
BOLSTER_HL = 0.200
BOLSTER_Y = 0.860
BOLSTER_Z0 = 0.780
BOLSTER_Z1 = 0.880
BOLSTER_CH = 0.020       # bolster section chamfer
SSPR_DX = 0.120          # secondary coil offset from bogie centre (on the bolster)
SSPR_HL = 0.050
SSPR_Y0 = 0.550
SSPR_Y1 = 0.650
SSPR_Z0 = 0.880
SSPR_Z1 = KEEP_Z         # coils bear on the deck underside
SSPR_RW = 0.007          # secondary coil wire radius
SSPR_TURNS = 3           # secondary coil turns drawn
FD_HL = 0.200            # final drive housing half length
FD_HW = 0.250
FD_Z0 = 0.257
FD_Z1 = 0.657
FD_BORE_R = 0.085        # housing bore (clears the 0.080 axle body)
FD_END_R = 0.125         # housing end-bell radius
FD_STUB_R = 0.085        # pinion housing stub radius
FD_STUB_L = 0.100        # pinion housing stub length
SHAFT_R = 0.053          # cardan shaft radius, axis at axle height (top 0.510 m keeps 20 mm under the clutch)
DISC_R = 0.300
DISC_Y0 = 0.300
DISC_Y1 = 0.340
DISC_HUB_R = 0.150       # disc hub radius
DISC_RING_R = 0.205      # friction ring inner radius
DISC_WEB = 0.010         # web is this much thinner on each side
CAL_HL = 0.070           # brake calliper half length (along x)
CAL_Y0 = 0.270
CAL_Y1 = 0.370
CAL_Z0 = 0.620
CAL_Z1 = 0.790
CAL_SLOT = 0.005         # calliper slot clearance each side of the disc
# Yaw dampers (BOGIE_HUNTING.md): one under each side frame, between the wheels, from a bracket under the floor at the
# bogie centre to a lug on the side frame.  Only the diameter comes from a maker's list; nothing is sized or designed.
YDAMP_Y = 0.940          # damper axis, either side of the centre line
YDAMP_Z = 0.575          # damper axis height
YDAMP_R = 0.060          # dust cover radius: 120 mm across, the largest yaw damper one maker lists
YDAMP_ROD_R = 0.030      # rod radius
YDAMP_EYE = 0.750        # mounting eye to mounting eye
YDAMP_EYE_R = 0.045      # eye radius
YDAMP_EYE_HW = 0.035     # eye half width
YDAMP_COVER_L = 0.470    # dust cover reaches this far from the bracket's eye
YDAMP_END = 0.050        # envelope past each eye
YBRK_HL = 0.075          # bracket half length along the vehicle
YBRK_Y0 = 1.030          # bracket leg inner face: outside the side frame with the bogie swayed
YBRK_Y1 = 1.085          # bracket leg outer face: inside the skirts
YLUG_HL = 0.050          # lug half length
YLUG_Y0 = 0.900          # lug inner face (its outer face is the side frame's)
# Chassis (steel ladder, stepped deck)
HS_T = 0.080             # headstock thickness
HS_HW = 0.950
HS_Z1 = 1.300
DECK_HW = 1.100
DECK_Z1 = 1.000          # deck top over the bogies
DECK_X0 = 1.260          # deck starts beyond the well
GIRD_X = 1.220           # girder half length (inside the well, < 1.243)
GIRD_Y0 = 1.040
GIRD_Y1 = 1.100
GIRD_Z0 = 0.200
RUNG_Z0 = 0.200
RUNG_Z1 = 0.280
RUNG1_X0 = -1.100
RUNG1_X1 = -0.900
RUNG2_X0 = 0.300
RUNG2_X1 = 0.400
# Buffers and couplers (UK oval buffers, centres about 1.753 m apart: confirm)
BUF_Y = 0.876
BUF_Z = 1.050            # nominal buffer centre height above rail
BUF_CASING_L = 0.400     # round casing, fixed to the headstock (r = 0.070 keeps its underside at the 0.98 m keep-out line)
BUF_CASING_HW = 0.070
BUF_CASING_HZ = 0.070
BUF_RAM_L = 0.125        # plunger, shown extended
BUF_RAM_HW = 0.050
BUF_RAM_HZ = 0.050
BUF_HEAD_L = 0.075       # oval head: 0.370 wide x 0.280 high
BUF_HEAD_HW = 0.185
BUF_HEAD_HZ = 0.140
BUF_HEAD_PLATE = 0.035   # flat plate thickness; the rest of the head length is the domed face
BUF_FACE_K = 0.92        # face ellipse scale against the plate
COUPLER_L = 0.425
COUPLER_HW = 0.060
COUPLER_Z0 = 1.000
COUPLER_Z1 = 1.120
COUPLER_ZC = (COUPLER_Z0 + COUPLER_Z1) / 2
# Boilers: two casings side by side, 2.34 x 0.89 x 0.64 each, holding two once-through coils apiece (spec: four units in
# a 1.6 x 1.8 x 0.64 block at x = -0.90, which leaves no room for a burner).  A gas-tight dividing wall across the middle
# of each casing gives every boiler its own sealed chamber, so a burner that goes out cannot fill a space that its
# neighbour is firing into.  Along x from each end: insulation, burner box, flame space, tube banks, its own gas outlet,
# then the dividing wall.  Each burner covers the end, floor and both sides of its flame space; the roof of that space
# is an explosion relief panel venting through the body roof.
BOIL_CX = -0.51
BOIL_CZ = 1.34
BOIL_W = 1.8
BOIL_H = 0.64
BOIL_INS = 0.05          # casing and insulation thickness
BURN_D = 0.06            # air-and-gas box behind each burner face
FLAME_L = 0.40           # flame space between the end burner and the first tube row
BANK_L = 0.60            # tube bank depth along the gas flow (boiler_sizing.py)
OUTLET_L = 0.12          # the two gas outlets of a casing together with the dividing wall between them
DIV_T = 0.02             # dividing wall: double skin with insulation
BOIL_L = 2.34            # = 2 x (BOIL_INS + BURN_D + FLAME_L + BANK_L) + OUTLET_L
FACE_W = 0.65            # tube bank width (along the tubes, across the vehicle) and height
FACE_H = 0.40
# Combustion air: a fan each side beside the turbine draws through a side grille and feeds a duct running back past
# both burners of that casing.  Flue: its own passage through the roof for each boiler.  LPG vaporiser behind the shield.
FAN_X0 = 1.15
FAN_X1 = 1.65
FAN_Y0 = 0.55
FAN_Y1 = 1.08
FAN_Z0 = 1.10
FAN_Z1 = 1.55
AIRD_X0 = -1.66
AIRD_Y0 = 0.92
AIRD_Y1 = 1.08
AIRD_Z0 = 1.30           # high enough to leave room below for the gas pipe sleeve
AIRD_Z1 = 1.64
GRILLE_X0 = 1.17         # air intake grille, flush in the body side
GRILLE_X1 = 1.63
GRILLE_Z0 = 1.14
GRILLE_Z1 = 1.52
VAP_X0 = -2.22
VAP_X1 = -1.94
VAP_HW = 0.35
VAP_Z0 = 1.05
VAP_Z1 = 1.40
# Gas safety: a valve unit above the vaporiser (for each burner two shut-off valves in series with a vent between, plus
# the controls and detectors) and a ventilated sleeve carrying the gas pipes along the cool outer side, under the air duct.
GASV_X0 = -2.22
GASV_X1 = -1.94
GASV_HW = 0.35
GASV_Z0 = 1.43
GASV_Z1 = 1.62
GASL_X0 = -1.98          # sleeve from beside the valve unit forward to the front burner
GASL_X1 = 0.62
GASL_Y0 = 0.95
GASL_Y1 = 1.01
GASL_Z0 = 1.23
GASL_Z1 = 1.27
GSTUB_X1 = -1.92         # cross-piece from beside the vaporiser out to the sleeve
GSTUB_Y0 = 0.38
# Turbine 0.8 x 0.5 x 0.5 at (+1.45, 1.30)
TURB_CX = 1.45
TURB_CZ = 1.30
TURB_L = 0.8
TURB_W = 0.5
TURB_H = 0.5
# Clutch and F/R box (spec 0.5 long, 0.48 used so a 20 mm coupling gap exists to the gearbox)
CLUT_CX = 0.97
CLUT_CZ = 0.78
CLUT_L = 0.48
CLUT_W = 0.6
CLUT_H = 0.5
# Reduction gearbox (spec 0.7 long, 0.68 used for the same reason)
GBOX_CX = 0.37
GBOX_CZ = 0.70
GBOX_L = 0.68
GBOX_W = 0.8
GBOX_H = 0.6
# Split feedwater tank: two units flanking a drive-line tunnel
TANK_X0 = -1.22
TANK_X1 = -0.02
TANK_Z0 = 0.30
TANK_Z1 = 1.00
TUNNEL_W = 0.40
TANK_UNIT_W = 0.80       # spec 0.75; widened so the split tank holds 1,200 kg (40 mm to the girder)
# Wheel-flange relief pocket in the wheel-side (x = TANK_X0) face of each tank unit: depth into the tank and top of the
# pocket.  The flange tip reaches 5 mm past the spec face, so the pocket must be >= 25 mm deep; its width is the flange
# thickness plus 2 x CLR, centred on the flange.
TANK_RELIEF_D = 0.030
TANK_RELIEF_Z1 = 0.62
# LPG tanks 0.9 x 1.6 x 0.34 at (-3.40, 1.20); spec x = -3.70, moved forward to balance the cab end, which also
# puts more structure between them and the tail
LPG_CX = -3.40
LPG_CZ = 1.20
LPG_L = 0.9
LPG_W = 1.6
LPG_H = 0.34
# Air brake equipment 0.4 x 1.8 x 0.4 at (+2.10, 1.25)
ABRK_CX = -2.64          # air brake equipment at the back, over the fire bottles (2.10 before the safety kit): it
ABRK_CZ = 1.53           # balances the crush nose and roll hoops, and being near the gas needs a spark-proof motor
ABRK_L = 0.4
ABRK_W = 1.8
ABRK_H = 0.4
# Front ballast pocket (lead): x 1.04..1.20, z 0.225..0.375 (short: the safety systems took most of the ballast)
BAL_X0 = 1.04
BAL_X1 = 1.20
BAL_W = 2.0              # spec 1.8; widened so the lead fits at 92 % fill (40 mm to the girders)
BAL_Z0 = 0.225
BAL_Z1 = 0.375
# Instrumentation, train protection and event recorder: two racks in the cab, outboard of the crew
INS_X0 = 2.45            # clear of the main roll hoop
INS_X1 = 3.32
INS_Y0 = 0.67
INS_Y1 = 0.97
INS_Z0 = 1.02
INS_Z1 = 1.26            # under the side exits; part of the equipment moved to the back (protect_*)
# Cab: raised floor (floor top 1.00 m), crew in reclined bucket seats under a raised canopy
CAB_X0 = 2.36            # cab face of the fire bulkhead
CAB_X1 = 4.05            # front of the survival cell (footwell); 4.00 before the seats moved 6 cm forward
CAB_HW = 1.00
CAB_Z0 = 1.02
CAB_Z1 = 1.46
# Crew boxes, one set each side, back to front: trunk and head, thigh, shank, foot
CREW_Y0 = 0.08
CREW_Y1 = 0.64
CREW_Z0 = 1.04           # seat surface
CREW_B_X0 = 2.45         # seats 6 cm forward for the head restraints
CREW_B_X1 = 3.21
CREW_B_Z1 = 2.02
CREW_T_X1 = 3.58
CREW_T_Z1 = 1.49
CREW_S_X1 = 3.90
CREW_S_Z1 = 1.43
CREW_F_X1 = 4.05
CREW_F_Z1 = 1.33
# Thermal shield (behind boilers), battery and pump/pipe lanes beside the boilers
SHLD_X0 = -1.90
SHLD_X1 = -1.70
SHLD_HW = 0.92
SHLD_Z0 = 1.02
SHLD_Z1 = 1.66
LANE_Y0 = 0.95
LANE_Y1 = 1.09
LANE_Z0 = 1.02
LANE_Z1 = 1.20
BATT_X0 = -2.20
BATT_X1 = -1.60
PUMP_X0 = -1.44          # -0.40 to -0.04 before the safety kit, whose weight is mostly at the front
PUMP_X1 = -1.08
# Cooling and ventilation (COOLING.md): space allowances, not designs.  Oil cooler and oil pump beside the reduction
# gearbox; fans for the plant space (in at the front, out low at the back), the cab and the battery
OILC_X0 = 0.08
OILC_X1 = 0.52
OILC_Y0 = 0.45
OILC_Y1 = 0.75
OILC_Z0 = 0.55
OILC_Z1 = 0.85
OILP_X0 = 0.35
OILP_X1 = 0.65
OILP_Y0 = -0.72
OILP_Y1 = -0.48
OILP_Z0 = 0.45
OILP_Z1 = 0.70
PFAN_X0 = 1.95           # plant-space air fans, above the air brake equipment, each behind a side vent
PFAN_X1 = 2.27
PFAN_Y0 = 0.70
PFAN_Y1 = 1.05
PFAN_Z0 = 1.49
PFAN_Z1 = 1.77
CFAN_X0 = 3.40           # cab fresh air fans, outboard of the crew's legs
CFAN_X1 = 3.70
CFAN_Y0 = 0.75           # outboard of the front roll hoop
CFAN_Y1 = 0.95
CFAN_Z0 = 1.05
CFAN_Z1 = 1.25
BFAN_X0 = -1.58          # outside air for the battery, which sits at the warm end of the plant space
BFAN_X1 = -1.46
BFAN_Y0 = 0.97
BFAN_Y1 = 1.08
BFAN_Z0 = 1.04
BFAN_Z1 = 1.18
POUT_X0 = -4.05          # side louvres where the plant-space air leaves, behind the LPG tanks
POUT_X1 = -3.90
POUT_Z0 = 1.04
POUT_Z1 = 1.20
# Shell (original wedge nose, tapered tail), exhaust duct, skirts, glazing
SHELL_T = 0.030          # wall, measured along y and z (about 21 mm normal to the 46 degree nose chamfer)
ROOF_FULL_Z = 1.88
ROOF_TAIL_Z = 1.50       # roof height at the tail end
ROOF_NOSE_Z = 1.30       # roof height at the nose tip
X_TAIL_TAPER = -3.00     # tail roof/plan taper starts here
X_NOSE_TAPER = 3.00      # nose roof/plan taper starts here (a longer, shallower nose)
HW_FULL = 1.14           # half width, BODY_W/2
X_TAIL_CH = -3.60        # tail plan chamfer starts here (after the gentle taper)
HW_TAIL_CH = 1.10        # half width where the tail chamfer starts
HW_TAIL = 0.90           # half width at the tail end face
X_NOSE_CH = 4.30         # nose plan chamfer starts here (clear of the cab front, x 4.00)
HW_NOSE_CH = 1.04        # half width where the nose chamfer starts
HW_NOSE = 0.70           # half width at the nose end face (about 46 degree corner chamfer)
DECK_EDGE = 0.010        # deck outline inset from the shell skin
SKIRT_Y0 = 1.10
SKIRT_Y1 = 1.14
SKIRT_Z0 = 0.20
DUCT_X0 = 1.30           # turbine exhaust, 0.3 x 0.3 m (was 0.2 x 0.2), up through the canopy fairing
DUCT_X1 = 1.60
DUCT_HW = 0.15
DUCT_Z0 = 1.57
DUCT_Z1 = 1.98           # its mouth, at the canopy skin
GLASS_T = 0.008
WS_X0 = 3.34             # windscreen on the sloping front of the cockpit canopy
WS_X1 = 4.00
WS_HW = 0.62
SW_X0 = 2.45             # lower side windows in the body side
SW_X1 = 3.10
SW_Z0 = 1.48
SW_Z1 = 1.72
# Cockpit canopy: a narrow raised roof over the two crew, faired into the body roof
CAN_HW = 0.80            # half width
CAN_Z = 2.10             # top
CAN_X0 = 1.75            # rear fairing leaves the body roof here
CAN_X1 = 2.35            # full height from here
CAN_X2 = 3.30            # front face starts here
CAN_X3 = 4.15            # front face runs down into the nose roof
CAN_Z3 = 1.45
CSW_X0 = 2.50            # canopy side windows
CSW_X1 = 3.25
CSW_Z0 = 1.91
CSW_Z1 = 2.03
HATCH_X0 = 2.42          # escape hatch panel in the canopy top
HATCH_X1 = 3.22
HATCH_HW = 0.68
HEAD_CLR = 0.075         # least helmet headroom allowed
# Safety systems: the envelopes are space allowances, not designs
BKHD_X0 = 2.32           # fire and blast bulkhead between the plant and the cab
BKHD_X1 = 2.34
BKHD_HW = 0.95
BKHD_Z0 = 1.02
BKHD_Z1 = 1.85
BKHD_TOP_HW = 0.72       # its upper part, inside the canopy
BKHD_TOP_Z1 = 2.03
CRUSH_X0 = 4.07          # crash absorbers run from here to the headstock, at both ends
CRUSH_Y0 = 0.45
CRUSH_Y1 = 0.65
CRUSH_Z0 = 1.02
CRUSH_Z1 = 1.22
FIRE_X0 = -2.88          # fire suppression bottles and crew breathing air
FIRE_X1 = -2.34
FIRE_HW = 0.50
FIRE_Z0 = 1.02
FIRE_Z1 = 1.30
CHUTE_X0 = -6.55         # drag parachute canister in the rear end cap (it comes off with the cap); was x -4.64 to -4.40
CHUTE_X1 = -6.31
CHUTE_HW = 0.25
CHUTE_Z0 = 0.67          # the cap's tail face is only 0.45 m high, so the canister sits lower than before (z 1.12 to 1.38)
CHUTE_Z1 = 0.93
VENT_X0 = -0.10          # boiler safety-valve vent through the roof, clear of the flue slots
VENT_X1 = 0.10
VENT_HW = 0.08
VENT_Z0 = 1.68
# safety kit (SAFETY.md, F1_COCKPIT.md, REAR_CAB.md): space and weight allowances; nothing is sized or designed
HOOP_T = 0.07            # section of the roll hoops and halo bars
HOOP_Y0 = 0.66           # hoop legs and side bars, outboard of each seat
HOOP_Y1 = 0.73
HOOP_X0 = 2.36           # main roll hoop, between the fire bulkhead and the heads
HOOP_Z1 = 2.03
HOOPF_X0 = 3.52          # front hoop, over the knees
HOOPF_Z1 = 1.62
HALO_X1 = 2.95           # halo bars: level to here, then down to the front hoop
HALO_X2 = 3.25
HALO_HW = 0.03           # half width of the bar between the two seats
REST_Y0 = 0.22           # head restraint behind each helmet
REST_Y1 = 0.50
REST_Z0 = 1.74
REST_Z1 = 1.92
BAIR_X0 = 2.46           # the crew's breathing air, low between the seats
BAIR_X1 = 2.96
BAIR_HW = 0.06
BAIR_Z0 = 1.04
BAIR_Z1 = 1.16
EXIT_X0 = 2.46           # a second way out in each side of the cab, round the side window
EXIT_X1 = 3.16
EXIT_Z0 = 1.28
EXIT_Z1 = 1.76
NOSE_X1 = 5.45           # crush nose in the front end cap, from the headstock to 1.25 m ahead of it
NOSE_X2 = 6.00
NOSE_Y0 = 0.10           # between the draw hook and the buffers
NOSE_Y1 = 0.60
NOSE_Z0 = 0.70           # the back block
NOSE_Z1 = 1.18
NOSE_TIP_Z0 = 0.60       # the front block, lower to stay inside the cap's falling roof
NOSE_TIP_Z1 = 0.95
AUTO_X0 = 1.95           # automatic stop and its own battery, where the air brake equipment was
AUTO_X1 = 2.25
AUTO_HW = 0.30
AUTO_Z0 = 1.05
AUTO_Z1 = 1.30
PROT_X0 = -3.05          # train protection equipment, moved out of the cab to the back
PROT_X1 = -2.45
PROT_Z0 = 1.02
PROT_Z1 = 1.70
REC_X0 = -4.02           # data recorder and remote driving kit in the tail, where aircraft carry their recorder
REC_X1 = -3.88
REC_HW = 0.30
REC_Z0 = 1.40
REC_Z1 = 1.55
GUIDE_HL = 0.10          # derailment guides under the axleboxes, outboard of the rail head
GUIDE_Y0 = 0.865
GUIDE_Y1 = 0.895
GUIDE_Z0 = 0.08          # clearance above the rail (assumed)
SENSOR_HL = 0.06         # shake sensors on top of each bogie side frame
# Mass-model constants
G0 = 9.81
OPERATING_MASS = 21400.0   # kg, ceiling (20,000 kg until the casing's skin took 503 kg of the room under it,
                           # 20,500 kg until the safety kit added 760 kg)
CONTINGENCY = 0.076        # growth allowance as a fraction of the calculated mass (0.10 at 20,000 kg, 0.097 before the
                           # cooling kit and end cap fixings came out of it, 0.086 before the yaw dampers did); ballast
                           # takes the rest
ADHESION_MU = 0.15
# --- PARAM BLOCK END ---
# ============================================================================


def _collect_params() -> dict:
    return {k: v for k, v in globals().items()
            if k.isupper() and isinstance(v, (int, float)) and not k.startswith("_")}


PARAMS = _collect_params()
BODY_VARIANT = "casing_covered"     # the body's shape in casing_geometry.py: the casing with end caps over the buffers


# ============================================================================
# Hull envelope: shell skin as piecewise-linear roof height and half width.  The inner surface is the
# skin offset by SHELL_T along z (roof) and along y (sides); the end walls are SHELL_T thick along x.
# ============================================================================
def _interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa) if xb > xa else yb
    return pts[-1][1]


# Expression strings (emitted verbatim into the OpenSCAD file) and their evaluated points.
ROOF_PTS_X = (("-HALF_L", "ROOF_TAIL_Z"), ("X_TAIL_TAPER", "ROOF_FULL_Z"), ("X_NOSE_TAPER", "ROOF_FULL_Z"),
              ("HALF_L", "ROOF_NOSE_Z"))
HW_PTS_X = (("-HALF_L", "HW_TAIL"), ("X_TAIL_CH", "HW_TAIL_CH"), ("X_TAIL_TAPER", "HW_FULL"),
            ("X_NOSE_TAPER", "HW_FULL"), ("X_NOSE_CH", "HW_NOSE_CH"), ("HALF_L", "HW_NOSE"))


def _ev_plain(expr) -> float:
    return float(eval(expr, {"__builtins__": {}}, PARAMS))


ROOF_PTS = [(_ev_plain(x), _ev_plain(z)) for x, z in ROOF_PTS_X]
HW_PTS = [(_ev_plain(x), _ev_plain(y)) for x, y in HW_PTS_X]


def roof_z(x):
    return _interp(ROOF_PTS, x)


def half_w(x):
    return _interp(HW_PTS, x)


# Cockpit canopy: a narrower raised roof over the crew (side-view profile; plan half width CAN_HW).
CAN_PTS_X = (("CAN_X0", "ROOF_FULL_Z"), ("CAN_X1", "CAN_Z"), ("CAN_X2", "CAN_Z"), ("CAN_X3", "CAN_Z3"))
CAN_PTS = [(_ev_plain(x), _ev_plain(z)) for x, z in CAN_PTS_X]


def canopy_z(x):
    return _interp(CAN_PTS, x) if CAN_PTS[0][0] <= x <= CAN_PTS[-1][0] else 0.0


def top_z(x, y_abs):
    """Skin height above a point at x whose widest edge is y_abs: the canopy only helps inside its own walls."""
    if y_abs <= CAN_HW - SHELL_T + 1e-9:
        return max(roof_z(x), canopy_z(x))
    return roof_z(x)


def plan_half(t):
    """+y half of the plan outline: the shell skin (t = 0) or its inner surface (t = SHELL_T)."""
    xe = HALF_L - t
    xs = [-xe] + [x for x, _ in HW_PTS[1:-1]] + [xe]
    return [(x, half_w(x) - t) for x in xs]


def plan_pts(t):
    h = plan_half(t)
    return h + [(x, -y) for x, y in reversed(h)]


# Names usable inside the expression strings (all exist in OpenSCAD with the same meaning).
_NS = {"__builtins__": {}, "min": min, "max": max, "abs": abs, "sqrt": math.sqrt,
       "half_w": half_w, "roof_z": roof_z}


def ev(expr) -> float:
    """Evaluate an arithmetic expression of parameter names (same text goes to OpenSCAD)."""
    if isinstance(expr, (int, float)):
        return float(expr)
    return float(eval(expr, _NS, PARAMS))


# ============================================================================
# Solid definitions (expressions are emitted verbatim into steam170.scad)
# ============================================================================
@dataclass(frozen=True)
class Solid:
    name: str
    grp: str           # chassis, buffers, bogie, driveline, equip, skirt, shell, ref
    tag: str           # family label used for bonded-pair rules
    kind: str          # "box" or "cyl" (axis along y)
    v: tuple           # box: x0 x1 y0 y1 z0 z1 ; cyl: xc zc R y0 y1 0
    inside: bool = False
    exprs: tuple = ()

    @property
    def aabb(self):
        a, b, c, d, e, f = self.v
        if self.kind == "box":
            return (a, b, c, d, e, f)
        return (a - c, a + c, d, e, b - c, b + c)       # xc,zc,R,y0,y1 -> x0 x1 y0 y1 z0 z1


SOLID_DEFS: list[tuple] = []


def _neg(e: str) -> str:
    return f"-({e})"


def box(name, grp, x0, x1, y0, y1, z0, z1, inside=False, tag=None):
    SOLID_DEFS.append((name, grp, tag or name.split("_")[0], "box",
                       tuple(str(t) for t in (x0, x1, y0, y1, z0, z1)), inside))


def cyl(name, grp, xc, zc, r, y0, y1, tag=None):
    SOLID_DEFS.append((name, grp, tag or name.split("_")[0], "cyl",
                       tuple(str(t) for t in (xc, zc, r, y0, y1, 0)), False))


def box_y(name, grp, x0, x1, ya, yb, z0, z1, inside=False, tag=None):
    """Pair of boxes mirrored about y = 0 (_P = +y, _N = -y)."""
    box(name + "_P", grp, x0, x1, ya, yb, z0, z1, inside, tag)
    box(name + "_N", grp, x0, x1, _neg(yb), _neg(ya), z0, z1, inside, tag)


def box_x(name, grp, x0, x1, y0, y1, z0, z1, inside=False, tag=None):
    """Pair of boxes mirrored about x = 0 (_F = +x cab end, _R = -x)."""
    box(name + "_F", grp, x0, x1, y0, y1, z0, z1, inside, tag)
    box(name + "_R", grp, _neg(x1), _neg(x0), y0, y1, z0, z1, inside, tag)


def box_xy(name, grp, x0, x1, ya, yb, z0, z1, inside=False, tag=None):
    for sx, xs in (("F", (x0, x1)), ("R", (_neg(x1), _neg(x0)))):
        box_y(f"{name}_{sx}", grp, xs[0], xs[1], ya, yb, z0, z1, inside, tag or name.split("_")[0])


# ---- reference rails (not checked, not exported as mass) -------------------
box_y("rail", "ref", "-RAIL_LEN/2", "RAIL_LEN/2", "GAUGE/2", "GAUGE/2+RAIL_HEAD_W", "-RAIL_H", "0")

# ---- chassis: headstocks, step plates, decks, girders, rungs ----------------
box_x("headstock", "chassis", "HALF_L-HS_T", "HALF_L", "-HS_HW", "HS_HW", "KEEP_Z", "HS_Z1")
box_xy("step", "chassis", "GIRD_X", "DECK_X0", "GIRD_Y0", "GIRD_Y1", "KEEP_Z", "DECK_Z1")
box_x("deck", "chassis", "DECK_X0", "HALF_L-HS_T", "-DECK_HW", "DECK_HW", "KEEP_Z", "DECK_Z1")
box_y("girder", "chassis", "-GIRD_X", "GIRD_X", "GIRD_Y0", "GIRD_Y1", "GIRD_Z0", "DECK_Z1")
box("rung_1", "chassis", "RUNG1_X0", "RUNG1_X1", "-GIRD_Y0", "GIRD_Y0", "RUNG_Z0", "RUNG_Z1")
box("rung_2", "chassis", "RUNG2_X0", "RUNG2_X1", "-GIRD_Y0", "GIRD_Y0", "RUNG_Z0", "RUNG_Z1")

# ---- buffers (extended, rail-running position) and screw couplings ----------
# Envelope boxes in order from the headstock: casing, ram, head.  The detail layer draws a round casing,
# a round ram and an oval head inside them.
for _sx in ("F", "R"):
    def _bx(a, b, sx=_sx):
        return (a, b) if sx == "F" else (_neg(b), _neg(a))
    for _sy in ("P", "N"):
        _ya = "BUF_Y" if _sy == "P" else "-BUF_Y"
        def _yr(h, ya=_ya):
            return (f"{ya}-({h})", f"{ya}+({h})")
        _c0, _c1 = _bx("HALF_L", "HALF_L+BUF_CASING_L")
        _r0, _r1 = _bx("HALF_L+BUF_CASING_L", "HALF_L+BUF_CASING_L+BUF_RAM_L")
        _h0, _h1 = _bx("HALF_L+BUF_CASING_L+BUF_RAM_L", "HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L")
        box(f"buf_{_sx}_{_sy}_casing", "buffers", _c0, _c1, *_yr("BUF_CASING_HW"),
            "BUF_Z-BUF_CASING_HZ", "BUF_Z+BUF_CASING_HZ")
        box(f"buf_{_sx}_{_sy}_ram", "buffers", _r0, _r1, *_yr("BUF_RAM_HW"),
            "BUF_Z-BUF_RAM_HZ", "BUF_Z+BUF_RAM_HZ")
        box(f"buf_{_sx}_{_sy}_head", "buffers", _h0, _h1, *_yr("BUF_HEAD_HW"),
            "BUF_Z-BUF_HEAD_HZ", "BUF_Z+BUF_HEAD_HZ")
    _k0, _k1 = _bx("HALF_L", "HALF_L+COUPLER_L")
    box(f"coupler_{_sx}", "buffers", _k0, _k1, "-COUPLER_HW", "COUPLER_HW", "COUPLER_Z0", "COUPLER_Z1")

# ---- bogies (front F at +x, rear R at -x) -----------------------------------
for _t, _s in (("F", 1), ("R", -1)):
    def X(e, s=_s):
        return e if s > 0 else _neg(e)
    def XR(a, b, s=_s):
        return (a, b) if s > 0 else (_neg(b), _neg(a))
    for _k, _xa in (("in", "AXLE_IN"), ("out", "AXLE_OUT")):
        _n = f"{_t}_{_k}"
        for _sy, (ya0, ya1) in (("P", ("WHEEL_Y0", "WHEEL_Y1")), ("N", ("-WHEEL_Y1", "-WHEEL_Y0"))):
            cyl(f"wheel_{_n}_{_sy}_tread", "bogie", X(_xa), "WHEEL_R", "WHEEL_R", ya0, ya1, tag="wheel")
        cyl(f"wheel_{_n}_P_flange", "bogie", X(_xa), "WHEEL_R", "FLANGE_R", "WHEEL_Y0", "WHEEL_Y0+FLANGE_T",
            tag="flange")
        cyl(f"wheel_{_n}_N_flange", "bogie", X(_xa), "WHEEL_R", "FLANGE_R", "-(WHEEL_Y0+FLANGE_T)",
            "-WHEEL_Y0", tag="flange")
        cyl(f"axle_{_n}", "bogie", X(_xa), "WHEEL_R", "AXLE_R", "-AXLE_HALF", "AXLE_HALF")
        _a0, _a1 = XR(f"{_xa}-AXLEBOX_L/2", f"{_xa}+AXLEBOX_L/2")
        box_y(f"axlebox_{_n}", "bogie", _a0, _a1, "AXLEBOX_Y0", "AXLEBOX_Y1", "AXLEBOX_Z0", "AXLEBOX_Z1")
        _p0, _p1 = XR(f"{_xa}-PSPR_L/2", f"{_xa}+PSPR_L/2")
        box_y(f"pspring_{_n}", "bogie", _p0, _p1, "PSPR_Y0", "PSPR_Y1", "AXLEBOX_Z1", "PSPR_Z1")
        _xd = f"{_xa}+PDAMP_X" if _k == "in" else f"{_xa}-PDAMP_X"      # damper on the bogie-centre side
        _d0, _d1 = XR(f"{_xd}-PDAMP_R", f"{_xd}+PDAMP_R")
        box_y(f"pdamp_{_n}", "bogie", _d0, _d1, "PDAMP_Y-PDAMP_R", "PDAMP_Y+PDAMP_R", "PDAMP_Z0", "PSPR_Z1")
        _f0, _f1 = XR(f"{_xa}-FD_HL", f"{_xa}+FD_HL")
        box(f"fd_{_n}", "bogie", _f0, _f1, "-FD_HW", "FD_HW", "FD_Z0", "FD_Z1")
        cyl(f"disc_{_n}_P", "bogie", X(_xa), "WHEEL_R", "DISC_R", "DISC_Y0", "DISC_Y1", tag="disc")
        cyl(f"disc_{_n}_N", "bogie", X(_xa), "WHEEL_R", "DISC_R", "-DISC_Y1", "-DISC_Y0", tag="disc")
        _l0, _l1 = XR(f"{_xa}-CAL_HL", f"{_xa}+CAL_HL")
        box_y(f"calliper_{_n}", "bogie", _l0, _l1, "CAL_Y0", "CAL_Y1", "CAL_Z0", "CAL_Z1")
    _g0, _g1 = XR("BOGIE_X-SFRAME_HL", "BOGIE_X+SFRAME_HL")
    box_y(f"sframe_{_t}", "bogie", _g0, _g1, "SFRAME_Y0", "SFRAME_Y1", "SFRAME_Z0", "SFRAME_Z1")
    _b0, _b1 = XR("BOGIE_X-BOLSTER_HL", "BOGIE_X+BOLSTER_HL")
    box(f"bolster_{_t}", "bogie", _b0, _b1, "-BOLSTER_Y", "BOLSTER_Y", "BOLSTER_Z0", "BOLSTER_Z1")
    for _i, (xa_, xb_) in enumerate((("BOGIE_X+SSPR_DX-SSPR_HL", "BOGIE_X+SSPR_DX+SSPR_HL"),
                                     ("BOGIE_X-SSPR_DX-SSPR_HL", "BOGIE_X-SSPR_DX+SSPR_HL"))):
        _q0, _q1 = XR(xa_, xb_)
        box_y(f"sec_{_t}_{_i + 1}", "bogie", _q0, _q1, "SSPR_Y0", "SSPR_Y1", "SSPR_Z0", "SSPR_Z1")
    # yaw damper each side, the lug that takes its far end under the side frame, and the bracket that hangs from the
    # deck at the bogie centre to take its near end (the damper runs towards the middle of the vehicle)
    _w0, _w1 = XR("BOGIE_X-YDAMP_EYE-YDAMP_END", "BOGIE_X+YDAMP_END")
    box_y(f"yawdamp_{_t}", "bogie", _w0, _w1, "YDAMP_Y-YDAMP_R", "YDAMP_Y+YDAMP_R", "YDAMP_Z-YDAMP_R",
          "YDAMP_Z+YDAMP_R")
    _w0, _w1 = XR("BOGIE_X-YDAMP_EYE-YLUG_HL", "BOGIE_X-YDAMP_EYE+YLUG_HL")
    box_y(f"yawlug_{_t}", "bogie", _w0, _w1, "YLUG_Y0", "SFRAME_Y1", "YDAMP_Z", "SFRAME_Z0")
    _w0, _w1 = XR("BOGIE_X-YBRK_HL", "BOGIE_X+YBRK_HL")
    box_y(f"yawbrk_{_t}_leg", "chassis", _w0, _w1, "YBRK_Y0", "YBRK_Y1", "YDAMP_Z-YDAMP_R", "KEEP_Z", inside=True)
    box_y(f"yawbrk_{_t}_foot", "chassis", _w0, _w1, "YDAMP_Y-YDAMP_R", "YBRK_Y0", "YDAMP_Z-YDAMP_R",
          "YDAMP_Z+YDAMP_R", inside=True)

# ---- drive-line (cardan shafts; the rear shaft runs through the tank tunnel) ---
_SH_Z0, _SH_Z1 = "WHEEL_R-SHAFT_R", "WHEEL_R+SHAFT_R"       # shaft axis at axle height
box("shaft_F1", "driveline", "GBOX_CX+GBOX_L/2", "AXLE_IN-FD_HL", "-SHAFT_R", "SHAFT_R", _SH_Z0, _SH_Z1)
box("shaft_R1", "driveline", "-(AXLE_IN-FD_HL)", "GBOX_CX-GBOX_L/2", "-SHAFT_R", "SHAFT_R", _SH_Z0, _SH_Z1)
box("shaft_F2", "driveline", "AXLE_IN+FD_HL", "AXLE_OUT-FD_HL", "-SHAFT_R", "SHAFT_R", _SH_Z0, _SH_Z1)
box("shaft_R2", "driveline", "-(AXLE_OUT-FD_HL)", "-(AXLE_IN+FD_HL)", "-SHAFT_R", "SHAFT_R", _SH_Z0, _SH_Z1)

# ---- equipment (section 5.1 bounding boxes) -------------------------------
box_y("boiler", "equip", "BOIL_CX-BOIL_L/2", "BOIL_CX+BOIL_L/2", "CLR/2", "BOIL_W/2", "BOIL_CZ-BOIL_H/2",
      "BOIL_CZ+BOIL_H/2", inside=True)
box_y("fan", "equip", "FAN_X0", "FAN_X1", "FAN_Y0", "FAN_Y1", "FAN_Z0", "FAN_Z1", inside=True)
box_y("airduct", "equip", "AIRD_X0", "FAN_X0", "AIRD_Y0", "AIRD_Y1", "AIRD_Z0", "AIRD_Z1", inside=True)
box_y("flue", "equip", "BOIL_CX-OUTLET_L/2", "BOIL_CX+OUTLET_L/2", "CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2",
      "CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2", "BOIL_CZ+BOIL_H/2", "ROOF_FULL_Z")                          # pierces roof
box("vaporiser", "equip", "VAP_X0", "VAP_X1", "-VAP_HW", "VAP_HW", "VAP_Z0", "VAP_Z1", inside=True)
# explosion relief: the space above each flame space, from the casing roof out through the body roof
for _end, _x0, _x1 in (("R", "BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D", "BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D+FLAME_L"),
                       ("F", "BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D-FLAME_L", "BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D")):
    box_y(f"relief_{_end}", "equip", _x0, _x1, "CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2",
          "CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2", "BOIL_CZ+BOIL_H/2", "ROOF_FULL_Z")                      # pierces roof
box("gasvalves", "equip", "GASV_X0", "GASV_X1", "-GASV_HW", "GASV_HW", "GASV_Z0", "GASV_Z1", inside=True)
box_y("gasline", "equip", "GASL_X0", "GASL_X1", "GASL_Y0", "GASL_Y1", "GASL_Z0", "GASL_Z1", inside=True)
box_y("gasstub", "equip", "GASL_X0", "GSTUB_X1", "GSTUB_Y0", "GASL_Y0", "GASL_Z0", "GASL_Z1", inside=True)
box("turbine", "equip", "TURB_CX-TURB_L/2", "TURB_CX+TURB_L/2", "-TURB_W/2", "TURB_W/2",
    "TURB_CZ-TURB_H/2", "TURB_CZ+TURB_H/2", inside=True)
box("clutch", "equip", "CLUT_CX-CLUT_L/2", "CLUT_CX+CLUT_L/2", "-CLUT_W/2", "CLUT_W/2",
    "CLUT_CZ-CLUT_H/2", "CLUT_CZ+CLUT_H/2", inside=True)
box("gearbox", "equip", "GBOX_CX-GBOX_L/2", "GBOX_CX+GBOX_L/2", "-GBOX_W/2", "GBOX_W/2",
    "GBOX_CZ-GBOX_H/2", "GBOX_CZ+GBOX_H/2", inside=True)
box_y("tank", "equip", "TANK_X0", "TANK_X1", "TUNNEL_W/2", "TUNNEL_W/2+TANK_UNIT_W", "TANK_Z0", "TANK_Z1",
      inside=True)
box("lpg", "equip", "LPG_CX-LPG_L/2", "LPG_CX+LPG_L/2", "-LPG_W/2", "LPG_W/2",
    "LPG_CZ-LPG_H/2", "LPG_CZ+LPG_H/2", inside=True)
box("airbrake", "equip", "ABRK_CX-ABRK_L/2", "ABRK_CX+ABRK_L/2", "-ABRK_W/2", "ABRK_W/2",
    "ABRK_CZ-ABRK_H/2", "ABRK_CZ+ABRK_H/2", inside=True)
box("ballast", "equip", "BAL_X0", "BAL_X1", "-BAL_W/2", "BAL_W/2", "BAL_Z0", "BAL_Z1", inside=True)
box_y("instr", "equip", "INS_X0", "INS_X1", "INS_Y0", "INS_Y1", "INS_Z0", "INS_Z1", inside=True)
box("cab", "equip", "CAB_X0", "CAB_X1", "-CAB_HW", "CAB_HW", "CAB_Z0", "CAB_Z1", inside=True)
for _part, _x0, _x1, _z1 in (("body", "CREW_B_X0", "CREW_B_X1", "CREW_B_Z1"),
                             ("thigh", "CREW_B_X1", "CREW_T_X1", "CREW_T_Z1"),
                             ("shank", "CREW_T_X1", "CREW_S_X1", "CREW_S_Z1"),
                             ("foot", "CREW_S_X1", "CREW_F_X1", "CREW_F_Z1")):
    box_y(f"crew_{_part}", "equip", _x0, _x1, "CREW_Y0", "CREW_Y1", "CREW_Z0", _z1, inside=True)
box("shield", "equip", "SHLD_X0", "SHLD_X1", "-SHLD_HW", "SHLD_HW", "SHLD_Z0", "SHLD_Z1", inside=True)
box_y("batt", "equip", "BATT_X0", "BATT_X1", "LANE_Y0", "LANE_Y1", "LANE_Z0", "LANE_Z1", inside=True)
box_y("pump", "equip", "PUMP_X0", "PUMP_X1", "LANE_Y0", "LANE_Y1", "LANE_Z0", "LANE_Z1", inside=True)
box("oilcooler", "equip", "OILC_X0", "OILC_X1", "OILC_Y0", "OILC_Y1", "OILC_Z0", "OILC_Z1", inside=True)
box("oilpump", "equip", "OILP_X0", "OILP_X1", "OILP_Y0", "OILP_Y1", "OILP_Z0", "OILP_Z1", inside=True)
box_y("plantfan", "equip", "PFAN_X0", "PFAN_X1", "PFAN_Y0", "PFAN_Y1", "PFAN_Z0", "PFAN_Z1", inside=True)
box_y("cabfan", "equip", "CFAN_X0", "CFAN_X1", "CFAN_Y0", "CFAN_Y1", "CFAN_Z0", "CFAN_Z1", inside=True)
box_y("battfan", "equip", "BFAN_X0", "BFAN_X1", "BFAN_Y0", "BFAN_Y1", "BFAN_Z0", "BFAN_Z1", inside=True)
box("duct", "equip", "DUCT_X0", "DUCT_X1", "-DUCT_HW", "DUCT_HW", "DUCT_Z0", "DUCT_Z1")   # pierces roof and canopy

# ---- safety systems (cab variant): space and mass allowances, not designs ---
box_y("crush_F", "equip", "CRUSH_X0", "HALF_L-HS_T-CLR", "CRUSH_Y0", "CRUSH_Y1", "CRUSH_Z0", "CRUSH_Z1",
      inside=True, tag="crush")
box_y("crush_R", "equip", "-(HALF_L-HS_T-CLR)", "-CRUSH_X0", "CRUSH_Y0", "CRUSH_Y1", "CRUSH_Z0", "CRUSH_Z1",
      inside=True, tag="crush")
box("bulkhead", "equip", "BKHD_X0", "BKHD_X1", "-BKHD_HW", "BKHD_HW", "BKHD_Z0", "BKHD_Z1", inside=True)
box("bulkheadtop", "equip", "BKHD_X0", "BKHD_X1", "-BKHD_TOP_HW", "BKHD_TOP_HW", "BKHD_Z1+CLR", "BKHD_TOP_Z1",
    inside=True, tag="bulkhead")
box("firesys", "equip", "FIRE_X0", "FIRE_X1", "-FIRE_HW", "FIRE_HW", "FIRE_Z0", "FIRE_Z1", inside=True)
box("chute", "equip", "CHUTE_X0", "CHUTE_X1", "-CHUTE_HW", "CHUTE_HW", "CHUTE_Z0", "CHUTE_Z1")   # in the rear cap: checked against the casing
box("vent", "equip", "VENT_X0", "VENT_X1", "-VENT_HW", "VENT_HW", "VENT_Z0", "ROOF_FULL_Z")   # pierces roof

# ---- safety kit: the Formula 1 cell's hoops and halo, head restraints, the crew's air, the crush nose, and the
#      automatic stop, train protection and recorder.  Space allowances, not designs.
_HX1, _HFX1 = "HOOP_X0+HOOP_T", "HOOPF_X0+HOOP_T"
box_y("hoop_main_leg", "equip", "HOOP_X0", _HX1, "HOOP_Y0", "HOOP_Y1", "CAB_Z0", "HOOP_Z1-HOOP_T", inside=True,
      tag="hoop")
box("hoop_main_top", "equip", "HOOP_X0", _HX1, "-HOOP_Y1", "HOOP_Y1", "HOOP_Z1-HOOP_T", "HOOP_Z1", inside=True,
    tag="hoop")
for _part, _x0, _x1, _z0, _z1 in (("a", _HX1, "HALO_X1", "1.98", "2.05"), ("b", "HALO_X1", "HALO_X2", "1.78", "2.05"),
                                  ("c", "HALO_X2", "HOOPF_X0", "1.58", "1.85")):
    box_y(f"hoop_halo_{_part}", "equip", _x0, _x1, "HOOP_Y0", "HOOP_Y1", _z0, _z1, inside=True, tag="hoop")
    box(f"hoop_halomid_{_part}", "equip", _x0, _x1, "-HALO_HW", "HALO_HW", _z0, _z1, inside=True, tag="hoop")
box_y("hoop_front_leg", "equip", "HOOPF_X0", _HFX1, "HOOP_Y0", "HOOP_Y1", "CAB_Z0", "HOOPF_Z1-HOOP_T", inside=True,
      tag="hoop")
box("hoop_front_top", "equip", "HOOPF_X0", _HFX1, "-HOOP_Y1", "HOOP_Y1", "HOOPF_Z1-HOOP_T", "HOOPF_Z1",
    inside=True, tag="hoop")
box_y("headrest", "equip", "HOOP_X0", _HX1, "REST_Y0", "REST_Y1", "REST_Z0", "REST_Z1", inside=True)
box("breathair", "equip", "BAIR_X0", "BAIR_X1", "-BAIR_HW", "BAIR_HW", "BAIR_Z0", "BAIR_Z1", inside=True)
# the crush nose is beyond the headstock, inside the front end cap: casing_geometry.py checks that it fits there
box_y("crush_nose_a", "equip", "HALF_L+CLR", "NOSE_X1", "NOSE_Y0", "NOSE_Y1", "NOSE_Z0", "NOSE_Z1", tag="crush")
box_y("crush_nose_b", "equip", "NOSE_X1", "NOSE_X2", "NOSE_Y0", "NOSE_Y1", "NOSE_TIP_Z0", "NOSE_TIP_Z1",
      tag="crush")
box("autostop", "equip", "AUTO_X0", "AUTO_X1", "-AUTO_HW", "AUTO_HW", "AUTO_Z0", "AUTO_Z1", inside=True)
box_y("protect", "equip", "PROT_X0", "PROT_X1", "LANE_Y0", "LANE_Y1", "PROT_Z0", "PROT_Z1", inside=True)
box("recorder", "equip", "REC_X0", "REC_X1", "-REC_HW", "REC_HW", "REC_Z0", "REC_Z1", inside=True)
for _t, _s in (("F", 1), ("R", -1)):
    for _k, _xa in (("in", "AXLE_IN"), ("out", "AXLE_OUT")):
        _g = (f"{_xa}-GUIDE_HL", f"{_xa}+GUIDE_HL")
        box_y(f"guide_{_t}_{_k}", "bogie", *(_g if _s > 0 else (_neg(_g[1]), _neg(_g[0]))), "GUIDE_Y0", "GUIDE_Y1",
              "GUIDE_Z0", "AXLEBOX_Z0", tag="guide")
    _g = ("BOGIE_X-SENSOR_HL", "BOGIE_X+SENSOR_HL")
    box_y(f"sensor_{_t}", "bogie", *(_g if _s > 0 else (_neg(_g[1]), _neg(_g[0]))), "SFRAME_Y0+0.02",
          "SFRAME_Y1-0.02", "SFRAME_Z1", "SFRAME_Z1+0.04", tag="sensor")

# ---- shell parts (skirts only inside the well; the shell envelope box is keep-out checked only)
box_y("skirt", "skirt", "-GIRD_X", "GIRD_X", "SKIRT_Y0", "SKIRT_Y1", "SKIRT_Z0", "KEEP_Z")
box("shellenv", "shell", "-HALF_L", "HALF_L", "-HW_FULL", "HW_FULL", "KEEP_Z", "ROOF_FULL_Z")

# ---- check rules (also emitted to OpenSCAD) -------------------------------
SELF_EXEMPT = ("chassis", "buffers", "bogie", "driveline", "shell", "ref")
GROUP_EXEMPT = (("chassis", "buffers"), ("chassis", "skirt"), ("shell", "*"), ("ref", "*"))
BONDED_TAGS = (("sec", "deck"), ("shaft", "fd"), ("shaft", "gearbox"), ("headstock", "buf"),
               ("headstock", "coupler"), ("crew", "cab"), ("crew", "crew"), ("instr", "cab"),
               ("boiler", "flue"), ("boiler", "relief"), ("airduct", "fan"), ("gasline", "gasstub"), ("cabfan", "cab"),
               ("hoop", "hoop"), ("hoop", "cab"), ("headrest", "cab"), ("breathair", "cab"), ("crush", "crush"),
               ("yawbrk", "yawdamp"))
NOT_BODY_MOUNTED = ("bogie", "driveline", "ref")      # exempt from the bogie keep-out
# Body parts that have to reach into the bogie space: the brackets that hold the yaw dampers.  Instead of the keep-out
# box, casing_geometry.check_yaw_dampers() tests them against the bogie turned, swayed and moved up and down.
KEEPOUT_BY_DESIGN = ("yawbrk",)
# The spec keep-out (1.557 m) uses the TREAD radius.  The flange tip is FLANGE_H further out and
# reaches x = +/-1.215 m, which the spec's tank face (x = -1.22 m) would touch.  For these tag pairs the
# 20 mm test uses the tread radius and the flange intrusion is reported as a REQUIRED relief pocket.
RELIEF_TAGS = (("tank", "flange"),)


def _build_solids() -> list[Solid]:
    out = []
    for name, grp, tag, kind, exprs, inside in SOLID_DEFS:
        out.append(Solid(name, grp, tag, kind, tuple(ev(e) for e in exprs), inside, exprs))
    names = [s.name for s in out]
    assert len(names) == len(set(names)), "duplicate solid names"
    return out


SOLIDS = _build_solids()
BY_NAME = {s.name: s for s in SOLIDS}


# ============================================================================
# Detail layer.  The solids above are the CHECKED ENVELOPES: packaging boxes and cylinders that the
# clearance, keep-out and mass checks use.  The details below are the real shapes that are exported
# (STEP/STL/GLB); each lies inside the envelope(s) named in `parents`, which run_checks() verifies, so a
# clearance proved for the envelope also holds for the shape.  An envelope with no detail is exported as
# the box itself (the equipment bounding boxes).  All coordinates are expression strings, as above.
#
# kind   args                                         shape
# box    x0 x1 y0 y1 z0 z1                            box
# ecx    x0 x1 yc zc ay az                            elliptical cylinder along x (circle if ay = az)
# ecz    xc yc r z0 z1                                circular cylinder along z
# cyl    xc zc r y0 y1                                circular cylinder along y
# rev    xc zc ((y, r), ...)                          profile revolved about the y-parallel axis (xc, zc)
# polyy  y0 y1 ((x, z), ...)                          x-z polygon extruded along y
# polyx  x0 x1 ((y, z), ...)                          y-z polygon extruded along x
# polyz  z0 z1 ((x, y), ...)                          x-y polygon extruded along z
# coil   xc yc rm rw z0 z1 turns                      helical coil along z: mean radius, wire radius
# ============================================================================
POLY_KINDS = ("rev", "polyy", "polyx", "polyz")
DETAIL_KINDS = ("box", "ecx", "ecz", "cyl", "rev", "polyy", "polyx", "polyz", "coil")
DETAIL_DEFS: list[tuple] = []


@dataclass(frozen=True)
class Detail:
    name: str
    grp: str
    tag: str
    kind: str
    args: tuple          # expressions (see the table above)
    parents: tuple       # envelope solid names this shape replaces and must lie inside
    v: tuple = ()        # evaluated args

    @property
    def aabb(self):
        k, v = self.kind, self.v
        if k == "box":
            return tuple(v)
        if k == "ecx":
            x0, x1, yc, zc, ay, az = v
            return (x0, x1, yc - ay, yc + ay, zc - az, zc + az)
        if k == "ecz":
            xc, yc, r, z0, z1 = v
            return (xc - r, xc + r, yc - r, yc + r, z0, z1)
        if k == "cyl":
            xc, zc, r, y0, y1 = v
            return (xc - r, xc + r, y0, y1, zc - r, zc + r)
        if k == "coil":
            xc, yc, rm, rw, z0, z1, _ = v
            e = rm + rw
            return (xc - e, xc + e, yc - e, yc + e, z0, z1)
        a, b, pts = v
        p, q = [t[0] for t in pts], [t[1] for t in pts]
        if k == "rev":                                  # a, b = xc, zc ; pts = (y, r)
            rmax = max(q)
            return (a - rmax, a + rmax, min(p), max(p), b - rmax, b + rmax)
        if k == "polyy":                                # a, b = y0, y1 ; pts = (x, z)
            return (min(p), max(p), a, b, min(q), max(q))
        if k == "polyx":                                # a, b = x0, x1 ; pts = (y, z)
            return (a, b, min(p), max(p), min(q), max(q))
        return (min(p), max(p), min(q), max(q), a, b)   # polyz: a, b = z0, z1 ; pts = (x, y)


def mirror_args(kind, a, axis):
    """Args of the mirror image about the x = 0 plane (axis 'x') or the y = 0 plane (axis 'y')."""
    n = _neg
    if axis == "y":
        if kind == "box":
            return (a[0], a[1], n(a[3]), n(a[2]), a[4], a[5])
        if kind == "ecx":
            return (a[0], a[1], n(a[2]), a[3], a[4], a[5])
        if kind == "ecz":
            return (a[0], n(a[1]), a[2], a[3], a[4])
        if kind == "cyl":
            return (a[0], a[1], a[2], n(a[4]), n(a[3]))
        if kind == "rev":
            return (a[0], a[1], tuple((n(y), r) for y, r in a[2]))
        if kind == "polyy":
            return (n(a[1]), n(a[0]), a[2])
        if kind == "polyx":
            return (a[0], a[1], tuple((n(y), z) for y, z in a[2]))
        if kind == "polyz":
            return (a[0], a[1], tuple((x, n(y)) for x, y in a[2]))
        return (a[0], n(a[1])) + tuple(a[2:])           # coil
    if kind == "box":
        return (n(a[1]), n(a[0])) + tuple(a[2:])
    if kind == "ecx":
        return (n(a[1]), n(a[0])) + tuple(a[2:])
    if kind in ("ecz", "cyl"):
        return (n(a[0]),) + tuple(a[1:])
    if kind == "rev":
        return (n(a[0]), a[1], a[2])
    if kind == "polyy":
        return (a[0], a[1], tuple((n(x), z) for x, z in a[2]))
    if kind == "polyx":
        return (n(a[1]), n(a[0]), a[2])
    if kind == "polyz":
        return (a[0], a[1], tuple((n(x), y) for x, y in a[2]))
    return (n(a[0]),) + tuple(a[1:])                    # coil


def det(name, grp, tag, kind, args, parents):
    assert kind in DETAIL_KINDS, kind
    DETAIL_DEFS.append((name, grp, tag, kind, tuple(args), tuple(parents)))


def det_y(name, grp, tag, kind, args, parents):
    """Detail on the +y side and its mirror about y = 0.  '{y}' in a name is P or N (appended if absent);
    a parent name has the same token."""
    nm = name if "{y}" in name else name + "_{y}"
    for sy in ("P", "N"):
        a = args if sy == "P" else mirror_args(kind, args, "y")
        det(nm.format(y=sy), grp, tag, kind, a, [p.format(y=sy) for p in parents])


def _E(name):
    """Expression tuple of an envelope, so a detail takes its extents from the one place they are defined."""
    return next(d[4] for d in SOLID_DEFS if d[0] == name)


def _sym(pts):
    """Full closed profile from the y >= 0 half: mirrored half (reversed, minus the first point) + half."""
    return tuple((_neg(y), r) for y, r in reversed(pts[1:])) + tuple(pts)


# --- wheel: revolved half-section (y from the back-to-back face outward, radius).  Flange tip, gauge face,
#     throat fillet and a 1:20 tread cone; web, hub boss and rim underside.  Simplified, not a verified profile.
_YM = "(WHEEL_Y0+WHEEL_Y1)/2"
_TS = "(WHEEL_Y0+FLANGE_T)"
WHEEL_PROFILE = (
    ("WHEEL_Y0", "WHEEL_RIM_IN"),                                   # back face, rim underside
    ("WHEEL_Y0", "FLANGE_R-0.007"),                                 # back face up to the tip chamfer
    ("WHEEL_Y0+0.006", "FLANGE_R"),                                 # tip chamfer
    ("WHEEL_Y0+0.014", "FLANGE_R"),                                 # flange tip
    ("WHEEL_Y0+0.0242", "WHEEL_R+0.004"),                           # gauge face (about 67 degrees)
    ("WHEEL_Y0+0.0275", "WHEEL_R+0.0012"),                          # throat fillet
    (_TS, "WHEEL_R"),                                               # tread start = flange root
    ("WHEEL_Y1-0.005", f"WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-{_TS})"),    # 1:20 tread cone
    ("WHEEL_Y1", f"WHEEL_R-TREAD_TAPER*(WHEEL_Y1-{_TS})-0.005"),          # outer edge chamfer
    ("WHEEL_Y1", "WHEEL_RIM_IN"),                                   # outer face down to the rim underside
    (f"{_YM}+WHEEL_WEB_T/2", "WHEEL_RIM_IN"),                       # rim underside to the web, outboard side
    (f"{_YM}+WHEEL_WEB_TH/2", "WHEEL_HUB_R"),                       # web face to the hub
    ("WHEEL_HUB_Y1", "WHEEL_HUB_R"),                                # hub boss outer face
    ("WHEEL_HUB_Y1", "AXLE_R"),                                     # bore
    ("WHEEL_HUB_Y0", "AXLE_R"),
    ("WHEEL_HUB_Y0", "WHEEL_HUB_R"),
    (f"{_YM}-WHEEL_WEB_TH/2", "WHEEL_HUB_R"),                       # hub to the web, inboard side
    (f"{_YM}-WHEEL_WEB_T/2", "WHEEL_RIM_IN"),                       # web to the rim underside
)
# --- axle: stepped shaft (centre body, disc seats, wheel seats, journals); closed on the axis
_AXLE_HALF_PROFILE = (
    ("0", "AXLE_BODY_R"), ("DISC_Y0-0.020", "AXLE_BODY_R"), ("DISC_Y0-0.020", "AXLE_R"),
    ("DISC_Y1+0.020", "AXLE_R"), ("DISC_Y1+0.020", "AXLE_BODY_R"), ("WHEEL_Y0-0.040", "AXLE_BODY_R"),
    ("WHEEL_Y0-0.040", "AXLE_R"), ("WHEEL_Y1", "AXLE_R"), ("WHEEL_Y1", "AXLE_JOURNAL_R"),
    ("AXLE_HALF", "AXLE_JOURNAL_R"), ("AXLE_HALF", "0"),
)
AXLE_PROFILE = _sym(_AXLE_HALF_PROFILE)
# --- brake disc: hat section (hub, thin web, friction ring)
DISC_PROFILE = (
    ("DISC_Y0", "AXLE_R"), ("DISC_Y1", "AXLE_R"), ("DISC_Y1", "DISC_HUB_R"),
    ("DISC_Y1-DISC_WEB", "DISC_HUB_R"), ("DISC_Y1-DISC_WEB", "DISC_RING_R"), ("DISC_Y1", "DISC_RING_R"),
    ("DISC_Y1", "DISC_R"), ("DISC_Y0", "DISC_R"), ("DISC_Y0", "DISC_RING_R"),
    ("DISC_Y0+DISC_WEB", "DISC_RING_R"), ("DISC_Y0+DISC_WEB", "DISC_HUB_R"), ("DISC_Y0", "DISC_HUB_R"),
)
# --- final drive housing: drum with end bells and a bore that clears the axle
FD_PROFILE = (
    ("-FD_HW", "FD_BORE_R"), ("-FD_HW", "FD_END_R"), ("-FD_HW+0.080", "FD_END_R"), ("-FD_HW+0.110", "FD_HL"),
    ("FD_HW-0.110", "FD_HL"), ("FD_HW-0.080", "FD_END_R"), ("FD_HW", "FD_END_R"), ("FD_HW", "FD_BORE_R"),
)
# --- brake calliper: inverted U in the y-z plane straddling the disc rim
CALLIPER_PROFILE = (
    ("CAL_Y0", "CAL_Z0"), ("DISC_Y0-CAL_SLOT", "CAL_Z0"), ("DISC_Y0-CAL_SLOT", "CAL_Z1-0.020"),
    ("DISC_Y1+CAL_SLOT", "CAL_Z1-0.020"), ("DISC_Y1+CAL_SLOT", "CAL_Z0"), ("CAL_Y1", "CAL_Z0"),
    ("CAL_Y1", "CAL_Z1"), ("CAL_Y0", "CAL_Z1"),
)
# --- draw hook: (dx from the headstock face, dz from the coupler axis); the throat opens upward
HOOK_PROFILE = (
    ("0", "-0.030"), ("0.280", "-0.030"), ("0.300", "-0.060"), ("COUPLER_L", "-0.060"), ("COUPLER_L", "0.060"),
    ("COUPLER_L-0.040", "0.060"), ("COUPLER_L-0.040", "0.000"), ("COUPLER_L-0.090", "0.000"),
    ("COUPLER_L-0.090", "0.030"), ("0", "0.030"),
)

# ---- bogie details (front F at +x; the rear bogie is the x-mirror) ------------
for _t, _s in (("F", 1), ("R", -1)):
    def _dx(kind, a, s=_s):                       # F-coordinate args -> this bogie's args
        return a if s > 0 else mirror_args(kind, a, "x")

    for _k, _xa in (("in", "AXLE_IN"), ("out", "AXLE_OUT")):
        _n = f"{_t}_{_k}"
        det_y(f"wheel_{_n}", "bogie", "wheel", "rev", _dx("rev", (_xa, "WHEEL_R", WHEEL_PROFILE)),
              [f"wheel_{_n}_{{y}}_tread", f"wheel_{_n}_{{y}}_flange"])
        det(f"axle_{_n}", "bogie", "axle", "rev", _dx("rev", (_xa, "WHEEL_R", AXLE_PROFILE)), [f"axle_{_n}"])
        # axlebox: bearing housing profile (x-z) + journal end cap
        _ab = ((f"{_xa}-AXLEBOX_L/2", "AXLEBOX_Z1"), (f"{_xa}+AXLEBOX_L/2", "AXLEBOX_Z1"),
               (f"{_xa}+AXLEBOX_L/2", "WHEEL_R+0.013"), (f"{_xa}+AXLEBOX_L/2-0.040", "AXLEBOX_Z0"),
               (f"{_xa}-AXLEBOX_L/2+0.040", "AXLEBOX_Z0"), (f"{_xa}-AXLEBOX_L/2", "WHEEL_R+0.013"))
        det_y(f"axlebox_{_n}", "bogie", "axlebox", "polyy",
              _dx("polyy", ("AXLEBOX_Y0", "AXLEBOX_Y1-AXLEBOX_CAP_L", _ab)), [f"axlebox_{_n}_{{y}}"])
        det_y(f"axlecap_{_n}", "bogie", "axlebox", "cyl",
              _dx("cyl", (_xa, "WHEEL_R", "AXLEBOX_CAP_R", "AXLEBOX_Y1-AXLEBOX_CAP_L", "AXLEBOX_Y1")),
              [f"axlebox_{_n}_{{y}}"])
        # primary springs: two coils per axlebox, wire and pitch drawn, not sized
        for _i, _off in ((1, "-PSPR_L/4"), (2, "+PSPR_L/4")):
            det_y(f"pspring_{_n}_{{y}}_{_i}", "bogie", "spring", "coil",
                  _dx("coil", (f"{_xa}{_off}", "(PSPR_Y0+PSPR_Y1)/2", "(PSPR_Y1-PSPR_Y0)/2-PSPR_RW", "PSPR_RW",
                               "AXLEBOX_Z1", "PSPR_Z1", "PSPR_TURNS")), [f"pspring_{_n}_{{y}}"])
        # primary vertical damper: body and rod
        _xd = f"{_xa}+PDAMP_X" if _k == "in" else f"{_xa}-PDAMP_X"
        _zm = "PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)"
        det_y(f"pdamp_{_n}", "bogie", "damper", "ecz",
              _dx("ecz", (_xd, "PDAMP_Y", "PDAMP_R", "PDAMP_Z0", _zm)), [f"pdamp_{_n}_{{y}}"])
        det_y(f"pdamprod_{_n}", "bogie", "damper", "ecz",
              _dx("ecz", (_xd, "PDAMP_Y", "PDAMP_ROD_R", _zm, "PSPR_Z1")), [f"pdamp_{_n}_{{y}}"])
        # final drive: housing drum and pinion stubs (the shafts enter from the bogie-centre side; the inner
        # unit also feeds the outer one)
        det(f"fd_{_n}", "bogie", "fd", "rev", _dx("rev", (_xa, "WHEEL_R", FD_PROFILE)), [f"fd_{_n}"])
        det(f"fdstub_{_n}_a", "bogie", "fd", "ecx",
            _dx("ecx", (f"{_xa}-FD_HL", f"{_xa}-FD_HL+FD_STUB_L", "0", "WHEEL_R", "FD_STUB_R", "FD_STUB_R")),
            [f"fd_{_n}"])
        if _k == "in":
            det(f"fdstub_{_n}_b", "bogie", "fd", "ecx",
                _dx("ecx", (f"{_xa}+FD_HL-FD_STUB_L", f"{_xa}+FD_HL", "0", "WHEEL_R", "FD_STUB_R", "FD_STUB_R")),
                [f"fd_{_n}"])
        det_y(f"disc_{_n}", "bogie", "disc", "rev", _dx("rev", (_xa, "WHEEL_R", DISC_PROFILE)),
              [f"disc_{_n}_{{y}}"])
        det_y(f"calliper_{_n}", "bogie", "calliper", "polyx",
              _dx("polyx", (f"{_xa}-CAL_HL", f"{_xa}+CAL_HL", CALLIPER_PROFILE)), [f"calliper_{_n}_{{y}}"])
    # side frame: kinked beam profile (x-z), raised over the bolster
    _SX = lambda dx: f"BOGIE_X{dx}"
    _sf = ((_SX("-SFRAME_HL"), "SFRAME_Z0"), (_SX("+SFRAME_HL"), "SFRAME_Z0"),
           (_SX("+SFRAME_HL"), "SFRAME_Z0+0.060"), (_SX("+1.250"), "SFRAME_Z0+0.100"),
           (_SX("+0.750"), "SFRAME_Z0+0.100"), (_SX("+0.450"), "SFRAME_Z1"), (_SX("-0.450"), "SFRAME_Z1"),
           (_SX("-0.750"), "SFRAME_Z0+0.100"), (_SX("-1.250"), "SFRAME_Z0+0.100"),
           (_SX("-SFRAME_HL"), "SFRAME_Z0+0.060"))
    det_y(f"sframe_{_t}", "bogie", "frame", "polyy", _dx("polyy", ("SFRAME_Y0", "SFRAME_Y1", _sf)),
          [f"sframe_{_t}_{{y}}"])
    # bolster: chamfered box section spanning the two side frames
    _bo = ((_SX("-BOLSTER_HL+BOLSTER_CH"), "BOLSTER_Z0"), (_SX("+BOLSTER_HL-BOLSTER_CH"), "BOLSTER_Z0"),
           (_SX("+BOLSTER_HL"), "BOLSTER_Z0+BOLSTER_CH"), (_SX("+BOLSTER_HL"), "BOLSTER_Z1-BOLSTER_CH"),
           (_SX("+BOLSTER_HL-BOLSTER_CH"), "BOLSTER_Z1"), (_SX("-BOLSTER_HL+BOLSTER_CH"), "BOLSTER_Z1"),
           (_SX("-BOLSTER_HL"), "BOLSTER_Z1-BOLSTER_CH"), (_SX("-BOLSTER_HL"), "BOLSTER_Z0+BOLSTER_CH"))
    det(f"bolster_{_t}", "bogie", "frame", "polyy", _dx("polyy", ("-BOLSTER_Y", "BOLSTER_Y", _bo)),
        [f"bolster_{_t}"])
    # secondary springs: coils on the bolster, bearing on the deck underside
    for _i, _off in ((1, "+SSPR_DX"), (2, "-SSPR_DX")):
        det_y(f"sec_{_t}_{_i}", "bogie", "spring", "coil",
              _dx("coil", (f"BOGIE_X{_off}", "(SSPR_Y0+SSPR_Y1)/2", "(SSPR_Y1-SSPR_Y0)/2-SSPR_RW", "SSPR_RW",
                           "SSPR_Z0", "SSPR_Z1", "SSPR_TURNS")), [f"sec_{_t}_{_i}_{{y}}"])
    # yaw dampers: dust cover from the bracket end, thinner rod to the bogie end, an eye at each end
    det_y(f"yawdamp_{_t}", "bogie", "yawdamp", "ecx",
          _dx("ecx", ("BOGIE_X-YDAMP_COVER_L", "BOGIE_X-YDAMP_EYE_R", "YDAMP_Y", "YDAMP_Z", "YDAMP_R", "YDAMP_R")),
          [f"yawdamp_{_t}_{{y}}"])
    det_y(f"yawrod_{_t}", "bogie", "yawdamp", "ecx",
          _dx("ecx", ("BOGIE_X-YDAMP_EYE+YDAMP_EYE_R", "BOGIE_X-YDAMP_COVER_L", "YDAMP_Y", "YDAMP_Z", "YDAMP_ROD_R",
                      "YDAMP_ROD_R")), [f"yawdamp_{_t}_{{y}}"])
    for _i, _xe in (("near", "BOGIE_X"), ("far", "BOGIE_X-YDAMP_EYE")):
        det_y(f"yaweye_{_t}_{_i}", "bogie", "yawdamp", "cyl",
              _dx("cyl", (_xe, "YDAMP_Z", "YDAMP_EYE_R", "YDAMP_Y-YDAMP_EYE_HW", "YDAMP_Y+YDAMP_EYE_HW")),
              [f"yawdamp_{_t}_{{y}}"])

# ---- cardan shafts: round bars between the final drives and the gearbox
for _nm in ("shaft_F1", "shaft_R1", "shaft_F2", "shaft_R2"):
    _e = _E(_nm)
    det(_nm, "driveline", "shaft", "ecx", (_e[0], _e[1], "0", "WHEEL_R", "SHAFT_R", "SHAFT_R"), [_nm])

# ---- buffers: round casing, round ram, oval head (flat plate + slightly smaller domed face)
for _sx, _s in (("F", 1), ("R", -1)):
    for _sy in ("P", "N"):
        _yc = "BUF_Y" if _sy == "P" else "-BUF_Y"
        _x1 = "HALF_L+BUF_CASING_L"
        _x2 = f"{_x1}+BUF_RAM_L"
        _x3 = f"{_x2}+BUF_HEAD_L"
        _xp = f"{_x2}+BUF_HEAD_PLATE"
        for _nm, _xa, _xb, _ay, _az, _par in (
                ("casing", "HALF_L", _x1, "BUF_CASING_HW", "BUF_CASING_HZ", "casing"),
                ("ram", _x1, _x2, "BUF_RAM_HW", "BUF_RAM_HZ", "ram"),
                ("head", _x2, _xp, "BUF_HEAD_HW", "BUF_HEAD_HZ", "head"),
                ("face", _xp, _x3, "BUF_HEAD_HW*BUF_FACE_K", "BUF_HEAD_HZ*BUF_FACE_K", "head")):
            _a = (_xa, _xb, _yc, "BUF_Z", _ay, _az)
            det(f"buf_{_sx}_{_sy}_{_nm}", "buffers", "buf", "ecx", _a if _s > 0 else mirror_args("ecx", _a, "x"),
                [f"buf_{_sx}_{_sy}_{_par}"])
    _hk = tuple((f"HALF_L+{dx}", f"COUPLER_ZC+({dz})") for dx, dz in HOOK_PROFILE)
    _a = ("-(COUPLER_HW-0.020)", "COUPLER_HW-0.020", _hk)
    det(f"coupler_{_sx}", "buffers", "coupler", "polyy", _a if _s > 0 else mirror_args("polyy", _a, "x"),
        [f"coupler_{_sx}"])

# ---- deck: plate whose outline follows the shell skin (so the chamfered nose and tail have no wings)
def _deck_outline(xs):
    half = tuple((x, f"min(DECK_HW,half_w({x})-DECK_EDGE)") for x in xs)
    return half + tuple((x, _neg(y)) for x, y in reversed(half))


det("deck_F", "chassis", "deck", "polyz", ("KEEP_Z", "DECK_Z1",
    _deck_outline(("DECK_X0", "X_NOSE_TAPER", "X_NOSE_CH", "HALF_L-HS_T"))), ["deck_F"])
det("deck_R", "chassis", "deck", "polyz", ("KEEP_Z", "DECK_Z1",
    _deck_outline(("-(HALF_L-HS_T)", "X_TAIL_CH", "X_TAIL_TAPER", "-(DECK_X0)"))), ["deck_R"])


# ---- boilers: each casing drawn as its walls and a gas-tight dividing wall, so that each end is a sealed boiler with a
#      burner (end face, floor and both sides of the flame space), an explosion relief panel over the flame space, a tube
#      bank (one row of boiling-water tube, then superheater, evaporator and economiser, in the order the gas meets them;
#      depths from boiler_sizing.py) and its own gas outlet and flue.  Shapes, not designs: no tubes, headers, seals,
#      panel fixings or controls.
_BX0, _BX1 = "BOIL_CX-BOIL_L/2", "BOIL_CX+BOIL_L/2"
_BY0, _BY1 = "CLR/2", "BOIL_W/2"
_BZ0, _BZ1 = "BOIL_CZ-BOIL_H/2", "BOIL_CZ+BOIL_H/2"
_BYI0, _BYI1 = "CLR/2+BOIL_INS", "BOIL_W/2-BOIL_INS"
_BFY0, _BFY1 = "CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2", "CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2"
det_y("casing_floor", "equip", "casing", "box", (_BX0, _BX1, _BY0, _BY1, _BZ0, _BZ0 + "+BOIL_INS"), ["boiler_{y}"])
for _side, _y0, _y1 in (("in", _BY0, _BFY0), ("out", _BFY1, _BY1)):          # roof strips beside the two flue openings
    det_y(f"casing_roof_mid_{_side}", "equip", "casing", "box",
          ("BOIL_CX-OUTLET_L/2", "BOIL_CX+OUTLET_L/2", _y0, _y1, _BZ1 + "-BOIL_INS", _BZ1), ["boiler_{y}"])
det_y("casing_side_in", "equip", "casing", "box", (_BX0, _BX1, _BY0, _BYI0, _BZ0 + "+BOIL_INS", _BZ1 + "-BOIL_INS"),
      ["boiler_{y}"])
det_y("casing_side_out", "equip", "casing", "box", (_BX0, _BX1, _BYI1, _BY1, _BZ0 + "+BOIL_INS", _BZ1 + "-BOIL_INS"),
      ["boiler_{y}"])
for _end, _ex0, _ex1 in (("R", _BX0, _BX0 + "+BOIL_INS"), ("F", _BX1 + "-BOIL_INS", _BX1)):
    det_y(f"casing_end_{_end}", "equip", "casing", "box",
          (_ex0, _ex1, _BYI0, _BYI1, _BZ0 + "+BOIL_INS", _BZ1 + "-BOIL_INS"), ["boiler_{y}"])
for _end, _sign, _x in (("R", "+", _BX0), ("F", "-", _BX1)):
    def _along(a, b, sign=_sign, x=_x):
        """x range from distance a to distance b measured inward from this end of the casing."""
        p, q = f"{x}{sign}({a})", f"{x}{sign}({b})"
        return (p, q) if sign == "+" else (q, p)
    _p0, _p1 = _along("BOIL_INS", "BOIL_INS+BURN_D")
    det_y(f"burner_{_end}_end", "equip", "burner", "box",
          (_p0, _p1, _BFY0, _BFY1, _BZ0 + "+BOIL_INS+BURN_D", _BZ1 + "-BOIL_INS"), ["boiler_{y}"])
    _q0, _q1 = _along("BOIL_INS+BURN_D", "BOIL_INS+BURN_D+FLAME_L")
    det_y(f"burner_{_end}_floor", "equip", "burner", "box",
          (_q0, _q1, _BFY0, _BFY1, _BZ0 + "+BOIL_INS", _BZ0 + "+BOIL_INS+BURN_D"), ["boiler_{y}"])
    for _side, _y0, _y1 in (("in", _BYI0, _BFY0), ("out", _BFY1, _BYI1)):
        det_y(f"burner_{_end}_{_side}", "equip", "burner", "box",
              (_q0, _q1, _y0, _y1, _BZ0 + "+BOIL_INS+BURN_D", _BZ1 + "-BOIL_INS"), ["boiler_{y}"])
        det_y(f"casing_roof_{_end}_edge_{_side}", "equip", "casing", "box",
              (_q0, _q1, _BY0 if _side == "in" else _BFY1, _BFY0 if _side == "in" else _BY1,
               _BZ1 + "-BOIL_INS", _BZ1), ["boiler_{y}"])
    det_y(f"relpanel_{_end}", "equip", "relpanel", "box",                    # explosion relief panel in the casing roof
          (_q0, _q1, _BFY0, _BFY1, _BZ1 + "-BOIL_INS", _BZ1), ["boiler_{y}"])
    det_y(f"relhatch_{_end}", "equip", "relhatch", "box",                    # the matching hatch in the body roof
          (_q0, _q1, _BFY0, _BFY1, "ROOF_FULL_Z-SHELL_T", "ROOF_FULL_Z"), [f"relief_{_end}_{{y}}"])
    for _piece, _a, _b in (("cap", "0", "BOIL_INS+BURN_D"), ("bank", "BOIL_INS+BURN_D+FLAME_L", "BOIL_L/2-OUTLET_L/2")):
        _r0, _r1 = _along(_a, _b)
        det_y(f"casing_roof_{_end}_{_piece}", "equip", "casing", "box",
              (_r0, _r1, _BY0, _BY1, _BZ1 + "-BOIL_INS", _BZ1), ["boiler_{y}"])
    _start = "BOIL_INS+BURN_D+FLAME_L"
    for _name, _zone, _depth in (("coilev_front", "coilev", "0.032"), ("coilsh", "coilsh", "0.08"),
                                 ("coilev", "coilev", "0.25"), ("coileco", "coileco", "BANK_L-0.362")):
        _b0, _b1 = _along(_start, _start + "+" + _depth)
        det_y(f"{_name}_{_end}", "equip", _zone, "box",
              (_b0, _b1, _BFY0, _BFY1, "BOIL_CZ-FACE_H/2", "BOIL_CZ+FACE_H/2"), ["boiler_{y}"])
        _start = _start + "+" + _depth
# ---- the gas-tight dividing wall, carried up between the two flue passages to the roof
_DX0, _DX1 = "BOIL_CX-DIV_T/2", "BOIL_CX+DIV_T/2"
det_y("divider", "equip", "divider", "box", (_DX0, _DX1, _BYI0, _BYI1, _BZ0 + "+BOIL_INS", _BZ1 + "-BOIL_INS"),
      ["boiler_{y}"])
det_y("divider_top", "equip", "divider", "box", (_DX0, _DX1, _BFY0, _BFY1, _BZ1 + "-BOIL_INS", _BZ1), ["boiler_{y}"])
det_y("divider_flue", "equip", "divider", "box", (_DX0, _DX1, _BFY0, _BFY1, _BZ1, "ROOF_FULL_Z"), ["flue_{y}"])
det_y("flue_aft", "equip", "flue", "box", ("BOIL_CX-OUTLET_L/2", _DX0, _BFY0, _BFY1, _BZ1, "ROOF_FULL_Z"), ["flue_{y}"])
det_y("flue_fore", "equip", "flue", "box", (_DX1, "BOIL_CX+OUTLET_L/2", _BFY0, _BFY1, _BZ1, "ROOF_FULL_Z"),
      ["flue_{y}"])
# ---- combustion air fans: round housings drawing through the side grilles
det_y("fan", "equip", "fan", "cyl", ("(FAN_X0+FAN_X1)/2", "(FAN_Z0+FAN_Z1)/2", "(FAN_Z1-FAN_Z0)/2",
                                     "FAN_Y0", "FAN_Y1"), ["fan_{y}"])

# ---- halo bars as they run, and the turbine shaft lying along the vehicle, so that a burst throws pieces sideways
_HALO = (("a", (("HOOP_X0+HOOP_T", "1.99"), ("HALO_X1", "1.99"), ("HALO_X1", "2.05"), ("2.62", "2.05"),
                ("HOOP_X0+HOOP_T", "2.04"))),
         ("b", (("HALO_X1", "1.99"), ("HALO_X2", "1.79"), ("HALO_X2", "1.85"), ("HALO_X1", "2.05"))),
         ("c", (("HALO_X2", "1.79"), ("HOOPF_X0", "1.61"), ("HOOPF_X0", "1.67"), ("HALO_X2", "1.85"))))
for _part, _pts in _HALO:
    det_y(f"hoop_bar_{_part}", "equip", "hoop", "polyy", ("HOOP_Y0", "HOOP_Y1", _pts), [f"hoop_halo_{_part}_{{y}}"])
    det(f"hoop_barmid_{_part}", "equip", "hoop", "polyy", ("-HALO_HW", "HALO_HW", _pts), [f"hoop_halomid_{_part}"])
det("turbine_case", "equip", "turbine", "ecx", ("TURB_CX-0.30", "TURB_CX+0.30", "0", "TURB_CZ", "0.22", "0.22"),
    ["turbine"])
det("burst_ring", "equip", "burst", "ecx", ("TURB_CX-0.09", "TURB_CX+0.09", "0", "TURB_CZ", "TURB_H/2", "TURB_H/2"),
    ["turbine"])
det("shaft_turbine", "equip", "tshaft", "ecx", ("TURB_CX-TURB_L/2", "TURB_CX+TURB_L/2", "0", "TURB_CZ", "0.05", "0.05"),
    ["turbine"])

# ---- tank wheel-flange relief: the tank is drawn as a main block plus a face strip that is notched where the flange
#      of the inner wheel passes (flange y band +/- CLR, z up to TANK_RELIEF_Z1).  All pieces lie inside the tank envelope.
_RY0, _RY1 = "(WHEEL_Y0-CLR)", "(WHEEL_Y0+FLANGE_T+CLR)"
_TX = "(TANK_X0+TANK_RELIEF_D)"
det_y("tank_main", "equip", "tank", "box", ("TANK_X0+TANK_RELIEF_D", "TANK_X1", "TUNNEL_W/2", "TUNNEL_W/2+TANK_UNIT_W",
                                           "TANK_Z0", "TANK_Z1"), ["tank_{y}"])
det_y("tank_face_in", "equip", "tank", "box", ("TANK_X0", "TANK_X0+TANK_RELIEF_D", "TUNNEL_W/2", _RY0, "TANK_Z0", "TANK_Z1"),
      ["tank_{y}"])
det_y("tank_face_out", "equip", "tank", "box", ("TANK_X0", "TANK_X0+TANK_RELIEF_D", _RY1, "TUNNEL_W/2+TANK_UNIT_W",
                                               "TANK_Z0", "TANK_Z1"), ["tank_{y}"])
det_y("tank_face_top", "equip", "tank", "box", ("TANK_X0", "TANK_X0+TANK_RELIEF_D", _RY0, _RY1, "TANK_RELIEF_Z1", "TANK_Z1"),
      ["tank_{y}"])


def _ev_args(kind, args):
    if kind in POLY_KINDS:
        return (ev(args[0]), ev(args[1]), tuple((ev(p), ev(q)) for p, q in args[2]))
    return tuple(ev(a) for a in args)


def _build_details() -> list[Detail]:
    out = []
    for name, grp, tag, kind, args, parents in DETAIL_DEFS:
        out.append(Detail(name, grp, tag, kind, args, parents, _ev_args(kind, args)))
    names = [d.name for d in out]
    assert len(names) == len(set(names)), "duplicate detail names"
    return out


DETAILS = _build_details()
REPLACED = tuple(dict.fromkeys(p for d in DETAILS for p in d.parents))      # envelopes drawn as details


# ============================================================================
# Checks
# ============================================================================
class CadCheckError(RuntimeError):
    pass


def _tag_pair(a: Solid, b: Solid, pairs) -> bool:
    return any((a.tag == p and b.tag == q) or (a.tag == q and b.tag == p) for p, q in pairs)


def exempt_pair(a: Solid, b: Solid) -> bool:
    if a.grp == b.grp and a.grp in SELF_EXEMPT:
        return True
    for g1, g2 in GROUP_EXEMPT:
        if (a.grp == g1 and (g2 == "*" or b.grp == g2)) or (b.grp == g1 and (g2 == "*" or a.grp == g2)):
            return True
    return _tag_pair(a, b, BONDED_TAGS)


def _axgap(a0, a1, b0, b1):
    return max(a0 - b1, b0 - a1)


def clearance(a: Solid, b: Solid, relief: bool = True) -> float:
    """Separation in metres: positive = gap, <= 0 = touching or overlapping.
    Boxes: largest axis gap (the inflated-AABB test).  Cylinder vs box: y gap, or the
    true x-z distance from the circle to the box (flange radius reduced to the tread
    radius for RELIEF_TAGS pairs when relief=True)."""
    if a.kind == "cyl" and b.kind == "box":
        return clearance(b, a, relief)
    if a.kind == "box" and b.kind == "cyl":
        ax = a.aabb
        c = b
        r = c.v[2] - (FLANGE_H if (relief and _tag_pair(a, b, RELIEF_TAGS)) else 0.0)
        gy = _axgap(c.v[3], c.v[4], ax[2], ax[3])
        nx = min(max(c.v[0], ax[0]), ax[1])
        nz = min(max(c.v[1], ax[4]), ax[5])
        d = math.hypot(nx - c.v[0], nz - c.v[1]) - r
        return max(gy, d)
    p, q = a.aabb, b.aabb
    return max(_axgap(p[0], p[1], q[0], q[1]), _axgap(p[2], p[3], q[2], q[3]), _axgap(p[4], p[5], q[4], q[5]))


def _inside(bb, env, tol=1e-9) -> bool:
    return (bb[0] >= env[0] - tol and bb[1] <= env[1] + tol and bb[2] >= env[2] - tol and bb[3] <= env[3] + tol
            and bb[4] >= env[4] - tol and bb[5] <= env[5] + tol)


def _rev_in_cyls(d: Detail, cyls, tol=1e-9, n=24) -> bool:
    """A revolved profile lies inside the union of coaxial envelope cylinders (sampled along every edge)."""
    xc, zc, pts = d.v
    if any(abs(c.v[0] - xc) > tol or abs(c.v[1] - zc) > tol for c in cyls):
        return False
    ring = list(pts)
    for (ya, ra), (yb, rb) in zip(ring, ring[1:] + ring[:1]):
        for i in range(n + 1):
            y, r = ya + (yb - ya) * i / n, ra + (rb - ra) * i / n
            if not any(c.v[3] - tol <= y <= c.v[4] + tol and r <= c.v[2] + tol for c in cyls):
                return False
    return True


def check_details() -> list[str]:
    """Every detail shape must lie inside its envelope(s): then the envelope clearances hold for the shape."""
    fails = []
    for d in DETAILS:
        par = [BY_NAME.get(p) for p in d.parents]
        if not par or any(p is None for p in par):
            fails.append(f"DETAIL: {d.name} names an unknown parent envelope {d.parents}")
            continue
        if all(p.kind == "box" for p in par):
            ok = any(_inside(d.aabb, p.aabb) for p in par)
        elif d.kind == "rev" and all(p.kind == "cyl" for p in par):
            ok = _rev_in_cyls(d, par)
        else:
            ok = False
        if not ok:
            bb = d.aabb
            fails.append(f"DETAIL: {d.name} ({d.kind}) leaves its envelope {', '.join(d.parents)} "
                         f"(shape x {bb[0]:.4f}..{bb[1]:.4f}, y {bb[2]:.4f}..{bb[3]:.4f}, z {bb[4]:.4f}..{bb[5]:.4f})")
    return fails


# Crew figure used to size the crew boxes: a 1.88 m adult in a reclined bucket seat (trunk 55 degrees above
# horizontal, nearer a sports car than a rail cab), feet on a footrest with the ankles about square.  Thigh and foot
# length as fractions of stature follow a published table; the shank, trunk, head and segment mass fractions were not
# checked against a source, and the angles, radii and eye offset are choices.  All are assumptions.  This is a space
# check with seat and safety allowances, not an ergonomic design.
POSTURE = dict(stature=1.88, trunk_deg=55.0, thigh_deg=18.0, foot_deg=55.0, hip_x=3.04, hip_z=1.22, ankle_z=1.10,
               toe=0.23, r_head=0.14, r_trunk=0.16, r_thigh=0.095, r_shank=0.07, r_foot=0.06, shoulder_w=0.53)


def crew_posture() -> dict:
    """Joint positions, body capsules (name, end, end, radius) in the side view, mass centre and eye point."""
    p = POSTURE
    h = p["stature"]
    thigh, shank, trunk, neckhead = 0.245 * h, 0.246 * h, 0.288 * h, 0.182 * h
    a, b, f = (math.radians(p[k]) for k in ("trunk_deg", "thigh_deg", "foot_deg"))   # angles above horizontal
    hip = (p["hip_x"], p["hip_z"])
    sho = (hip[0] - trunk * math.cos(a), hip[1] + trunk * math.sin(a))
    crown = (sho[0] - neckhead * math.cos(a), sho[1] + neckhead * math.sin(a))
    head = (crown[0] + p["r_head"] * math.cos(a), crown[1] - p["r_head"] * math.sin(a))
    knee = (hip[0] + thigh * math.cos(b), hip[1] + thigh * math.sin(b))
    ankle = (knee[0] + math.sqrt(shank ** 2 - (knee[1] - p["ankle_z"]) ** 2), p["ankle_z"])
    reach = p["toe"] - p["r_foot"]
    toe = (ankle[0] + reach * math.cos(f), ankle[1] + reach * math.sin(f))
    capsules = (("head", head, head, p["r_head"]), ("trunk", hip, sho, p["r_trunk"]),
                ("thigh", hip, knee, p["r_thigh"]), ("shank", knee, ankle, p["r_shank"]),
                ("foot", ankle, toe, p["r_foot"]))

    def along(u, v, t):
        return (u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1]))

    # (mass fraction, position); arms and legs are both counted together
    masses = ((0.081, head), (0.497, along(hip, sho, 0.5)), (0.100, (hip[0] - 0.05, hip[1] + 0.14)),
              (0.200, along(hip, knee, 0.433)), (0.093, along(knee, ankle, 0.433)), (0.029, along(ankle, toe, 0.5)))
    total = sum(m for m, _ in masses)
    cg = (sum(m * q[0] for m, q in masses) / total, sum(m * q[1] for m, q in masses) / total)
    eye = (head[0] + 0.07, head[1] + 0.025)
    return dict(hip=hip, shoulder=sho, head=head, knee=knee, ankle=ankle, toe=toe, capsules=capsules, cg=cg, eye=eye)


def _hull_xs(x0, x1, n=40):
    """x stations for a hull check over [x0, x1]: the ends, every profile breakpoint and n even steps."""
    return ([x0, x1] + [x for x, _ in ROOF_PTS + HW_PTS + CAN_PTS if x0 < x < x1]
            + [x0 + (x1 - x0) * i / n for i in range(1, n)])


def check_crew(eps: float = 1e-9) -> tuple[list[str], dict]:
    fails: list[str] = []
    boxes = [s for s in SOLIDS if s.tag == "crew"]
    # a. each crew box clear of the floor, roof or canopy, side walls and fire bulkhead (the shell is the reference)
    roof_gap = []
    for s in boxes:
        x0, x1, y0, y1, z0, z1 = s.aabb
        xs = _hull_xs(x0, x1)
        gaps = (("floor", z0 - DECK_Z1),
                ("roof", min(top_z(x, max(abs(y0), abs(y1))) - SHELL_T - z1 for x in xs)),
                ("side wall", min(half_w(x) - SHELL_T - max(abs(y0), abs(y1)) for x in xs)),
                ("cab rear bulkhead", x0 - CAB_X0))
        roof_gap.append(gaps[1][1])
        for what, m in gaps:
            if m < CLR - eps:
                fails.append(f"CAB: {s.name} is only {m*1000:.1f} mm from the {what} (< {CLR*1000:.0f} mm)")
    # b. the figure above the seat surface lies inside the boxes (side view) and the boxes are wide enough
    post = crew_posture()
    side = [s.aabb for s in boxes if s.name.endswith("_P")]
    for part, u, v, r in post["capsules"]:
        outside = 0
        for i in range(41):
            cx, cz = u[0] + (v[0] - u[0]) * i / 40, u[1] + (v[1] - u[1]) * i / 40
            for j in range(72):
                x, z = cx + r * math.cos(j * math.pi / 36), cz + r * math.sin(j * math.pi / 36)
                if z >= CREW_Z0 and not any(a[0] - eps <= x <= a[1] + eps and a[4] - eps <= z <= a[5] + eps
                                            for a in side):
                    outside += 1
        if outside:
            fails.append(f"CAB: the crew figure's {part} leaves the crew boxes ({outside} sample points)")
    if CREW_Y1 - CREW_Y0 < POSTURE["shoulder_w"] + CLR - eps:
        fails.append("CAB: a crew box is narrower than shoulder breadth plus clearance")
    # c. the mass ledger's crew centre of gravity agrees with the figure
    crew_item = next(i for i in ITEMS if i.group == "crew")
    err = math.hypot(crew_item.x - post["cg"][0], crew_item.z - post["cg"][1])
    if err > 0.025:
        fails.append(f"CAB: the crew mass item is {err*1000:.0f} mm from the figure's centre of gravity")
    # d. helmet headroom under the canopy (the head circle stands in for head plus helmet)
    hx, hz = post["head"]
    r = POSTURE["r_head"]
    headroom = min(top_z(hx + d, CREW_Y1) for d in (-r, 0.0, r)) - SHELL_T - (hz + r)
    if headroom < HEAD_CLR - eps:
        fails.append(f"CAB: only {headroom*1000:.0f} mm of helmet headroom (< {HEAD_CLR*1000:.0f} mm)")
    # reported only: forward view from the eye point through the windscreen opening (no sightline standard checked)
    ex, ez = post["eye"]
    down = math.degrees(math.atan2(ez - canopy_z(WS_X1), WS_X1 - ex))
    up = math.degrees(math.atan2(canopy_z(WS_X0) - SHELL_T - ez, WS_X0 - ex))
    return fails, dict(posture=post, roof_gap=min(roof_gap), view_down=down, view_up=up, headroom=headroom)


def run_checks(verbose: bool = True) -> dict:
    eps = 1e-9
    fails: list[str] = []
    # 1. bogie keep-out
    for s in SOLIDS:
        if s.grp in NOT_BODY_MOUNTED or s.tag in KEEPOUT_BY_DESIGN:
            continue
        x0, x1, _, _, z0, _ = s.aabb
        for xb in (BOGIE_X, -BOGIE_X):
            if x0 < xb + KEEP_HALF - eps and x1 > xb - KEEP_HALF + eps and z0 < KEEP_Z - eps:
                fails.append(f"KEEP-OUT: {s.name} (x {x0:.3f}..{x1:.3f}, z0 {z0:.3f}) enters the bogie "
                             f"keep-out at xb={xb:+.1f} (|x-xb| < {KEEP_HALF:.3f}, z < {KEEP_Z})")
    # 2. pairwise clearance
    npairs = 0
    tight = []
    for i, a in enumerate(SOLIDS):
        for b in SOLIDS[i + 1:]:
            if exempt_pair(a, b):
                continue
            npairs += 1
            c = clearance(a, b)
            tight.append((c, a.name, b.name))
            if c < CLR - eps:
                kind = "OVERLAP" if c < -eps else ("TOUCHING (zero clearance)" if abs(c) <= eps else "CLEARANCE")
                fails.append(f"{kind}: {a.name} vs {b.name}: {c*1000:.1f} mm (< {CLR*1000:.0f} mm required)")
    tight.sort()
    reliefs = []
    pockets = []
    for a in SOLIDS:
        for b in SOLIDS:
            if a.kind == "box" and b.kind == "cyl" and _tag_pair(a, b, RELIEF_TAGS):
                true_c = clearance(a, b, relief=False)
                if true_c < CLR - eps:
                    parts = [d for d in DETAILS if a.name in d.parents and d.kind == "box"]
                    pc = min((clearance(d, b, relief=False) for d in parts), default=true_c)
                    if pc >= CLR - eps:
                        pockets.append((a.name, b.name, true_c, pc))
                    else:
                        reliefs.append((a.name, b.name, true_c, CLR - true_c))
    # 3. inside the shell envelope (the canopy raises the roof only inside its own walls)
    for s in SOLIDS:
        if not s.inside:
            continue
        x0, x1, y0, y1, z0, z1 = s.aabb
        ym = max(abs(y0), abs(y1))
        xs = _hull_xs(x0, x1)
        over = [x for x in xs if z1 > top_z(x, ym) - SHELL_T + eps]
        wide = [x for x in xs if ym > half_w(x) - SHELL_T + eps]
        if over:
            x = min(over, key=lambda v: top_z(v, ym))
            fails.append(f"HULL: {s.name} top z={z1:.3f} pokes through the roof at x={x:.2f} "
                         f"(inner roof {top_z(x, ym)-SHELL_T:.3f})")
        if wide:
            x = min(wide, key=half_w)
            fails.append(f"HULL: {s.name} |y|={ym:.3f} pokes through the side at "
                         f"x={x:.2f} (inner half-width {half_w(x)-SHELL_T:.3f})")
    # 4. crew: clearances and the posture figure
    crew_fails, crew = check_crew()
    fails.extend(crew_fails)
    # 5. cockpit height.  This variant deliberately drops the rev E rule that cab clear height is under 0.9 m.
    cab_floor = DECK_Z1
    clear_height = top_z(crew["posture"]["head"][0], CREW_Y1) - SHELL_T - cab_floor
    if clear_height < 1.00 - eps:
        fails.append(f"CAB: clear height over the seats is only {clear_height:.2f} m (< 1.00 m)")
    # 5b. crush zones: beyond |x| = CRUSH_X0 - CLR only structure, crash absorbers and the parachute canister
    zone = CRUSH_X0 - CLR
    for s in SOLIDS:
        if s.grp != "equip" or s.tag in ("crush", "chute"):
            continue
        x0, x1 = s.aabb[0], s.aabb[1]
        if x1 > zone + eps or x0 < -zone - eps:
            fails.append(f"CRUSH ZONE: {s.name} (x {x0:.3f}..{x1:.3f}) reaches past |x| = {zone:.2f} m")
    # 6. detail shapes inside their envelopes
    fails.extend(check_details())
    # 7. the streamlined casing: equipment inside it, bogies clear of its skirts, canister in the rear cap, roof openings
    try:
        import casing_geometry
    except ImportError as exc:
        body_info = None
        fails.append(f"CASING: casing_geometry.py could not be imported ({exc})")
    else:
        body_fails, body_info = casing_geometry.body_checks(BODY_VARIANT)
        fails.extend(body_fails)
    info = dict(n_solids=len(SOLIDS), n_pairs=npairs, tightest=tight[:8], fails=fails, reliefs=reliefs, pockets=pockets,
                cab_clear_height=clear_height, crew=crew, body=body_info)
    if verbose:
        print(f"Interference check: {len(SOLIDS)} placed solids, {npairs} non-bonded pairs tested "
              f"(clearance >= {CLR*1000:.0f} mm, circle-true for wheels/discs), "
              f"keep-out |x-xb| < {KEEP_HALF:.3f} m below z = {KEEP_Z} m")
        n_box = sum(1 for s in SOLIDS if s.name not in REPLACED and s.name != "shellenv")
        print(f"Detail layer: {len(DETAILS)} shapes replace {len(REPLACED)} envelopes (each shape checked to lie "
              f"inside its envelope); {n_box} envelopes are still exported as bounding boxes")
        print("  Tightest clearances:")
        for c, n1, n2 in tight[:6]:
            print(f"    {c*1000:7.2f} mm   {n1}  /  {n2}")
        for nm, wn, tc, pc in pockets:
            print(f"  Relief pocket modelled: {nm} vs flange {wn}: {tc*1000:.1f} mm without the pocket, "
                  f"{pc*1000:.1f} mm with it ({TANK_RELIEF_D*1000:.0f} mm deep, {(FLANGE_T + 2*CLR)*1000:.0f} mm wide)")
        for nm, wn, tc, depth in reliefs:
            print(f"  RELIEF REQUIRED: {nm} vs flange {wn}: true flange clearance {tc*1000:.1f} mm; "
                  f"cut a pocket >= {depth*1000:.0f} mm deep and "
                  f"{(FLANGE_T + 2*CLR)*1000:.0f} mm wide in the wheel-side face (tread-radius check passes)")
        print(f"  Cab floor top z = {cab_floor:.2f} m; clear height {clear_height:.2f} m over the seats "
              f"(cockpit canopy); helmet headroom {crew['headroom']*1000:.0f} mm; end crush zones from "
              f"|x| = {zone:.2f} m to the headstocks ({HALF_L - HS_T - zone:.2f} m)")
        post = crew["posture"]
        print(f"  Crew: two {POSTURE['stature']:.2f} m figures from x = {post['head'][0] - POSTURE['r_head']:.2f} m "
              f"(back of head) to {post['toe'][0] + POSTURE['r_foot']:.2f} m (toes); tightest crew box to roof "
              f"{crew['roof_gap']*1000:.1f} mm; forward view about {crew['view_down']:.0f} deg down to "
              f"{crew['view_up']:.0f} deg up (reported, not checked against a standard)")
        if body_info:
            room = body_info["bogie_room"]
            print(f"  Casing ({BODY_VARIANT}): {body_info['skin_m2']} m2 of skin ({body_info['added_m2']} m2 more than the "
                  f"earlier shell), carried at {body_info['skin_kg']:,} kg; all equipment inside, tightest side gap to the wall {body_info['tightest_inside_mm']} mm; "
                  f"bogies clear its skirts by {room['min_gap_mm']} mm on an 80 m curve; parachute canister "
                  f"{'in' if body_info['parachute']['fits'] else 'NOT in'} the rear cap; roof openings under the canopy fairing: "
                  f"{', '.join(body_info['covered_by_canopy']) or 'none'}; turbine exhaust mouth within "
                  f"{body_info['exhaust_mouth_mm']:.0f} mm of the canopy skin it leaves through")
            yaw = body_info["yaw_dampers"]
            print(f"  Yaw dampers (4): bogies turned for an 80 m curve, swayed 40 mm either way and the body "
                  f"{yaw['body_move_mm']:.0f} mm up or down: brackets clear the bogie by {yaw['bracket_mm']} mm, dampers "
                  f"clear what is round them by {yaw['damper_mm']} mm, both are {yaw['skirt_mm']} mm or more inside the "
                  f"skirts; damper travel +/-{yaw['travel_mm']} mm")
    if fails:
        msg = "\n".join(f"  - {f}" for f in fails)
        raise CadCheckError(f"{len(fails)} placement check(s) FAILED:\n{msg}")
    if verbose:
        print("  RESULT: no overlaps, no keep-out violations, no touching faces.")
    return info


# ============================================================================
# Mass items, ledger, CoG, bogie loads
# ============================================================================
@dataclass(frozen=True)
class Item:
    name: str
    kg: float
    x: float
    z: float
    group: str
    hosts: tuple          # fnmatch patterns on solid names
    mode: str = "declared"   # "box": CoG must equal the host bbox centre; "declared": must lie inside it
    load: str = "lever"      # lever | F | R | split


ITEMS = [
    Item("Chassis (stepped deck, longer ends)", 3500, 0.0, 0.95, "structure and couplings",
         ("headstock_*", "step_*", "deck_*", "girder_*", "rung_*")),
    Item("Buffers and drawgear", 330, 0.0, 1.00, "structure and couplings", ("buf_*", "coupler_*")),
    Item("Bogie frames, brakes, suspension, front", 1750, 2.8, 0.52, "bogies, wheelsets and axleboxes",
         ("sframe_F_*", "bolster_F", "pspring_F_*", "sec_F_*", "disc_F_*"), load="F"),
    Item("Bogie frames, brakes, suspension, rear", 1750, -2.8, 0.52, "bogies, wheelsets and axleboxes",
         ("sframe_R_*", "bolster_R", "pspring_R_*", "sec_R_*", "disc_R_*"), load="R"),
    # yaw dampers: judgement allowances (30 kg for a damper and its lug, 15 kg for a bracket); nothing is designed
    Item("Yaw dampers and their lugs, front bogie", 60, 2.425, 0.59, "bogies, wheelsets and axleboxes",
         ("yawdamp_F_*", "yawlug_F_*"), load="F"),
    Item("Yaw dampers and their lugs, rear bogie", 60, -2.425, 0.59, "bogies, wheelsets and axleboxes",
         ("yawdamp_R_*", "yawlug_R_*"), load="R"),
    Item("Yaw damper brackets under the floor, front", 30, 2.8, 0.75, "bogies, wheelsets and axleboxes",
         ("yawbrk_F_*",)),
    Item("Yaw damper brackets under the floor, rear", 30, -2.8, 0.75, "bogies, wheelsets and axleboxes",
         ("yawbrk_R_*",)),
    Item("Wheelsets", 2000, 0.0, 0.457, "bogies, wheelsets and axleboxes", ("wheel_*", "axle_*"), load="split"),
    Item("Axleboxes and final drives", 640, 0.0, 0.457, "bogies, wheelsets and axleboxes",
         ("axlebox_*", "fd_*"), load="split"),
    Item("Cardan shafts", 200, 0.0, 0.50, "drive", ("shaft_*",)),
    Item("Boilers x4 (two to a casing)", 1514, -0.51, 1.34, "steam plant", ("boiler_*",), mode="box"),
    Item("Burners and controls", 230, -0.51, 1.34, "steam plant", ("boiler_*",)),
    Item("Boiler water inventory", 170, -0.51, 1.34, "fluids", ("boiler_*",)),
    Item("Combustion air fans and motors", 40, 1.40, 1.325, "steam plant", ("fan_*",), mode="box"),
    Item("Air ducts, intakes and flue outlets", 45, -0.51, 1.43, "steam plant", ("airduct_*", "flue_*")),
    Item("LPG vaporiser and gas pipework", 20, -2.08, 1.225, "steam plant", ("vaporiser",), mode="box"),
    Item("Turbine", 260, 1.45, 1.30, "drive", ("turbine",), mode="box"),
    Item("Clutch and F/R box", 210, 0.97, 0.78, "drive", ("clutch",), mode="box"),
    Item("Reduction gearbox", 520, 0.37, 0.70, "drive", ("gearbox",), mode="box"),
    # The casing replaces the earlier shell (900 kg over 42.4 m2).  Its 78.3 m2 of skin is carried at the old shell's
    # 900 kg plus 14 kg/m2 (the middle of an 8 to 20 judgement) on the 35.9 m2 added; the centre of gravity is the centroid
    # of the panels at an even weight per m2 (casing_geometry.skin_centroid), and body_checks() keeps both in step.
    Item("Streamlined carbon casing: shell, canopy, skirts, belly pan and end caps", 1403, -0.112, 1.101,
         "body, shielding and cab", ("shellenv", "skirt_*", "duct")),
    Item("Thermal shielding", 170, -1.80, 1.20, "body, shielding and cab", ("shield",)),
    Item("Feedwater tank (150) plus water (1,200)", 1350, -0.62, 0.65, "fluids", ("tank_*",), mode="box"),
    Item("Pumps, piping, ducting", 300, -1.26, 1.10, "steam plant", ("pump_*",)),
    Item("LPG tanks (190) plus fuel (130)", 320, -3.40, 1.20, "fluids", ("lpg",), mode="box"),
    Item("Air brake equipment", 300, -2.64, 1.53, "brakes and systems", ("airbrake",), mode="box"),
    Item("Instrumentation", 120, 2.885, 1.14, "brakes and systems", ("instr_*",), mode="box"),
    Item("Train protection equipment", 100, -2.75, 1.36, "brakes and systems", ("protect_*",), mode="box"),
    Item("Battery and wiring", 240, -1.90, 1.10, "brakes and systems", ("batt_*",)),
    Item("Cab structure and survival cell", 380, 3.00, 1.30, "body, shielding and cab", ("cab",)),
    Item("Crew x2", 190, 3.04, 1.41, "crew", ("crew_*",)),
    # safety systems: mass allowances (judgement); none of them is designed
    Item("Crash absorbers and anti-climbers, front", 100, 4.36, 1.12, "safety systems", ("crush_F_*",), mode="box"),
    Item("Crash absorbers and anti-climbers, rear", 100, -4.36, 1.12, "safety systems", ("crush_R_*",), mode="box"),
    Item("Fire and blast bulkhead", 50, 2.33, 1.45, "safety systems", ("bulkhead*",)),
    Item("Fire detection and suppression", 40, -2.61, 1.16, "safety systems", ("firesys",), mode="box"),
    Item("Seats and harnesses", 40, 2.81, 1.25, "safety systems", ("crew_*",)),
    Item("Turbine and clutch burst shields", 120, 1.33, 1.17, "safety systems", ("turbine", "clutch")),
    Item("Boiler relief valves, vent and trips", 30, 0.0, 1.73, "safety systems", ("boiler_*", "vent")),
    Item("Drag parachute and release", 20, -6.43, 0.80, "safety systems", ("chute",), mode="box"),
    # gas side: allowances for the arrangement that keeps the two boilers of a casing apart
    Item("Boiler dividing walls, explosion relief panels and ducts", 38, -0.51, 1.54, "safety systems",
         ("boiler_*", "relief_*")),
    Item("Gas shut-off valves, flame and gas detectors", 32, -2.08, 1.525, "safety systems", ("gasvalves",),
         mode="box"),
    Item("Sleeved gas pipes to the four burners", 10, -0.68, 1.25, "safety systems", ("gasline_*", "gasstub_*")),
    # the safety kit (SAFETY.md): judgement allowances; nothing is sized or designed
    Item("Roll hoops, halo bars and cell stiffening", 250, 2.90, 1.65, "safety systems", ("hoop_*",)),
    Item("Head restraints and lift-out seat fittings", 20, 2.40, 1.80, "safety systems", ("headrest_*",)),
    Item("Second way out: a hatch in each cab side", 20, 2.81, 1.52, "safety systems", ("shellenv",)),
    Item("Impact-tested screen: extra over plain glass", 50, 3.67, 1.80, "safety systems", ("shellenv",)),
    Item("Crush nose in the front end cap, with its mounting", 220, 5.34, 0.88, "safety systems",
         ("crush_nose_*",)),
    Item("Fire wall brought up to the aircraft standard", 20, 2.33, 1.45, "safety systems", ("bulkhead*",)),
    Item("Crew breathing air, in the cab", 20, 2.71, 1.10, "safety systems", ("breathair",), mode="box"),
    Item("Cab sealing, so the crew's air stays in", 10, 3.00, 1.40, "safety systems", ("cab",)),
    Item("Bogie shake sensors, automatic stop and its own battery", 30, 2.10, 1.17, "safety systems",
         ("autostop", "sensor_*")),
    Item("Data recorder and remote driving kit", 40, -3.95, 1.475, "safety systems", ("recorder",), mode="box"),
    Item("Derailment guides under the axleboxes", 100, 0.0, 0.21, "safety systems", ("guide_*",), load="split"),
    # cooling and ventilation (COOLING.md): judgement allowances; nothing is designed
    Item("Oil-to-water cooler", 25, 0.30, 0.70, "cooling and ventilation", ("oilcooler",), mode="box"),
    Item("Oil pump and motor", 20, 0.50, 0.575, "cooling and ventilation", ("oilpump",), mode="box"),
    Item("Extra oil for the clutch and gearbox", 40, 0.37, 0.50, "cooling and ventilation", ("gearbox",)),
    Item("Cooling pipes, valves and thermostat", 20, 0.30, 0.80, "cooling and ventilation",
         ("oilcooler", "oilpump", "gearbox")),
    Item("Warm water pipes to the LPG vaporiser", 8, -1.60, 1.10, "cooling and ventilation", ("pump_*", "vaporiser")),
    Item("Turbine exhaust duct through the canopy", 25, 1.45, 1.775, "cooling and ventilation", ("duct",), mode="box"),
    Item("Plant-space air fans and inlets", 14, 2.11, 1.63, "cooling and ventilation", ("plantfan_*",), mode="box"),
    Item("Cab fresh air fans and ducts", 10, 3.55, 1.15, "cooling and ventilation", ("cabfan_*",), mode="box"),
    Item("Battery cooling fans", 4, -1.52, 1.11, "cooling and ventilation", ("battfan_*",), mode="box"),
    Item("Plant-space air outlets", 2, -3.975, 1.12, "cooling and ventilation", ("shellenv",)),
    # heat protection and the end caps' fixings: judgement allowances
    Item("Heat insulation on the floor over the bogies", 30, 0.0, 0.99, "body, shielding and cab", ("deck_*",)),
    Item("Metal liners round the flue outlets", 6, -0.51, 1.86, "body, shielding and cab", ("flue_*",)),
    Item("Heat barrier on the roof behind the outlets", 15, -2.50, 1.87, "body, shielding and cab", ("shellenv",)),
    Item("Lagging on the cab bulkhead", 10, 2.33, 1.45, "body, shielding and cab", ("bulkhead*",)),
    Item("End cap latches and locating pins", 24, 0.0, 1.00, "body, shielding and cab", ("shellenv",)),
]
GROUP_ORDER = ["structure and couplings", "bogies, wheelsets and axleboxes", "drive", "steam plant",
               "body, shielding and cab", "fluids", "brakes and systems", "safety systems", "cooling and ventilation",
               "crew"]
BALLAST_HOSTS = ("ballast",)


def hosts_of(patterns) -> list[Solid]:
    out = [s for s in SOLIDS if any(fnmatch.fnmatchcase(s.name, p) for p in patterns)]
    if not out:
        raise CadCheckError(f"no host solid for patterns {patterns}")
    return out


def _bbox(solids):
    bb = [s.aabb for s in solids]
    return (min(b[0] for b in bb), max(b[1] for b in bb), min(b[2] for b in bb), max(b[3] for b in bb),
            min(b[4] for b in bb), max(b[5] for b in bb))


def check_item_hosts() -> list[str]:
    fails = []
    ballast = Item("Ballast", 0, (BAL_X0 + BAL_X1) / 2, (BAL_Z0 + BAL_Z1) / 2, "ballast", BALLAST_HOSTS,
                   mode="box")
    for it in ITEMS + [ballast]:
        bb = _bbox(hosts_of(it.hosts))
        cx, cz = (bb[0] + bb[1]) / 2, (bb[4] + bb[5]) / 2
        if it.mode == "box":
            if abs(cx - it.x) > 1e-6 or abs(cz - it.z) > 1e-6:
                fails.append(f"CoG: '{it.name}' spec ({it.x:+.3f}, {it.z:.3f}) != placed box centre "
                             f"({cx:+.3f}, {cz:.3f})")
        else:
            if not (bb[0] - 1e-9 <= it.x <= bb[1] + 1e-9 and bb[4] - 1e-9 <= it.z <= bb[5] + 1e-9):
                fails.append(f"CoG: '{it.name}' spec ({it.x:+.3f}, {it.z:.3f}) lies outside its host solids "
                             f"(x {bb[0]:.3f}..{bb[1]:.3f}, z {bb[4]:.3f}..{bb[5]:.3f})")
    return fails


def ledger() -> dict:
    """Full mass, CoG, bogie load and load-transfer calculation."""
    L = 2 * BOGIE_X
    sub_kg = sum(i.kg for i in ITEMS)
    sub_mx = sum(i.kg * i.x for i in ITEMS)
    sub_mz = sum(i.kg * i.z for i in ITEMS)
    x_sub, z_sub = sub_mx / sub_kg, sub_mz / sub_kg
    cont = CONTINGENCY * sub_kg
    ballast = OPERATING_MASS - sub_kg - cont
    bal_x, bal_z = (BAL_X0 + BAL_X1) / 2, (BAL_Z0 + BAL_Z1) / 2
    tot_mx = sub_mx + cont * x_sub + ballast * bal_x
    tot_mz = sub_mz + cont * z_sub + ballast * bal_z
    x_cg, z_cg = tot_mx / OPERATING_MASS, tot_mz / OPERATING_MASS

    def front_share(it_kg, it_x, load):
        if load == "F":
            return it_kg
        if load == "R":
            return 0.0
        if load == "split":
            return it_kg / 2
        return it_kg * (it_x + BOGIE_X) / L

    front = sum(front_share(i.kg, i.x, i.load) for i in ITEMS)
    front += front_share(cont, x_sub, "lever") + front_share(ballast, bal_x, "lever")
    rear = OPERATING_MASS - front
    f_adh = ADHESION_MU * OPERATING_MASS * G0
    dn_bogie = f_adh * z_cg / L / G0                    # kg per bogie
    groups = {g: sum(i.kg for i in ITEMS if i.group == g) for g in GROUP_ORDER}
    return dict(items=ITEMS, groups=groups, sub_kg=sub_kg, sub_mx=sub_mx, sub_mz=sub_mz, x_sub=x_sub, z_sub=z_sub,
                cont=cont, ballast=ballast, bal_x=bal_x, bal_z=bal_z, tot_mx=tot_mx, tot_mz=tot_mz,
                x_cg=x_cg, z_cg=z_cg, front=front, rear=rear, axle_front=front / 2, axle_rear=rear / 2,
                f_adh=f_adh, dn_bogie=dn_bogie, dn_axle=dn_bogie / 2,
                front_trac=front - dn_bogie, rear_trac=rear + dn_bogie,
                front_brake=front + dn_bogie, rear_brake=rear - dn_bogie, L=L)


def ballast_check(m_kg: float) -> dict:
    vol = (BAL_X1 - BAL_X0) * BAL_W * (BAL_Z1 - BAL_Z0)
    rho = 11340.0                                        # kg/m3, lead
    cap = vol * rho
    return dict(vol=vol, cap=cap, fill_needed=m_kg / cap, cap_92=0.92 * cap, short_92=m_kg - 0.92 * cap,
                extra_mm_92=(m_kg / (0.92 * rho) - vol) / ((BAL_X1 - BAL_X0) * BAL_W) * 1000.0)


def tank_check(water_kg: float = 1200.0) -> dict:
    """Does the split tank hold the water, with the drive-line tunnel and a flange relief pocket in each unit?"""
    t_wall = 0.005                                       # 5 mm aluminium shell (assumption)
    l, w, h = TANK_X1 - TANK_X0, TANK_UNIT_W, TANK_Z1 - TANK_Z0
    v_unit = (l - 2 * t_wall) * (w - 2 * t_wall) * (h - 2 * t_wall)
    v_gross = 2 * v_unit
    v_pocket = TANK_RELIEF_D * (FLANGE_T + 2 * CLR + 2 * t_wall) * (TANK_RELIEF_Z1 - TANK_Z0)    # lost per unit
    v_net = v_gross - 2 * v_pocket
    v_fit = 0.02                                          # baffles, pickups, fittings (assumption)
    rho_w = 998.2
    v_water = water_kg / rho_w
    ullage = 0.03                                         # expansion and slosh allowance (assumption)
    v_need = v_water * (1 + ullage) + v_fit
    plan = 2 * (l - 2 * t_wall) * (w - 2 * t_wall)
    area_al = 2 * 2 * (l * w + l * h + w * h)
    kg_shell = 2700.0 * t_wall * area_al
    return dict(v_unit=v_unit, v_gross=v_gross, v_pocket=v_pocket, v_net=v_net, v_water=v_water, v_need=v_need,
                margin=v_net - v_need, max_water=(v_net - v_fit) / (1 + ullage) * rho_w, kg_shell=kg_shell, plan=plan)


def mass_report(verbose: bool = True) -> dict:
    fails = check_item_hosts()
    r = ledger()
    ok_x = abs(r["x_cg"]) <= 0.0015
    half = OPERATING_MASS / 2
    ok_bog = abs(r["front"] - half) <= 25 and abs(r["rear"] - half) <= 25
    ok_sum = (abs(r["sub_kg"] - 19845) < 1e-6 and abs(r["cont"] - 1508.22) < 1e-6
              and abs(r["ballast"] - 46.78) < 1e-6)
    if not ok_x:
        fails.append(f"MASS: longitudinal CoG {r['x_cg']*1000:+.2f} mm exceeds the 1.5 mm limit")
    if not ok_bog:
        fails.append(f"MASS: bogie loads {r['front']:.0f}/{r['rear']:.0f} kg are not within 25 kg of {half:,.0f} kg")
    if not ok_sum:
        fails.append("MASS: subtotal / contingency / ballast differ from the current-design figures "
                     "(19,845 / 1,508.2 / 46.8 kg)")
    if not (0.76 <= r["z_cg"] <= 0.89):       # rev E: about 0.78 m; the safety kit sits higher than lead ballast, and
        fails.append(f"MASS: vertical CoG {r['z_cg']:.3f} m is outside 0.76..0.89 m")   # the roll hoops higher still
    b = ballast_check(r["ballast"])
    t = tank_check()
    if b["short_92"] > 0:
        fails.append(f"BALLAST: {r['ballast']:,.0f} kg of lead does not fit at 92 % fill "
                     f"(short {b['short_92']:,.0f} kg)")
    if t["margin"] < 0:
        fails.append(f"TANK: the water tank is {-t['margin']*1000:.0f} L short")
    if verbose:
        print(f"Mass subtotal {r['sub_kg']:,.0f} kg + contingency {r['cont']:,.0f} kg + ballast "
              f"{r['ballast']:,.0f} kg = {OPERATING_MASS:,.0f} kg")
        print(f"CoG from placed solids: x = {r['x_cg']*1000:+.2f} mm, z = {r['z_cg']:.4f} m")
        print(f"Bogie loads (lever rule): front {r['front']:,.1f} kg, rear {r['rear']:,.1f} kg; "
              f"axles {r['axle_front']:,.1f} / {r['axle_rear']:,.1f} kg")
        print(f"Load transfer at F = mu m g = {r['f_adh']/1000:.2f} kN: +/-{r['dn_bogie']:.0f} kg per bogie "
              f"(+/-{r['dn_axle']:.0f} kg per axle).  Traction: trailing bogie {r['rear_trac']:,.0f} kg, "
              f"leading {r['front_trac']:,.0f} kg.  Braking: leading {r['front_brake']:,.0f} kg, "
              f"trailing {r['rear_brake']:,.0f} kg.")
        print(f"Ballast pocket {b['vol']:.3f} m3 holds {b['cap']:,.0f} kg of lead at 100 % fill; "
              f"{r['ballast']:,.0f} kg needs {b['fill_needed']*100:.1f} % fill (92 % practical: "
              f"{b['cap_92']:,.0f} kg, margin {-b['short_92']:,.0f} kg).")
        print(f"Water tank: net internal {t['v_net']:.3f} m3 (two flange pockets deducted), needed "
              f"{t['v_need']:.3f} m3 (1,200 kg + 3 % ullage + 0.02 m3 fittings): margin {t['margin']*1000:.0f} L.")
    if fails:
        raise CadCheckError("\n".join(f"  - {f}" for f in fails))
    return r


# ============================================================================
# CadQuery geometry
# ============================================================================
COLORS = {"chassis": (0.35, 0.35, 0.40), "buffers": (0.75, 0.75, 0.78), "bogie": (0.15, 0.15, 0.17),
          "driveline": (0.60, 0.45, 0.15), "equip": (0.80, 0.35, 0.10), "skirt": (0.55, 0.60, 0.65),
          "shell": (0.85, 0.87, 0.90), "ref": (0.45, 0.45, 0.45)}
EQUIP_COLORS = {"boiler": (0.85, 0.25, 0.10), "tank": (0.20, 0.45, 0.85), "ballast": (0.30, 0.30, 0.34),
                "turbine": (0.90, 0.70, 0.15), "gearbox": (0.55, 0.55, 0.20), "clutch": (0.55, 0.55, 0.20),
                "lpg": (0.25, 0.65, 0.25), "cab": (0.60, 0.80, 0.90), "crew": (0.95, 0.80, 0.65),
                "crush": (0.95, 0.75, 0.05), "bulkhead": (0.55, 0.12, 0.10), "firesys": (0.85, 0.10, 0.10),
                "chute": (0.95, 0.45, 0.05), "vent": (0.45, 0.45, 0.48), "fan": (0.10, 0.55, 0.60),
                "airduct": (0.55, 0.75, 0.85), "flue": (0.40, 0.32, 0.30), "vaporiser": (0.45, 0.75, 0.30),
                "relief": (0.95, 0.50, 0.05), "gasvalves": (0.95, 0.85, 0.10), "gasline": (0.95, 0.85, 0.10),
                "gasstub": (0.95, 0.85, 0.10), "duct": (0.70, 0.72, 0.76), "oilcooler": (0.62, 0.30, 0.70),
                "oilpump": (0.45, 0.20, 0.55), "plantfan": (0.30, 0.80, 0.75), "cabfan": (0.30, 0.80, 0.75),
                "battfan": (0.30, 0.80, 0.75), "hoop": (0.82, 0.18, 0.18), "headrest": (0.82, 0.18, 0.18),
                "breathair": (0.85, 0.10, 0.10), "autostop": (0.20, 0.65, 0.35), "protect": (0.40, 0.50, 0.65),
                "recorder": (0.95, 0.45, 0.05), "guide": (0.82, 0.18, 0.18), "sensor": (0.20, 0.65, 0.35)}


DETAIL_COLORS = {"tank": (0.20, 0.45, 0.85), "wheel": (0.30, 0.30, 0.32), "axle": (0.55, 0.55, 0.58), "axlebox": (0.22, 0.22, 0.25),
                 "spring": (0.85, 0.30, 0.08), "damper": (0.85, 0.70, 0.10), "fd": (0.45, 0.45, 0.20),
                 "yawdamp": (0.60, 0.20, 0.75),
                 "disc": (0.60, 0.60, 0.62), "calliper": (0.75, 0.12, 0.12), "frame": (0.15, 0.15, 0.17),
                 "buf": (0.75, 0.75, 0.78), "coupler": (0.30, 0.30, 0.33), "shaft": (0.60, 0.45, 0.15),
                 "deck": (0.35, 0.35, 0.40), "casing": (0.62, 0.42, 0.34), "burner": (0.15, 0.40, 0.95),
                 "coilsh": (0.85, 0.12, 0.08), "coilev": (0.95, 0.45, 0.08), "coileco": (0.95, 0.78, 0.15),
                 "fan": (0.10, 0.55, 0.60), "divider": (0.45, 0.08, 0.08), "flue": (0.40, 0.32, 0.30),
                 "relpanel": (0.95, 0.50, 0.05), "relhatch": (0.95, 0.50, 0.05), "hoop": (0.82, 0.18, 0.18),
                 "turbine": (0.90, 0.70, 0.15), "burst": (0.55, 0.12, 0.10), "tshaft": (0.60, 0.45, 0.15)}


def _mm(x):
    return x * 1000.0


# Tessellation for the STL and GLB (mm, radians).  Absolute deflection, so large wheels stay round while small
# coil wires do not explode into millions of triangles; the coils use a coarser setting.
MESH_LIN, MESH_ANG = 0.25, 0.30
MESH_COIL_LIN, MESH_COIL_ANG = 0.40, 0.60


def build_geometry(body: str = "casing"):
    """Returns (assembly, compound, notes, problems).  Imports CadQuery lazily.  `problems` lists any built
    shape that is invalid, empty, or whose bounding box differs from the analytic one by more than 0.5 mm.
    body: "casing" (default) the streamlined casing of casing_geometry.py round the equipment; "legacy" the earlier
    wedge-nose shell round the same equipment (for comparison pictures); "none" the equipment alone."""
    if body not in ("casing", "legacy", "none"):
        raise ValueError(f"unknown body {body!r}")
    import cadquery as cq

    def make_envelope(s: Solid):
        if s.kind == "box":
            x0, x1, y0, y1, z0, z1 = s.aabb
            return cq.Solid.makeBox(_mm(x1 - x0), _mm(y1 - y0), _mm(z1 - z0), cq.Vector(_mm(x0), _mm(y0), _mm(z0)))
        xc, zc, r, y0, y1, _ = s.v
        return cq.Solid.makeCylinder(_mm(r), _mm(y1 - y0), cq.Vector(_mm(xc), _mm(y0), _mm(zc)),
                                     cq.Vector(0, 1, 0))

    def make_detail(d: Detail):
        k, v = d.kind, d.v
        if k == "box":
            x0, x1, y0, y1, z0, z1 = v
            return cq.Solid.makeBox(_mm(x1 - x0), _mm(y1 - y0), _mm(z1 - z0), cq.Vector(_mm(x0), _mm(y0), _mm(z0)))
        if k == "ecx":                                   # YZ plane: local x = world y, local y = world z, normal +x
            x0, x1, yc, zc, ay, az = v
            wp = cq.Workplane("YZ", origin=(_mm(x0), 0, 0)).center(_mm(yc), _mm(zc))
            wp = wp.circle(_mm(ay)) if abs(ay - az) < 1e-12 else wp.ellipse(_mm(ay), _mm(az))
            return wp.extrude(_mm(x1 - x0)).val()
        if k == "ecz":
            xc, yc, r, z0, z1 = v
            return cq.Solid.makeCylinder(_mm(r), _mm(z1 - z0), cq.Vector(_mm(xc), _mm(yc), _mm(z0)),
                                         cq.Vector(0, 0, 1))
        if k == "cyl":
            xc, zc, r, y0, y1 = v
            return cq.Solid.makeCylinder(_mm(r), _mm(y1 - y0), cq.Vector(_mm(xc), _mm(y0), _mm(zc)),
                                         cq.Vector(0, 1, 0))
        if k == "rev":                                   # profile drawn as (r, y) in XY, revolved about world y
            xc, zc, pts = v
            wp = cq.Workplane("XY").polyline([(_mm(r), _mm(y)) for y, r in pts]).close()
            return wp.revolve(360, (0, 0, 0), (0, 1, 0)).translate((_mm(xc), 0, _mm(zc))).val()
        if k == "polyy":                                 # XZ plane: local x = world x, local y = world z, normal -y
            y0, y1, pts = v
            wp = cq.Workplane("XZ", origin=(0, _mm(y1), 0)).polyline([(_mm(x), _mm(z)) for x, z in pts]).close()
            return wp.extrude(_mm(y1 - y0)).val()
        if k == "polyx":
            x0, x1, pts = v
            wp = cq.Workplane("YZ", origin=(_mm(x0), 0, 0)).polyline([(_mm(y), _mm(z)) for y, z in pts]).close()
            return wp.extrude(_mm(x1 - x0)).val()
        if k == "polyz":
            z0, z1, pts = v
            wp = cq.Workplane("XY", origin=(0, 0, _mm(z0))).polyline([(_mm(x), _mm(y)) for x, y in pts]).close()
            return wp.extrude(_mm(z1 - z0)).val()
        xc, yc, rm, rw, z0, z1, turns = v                # coil: swept circle along a helix
        h = z1 - z0 - 2 * rw
        helix = cq.Wire.makeHelix(_mm(h / turns), _mm(h), _mm(rm))
        wp = cq.Workplane("XZ").center(_mm(rm), 0).circle(_mm(rw)).sweep(cq.Workplane(obj=helix), isFrenet=True)
        return wp.translate((_mm(xc), _mm(yc), _mm(z0 + rw))).val()

    from OCP.BRepMesh import BRepMesh_IncrementalMesh

    problems: list[str] = []
    assy = cq.Assembly(name="Steam170_PWR")

    def add(shape, name, col, alpha=1.0, lin=MESH_LIN, ang=MESH_ANG):
        BRepMesh_IncrementalMesh(shape.wrapped, lin, False, ang, True)      # attach the triangulation once
        assy.add(shape, name=name, color=cq.Color(*col, alpha))

    for s in SOLIDS:
        if s.name == "shellenv" or s.name in REPLACED:
            continue                                     # shell is built below; replaced envelopes are drawn as details
        if s.name == "chute" and body == "legacy":
            continue                                     # the canister is in the casing's rear cap, outside the old shell
        col = (EQUIP_COLORS.get(s.tag, COLORS[s.grp]) if s.grp == "equip" or s.tag in ("guide", "sensor")
               else COLORS[s.grp])
        add(make_envelope(s), s.name, col)
    for d in DETAILS:
        try:
            shape = make_detail(d)
        except Exception as exc:                         # noqa: BLE001 - report every failing shape, not just the first
            problems.append(f"{d.name} ({d.kind}): construction failed: {exc!r}")
            continue
        bb, want = shape.BoundingBox(), d.aabb
        got = (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
        if not shape.isValid() or shape.Volume() <= 0:
            problems.append(f"{d.name} ({d.kind}): invalid or empty solid (volume {shape.Volume():.1f} mm3)")
        elif max(abs(g - _mm(w)) for g, w in zip(got, want)) > 0.5:
            problems.append(f"{d.name} ({d.kind}): built box differs from the analytic one by "
                            f"{max(abs(g - _mm(w)) for g, w in zip(got, want)):.2f} mm")
        col = DETAIL_COLORS.get(d.tag, COLORS[d.grp])
        if d.kind == "coil":
            add(shape, d.name, col, lin=MESH_COIL_LIN, ang=MESH_COIL_ANG)
        else:
            add(shape, d.name, col)

    if body == "legacy":
        # ---- hollow shell: side profile x plan profile, open underneath (the deck is the floor)
        def side_pts(inner: bool):
            if not inner:
                return [(-HALF_L, KEEP_Z), (HALF_L, KEEP_Z), (HALF_L, ROOF_NOSE_Z), (X_NOSE_TAPER, ROOF_FULL_Z),
                        (X_TAIL_TAPER, ROOF_FULL_Z), (-HALF_L, ROOF_TAIL_Z)]
            xs = [-HALF_L + SHELL_T, HALF_L - SHELL_T]
            return ([(xs[0], KEEP_Z - 0.1), (xs[1], KEEP_Z - 0.1), (xs[1], roof_z(xs[1]) - SHELL_T),
                     (X_NOSE_TAPER, ROOF_FULL_Z - SHELL_T), (X_TAIL_TAPER, ROOF_FULL_Z - SHELL_T),
                     (xs[0], roof_z(xs[0]) - SHELL_T)])

        def prism(inner: bool):
            side = (cq.Workplane("XZ").polyline([(_mm(x), _mm(z)) for x, z in side_pts(inner)]).close()
                    .extrude(_mm(HW_FULL + 0.2), both=True))
            plan = (cq.Workplane("XY").polyline([(_mm(x), _mm(y)) for x, y in plan_pts(SHELL_T if inner else 0.0)])
                    .close().extrude(_mm(ROOF_FULL_Z + 0.5)))
            return side.intersect(plan)

        def canopy(inner: bool):
            t = SHELL_T if inner else 0.0
            zb = KEEP_Z - 0.1 if inner else KEEP_Z
            pts = [(CAN_X0, zb), (CAN_X0, ROOF_FULL_Z - t), (CAN_X1, CAN_Z - t), (CAN_X2, CAN_Z - t),
                   (CAN_X3, CAN_Z3 - t), (CAN_X3, zb)]
            return (cq.Workplane("XZ").polyline([(_mm(x), _mm(z)) for x, z in pts]).close()
                    .extrude(_mm(CAN_HW - t), both=True))

        hull = prism(False).union(canopy(False)).cut(prism(True).union(canopy(True)))

        # ---- recessed flush glazing: windscreen on the canopy front, canopy and body side windows
        m = (canopy_z(WS_X1) - canopy_z(WS_X0)) / (WS_X1 - WS_X0)
        n = (m, -1.0)                                        # inward normal direction (unnormalised)
        nl = math.hypot(*n)
        inward = (n[0] / nl * GLASS_T, n[1] / nl * GLASS_T)
        p0, p1 = (WS_X0, canopy_z(WS_X0)), (WS_X1, canopy_z(WS_X1))
        ws_pts = [p0, p1, (p1[0] + inward[0], p1[1] + inward[1]), (p0[0] + inward[0], p0[1] + inward[1])]
        glass = []
        ws = (cq.Workplane("XZ").polyline([(_mm(x), _mm(z)) for x, z in ws_pts]).close().extrude(_mm(WS_HW), both=True))
        glass.append(("glazing_windscreen", ws))
        for sy, ya, yb in (("P", HW_FULL - GLASS_T, HW_FULL), ("N", -HW_FULL, -HW_FULL + GLASS_T)):
            sw = cq.Workplane("XY").add(cq.Solid.makeBox(_mm(SW_X1 - SW_X0), _mm(yb - ya), _mm(SW_Z1 - SW_Z0),
                                                        cq.Vector(_mm(SW_X0), _mm(ya), _mm(SW_Z0))))
            glass.append((f"glazing_side_{sy}", sw))
        for sy, ya in (("P", CAN_HW - GLASS_T), ("N", -CAN_HW)):
            cw = cq.Workplane("XY").add(cq.Solid.makeBox(_mm(CSW_X1 - CSW_X0), _mm(GLASS_T), _mm(CSW_Z1 - CSW_Z0),
                                                        cq.Vector(_mm(CSW_X0), _mm(ya), _mm(CSW_Z0))))
            glass.append((f"glazing_canopy_{sy}", cw))
        hatch = cq.Workplane("XY").add(cq.Solid.makeBox(_mm(HATCH_X1 - HATCH_X0), _mm(2 * HATCH_HW), _mm(GLASS_T),
                                                       cq.Vector(_mm(HATCH_X0), _mm(-HATCH_HW), _mm(CAN_Z - GLASS_T))))
        grilles = []                                          # combustion air intakes, flush in the body sides
        for sy, ya in (("P", HW_FULL - GLASS_T), ("N", -HW_FULL)):
            gr = cq.Workplane("XY").add(cq.Solid.makeBox(_mm(GRILLE_X1 - GRILLE_X0), _mm(GLASS_T), _mm(GRILLE_Z1 - GRILLE_Z0),
                                                        cq.Vector(_mm(GRILLE_X0), _mm(ya), _mm(GRILLE_Z0))))
            grilles.append((f"grille_{sy}", gr))
        for _, g in glass + grilles:
            hull = hull.cut(g)
        hull = hull.cut(hatch)
        for d in DETAILS:                                    # openings for the explosion relief hatches (drawn as details)
            if d.tag == "relhatch":
                x0, x1, y0, y1, z0, z1 = d.aabb
                hull = hull.cut(cq.Workplane("XY").add(cq.Solid.makeBox(
                    _mm(x1 - x0), _mm(y1 - y0), _mm(z1 - z0), cq.Vector(_mm(x0), _mm(y0), _mm(z0)))))
        if hull.solids().size() != 1:
            problems.append(f"shell: expected one solid, got {hull.solids().size()}")
        add(hull.val(), "shell_carbon", (0.85, 0.87, 0.90), 0.55)
        add(hatch.val(), "hatch_canopy", (0.85, 0.20, 0.15))
        for name, g in glass:
            add(g.val(), name, (0.1, 0.15, 0.25), 0.8)
        for name, g in grilles:
            add(g.val(), name, (0.12, 0.12, 0.13))

    if body == "casing":
        import casing_geometry
        equipment = assy
        parts = casing_geometry.casing_parts(BODY_VARIANT)
        assy = casing_geometry.body_model(BODY_VARIANT, equipment, parts, lin=1.0, ang=0.3)
        left = casing_geometry.check_caps(parts, lambda n: equipment.objects[n].obj)
        if left > 0:
            problems.append(f"end caps: {left} litres of buffer and draw hook stick out of them")
    compound = assy.toCompound()
    detail_note = (f"{len(DETAILS)} detail shapes (wheels, axles, axleboxes, springs, dampers, frames, discs, callipers, "
                   f"final drives, buffers, couplers, deck, boiler casings, dividing walls, burners, relief panels, tube bank "
                   f"zones, flue passages, fans) replace {len(REPLACED)} checked envelopes; other equipment and the "
                   f"remaining chassis members are still bounding boxes")
    if body == "legacy":
        notes = ["the earlier body: hollow carbon shell (30 mm along y and z), open underneath, wedge nose with chamfered "
                 "corners, boat-tail, raised cockpit canopy with an escape hatch panel, air intake grille each side, "
                 "four explosion relief hatches in the roof",
                 detail_note,
                 "buffers shown extended (rail-running); shroud/retract mechanism not modelled",
                 "diffuser: no useful underbody upsweep fits above the 0.98 m keep-out; omitted"]
    elif body == "casing":
        notes = ["streamlined casing (casing_geometry.py, CASING.md): smooth sides, skirts, belly pan, teardrop canopy and "
                 "removable end caps over the buffers and draw hooks, with flush glazing, air intake grilles, an escape "
                 "hatch, relief hatches and the parachute canister's door; skin only, with no frames, fixings, hinges or "
                 "access doors",
                 detail_note,
                 "buffers shown extended (rail-running) inside the end caps; shroud/retract mechanism not modelled"]
    else:
        notes = [detail_note, "no body: equipment, chassis and bogies only"]
    return assy, compound, notes, problems


def export_all(assy, compound) -> dict:
    import cadquery as cq
    results = {}
    try:
        assy.save("Steam170_PWR_assembly.step", exportType="STEP")
        results["step"] = "OK"
    except Exception as exc:                                   # noqa: BLE001 - keep the script running
        results["step"] = f"FAILED: {exc!r}"
    try:
        ok = compound.exportStl("Steam170_PWR_assembly.stl", tolerance=MESH_COIL_LIN, angularTolerance=MESH_COIL_ANG,
                                relative=False)           # the loosest setting used, so nothing is re-meshed
        results["stl"] = "OK" if ok else "FAILED: exportStl returned False"
    except Exception as exc:                                   # noqa: BLE001
        results["stl"] = f"FAILED: {exc!r}"
    try:                                                       # optional: named, coloured parts for Blender
        assy.save("Steam170_PWR_assembly.glb", exportType="GLTF", tolerance=MESH_COIL_LIN,
                  angularTolerance=MESH_COIL_ANG)         # reuses the triangulation attached in build_geometry
        results["glb"] = "OK"
    except Exception as exc:                                   # noqa: BLE001
        results["glb"] = f"FAILED (optional): {exc!r}"
    return results


# ============================================================================
# OpenSCAD emission and consistency check
# ============================================================================
def _param_block_lines() -> list[str]:
    src = open(__file__, encoding="utf-8").read().splitlines()
    a = next(i for i, ln in enumerate(src) if ln.strip().startswith("# --- PARAM BLOCK BEGIN"))
    b = next(i for i, ln in enumerate(src) if ln.strip().startswith("# --- PARAM BLOCK END"))
    out = []
    for ln in src[a + 1:b]:
        s = ln.rstrip()
        if not s.strip():
            continue
        if s.lstrip().startswith("#"):
            out.append("// " + s.lstrip()[1:].strip())
            continue
        code, _, comment = s.partition("#")
        code = code.strip()
        out.append(f"{code};" + (f"  // {comment.strip()}" if comment.strip() else ""))
    return out


SCAD_TEMPLATE = r'''// ============================================================================
// steam170.scad -- Steam 170-PWR (Power-to-Weight Ratio) parametric assembly (OpenSCAD), rev E
// Preliminary open-source concept study. NOT a certified design. No affiliation with,
// or endorsement by, any railway operator, manufacturer or heritage body.
//
// Same equipment, chassis and bogies as steam170_cad.py.  The parameter block and the two tables below are
// generated from that script (python steam170_cad.py --emit-scad steam170.scad);
// verify with --check-scad.  Units: metres in the parameter block; the model is scaled
// to millimetres at the end so STL export matches the CadQuery file.
//
// THE BODY DRAWN HERE IS THE EARLIER WEDGE-NOSE SHELL, NOT THE STREAMLINED CASING.  The casing (the body of the
// design, casing_geometry.py and CASING.md) is built in CadQuery only.  It contains this shell's envelope, which
// the checks below still use for the equipment, and the parachute canister sits in the casing's rear end cap, so it
// is drawn here behind the shell.
//
// --check-scad proves that the parameters and both tables match the Python script; it cannot prove
// that OpenSCAD accepts or renders the file.  The assert() checks and the detail shapes have been run
// in a WebAssembly build of OpenSCAD; the full assembly has not been rendered.
//
// Render / export:  openscad -o Steam170_PWR_assembly_scad.stl steam170.scad
// The checks below use assert(): any overlap, zero-clearance contact or detail shape outside its
// envelope stops the render with an error naming the offenders.
// ============================================================================

// ---- PARAMETER BLOCK (metres) ---------------------------------------------
@@PARAMS@@
// ---- END PARAMETER BLOCK ---------------------------------------------------

// ---- hull envelope: shell skin roof height and half width, piecewise linear in x ----
ROOF_PTS = @@ROOF_PTS@@;
HW_PTS   = @@HW_PTS@@;
CAN_PTS  = @@CAN_PTS@@;

function interp(p, x, i = 0) =
    x <= p[0][0] ? p[0][1] :
    i >= len(p) - 1 ? p[len(p) - 1][1] :
    x <= p[i+1][0] ? p[i][1] + (p[i+1][1] - p[i][1]) * (x - p[i][0]) / (p[i+1][0] - p[i][0]) :
    interp(p, x, i + 1);
function roof_z(x) = interp(ROOF_PTS, x);
function half_w(x) = interp(HW_PTS, x);
function canopy_z(x) = (x >= CAN_X0 && x <= CAN_X3) ? interp(CAN_PTS, x) : 0;
// skin height above a point at x whose widest edge is ym: the canopy only helps inside its own walls
function top_z(x, ym) = ym <= CAN_HW - SHELL_T + 1e-6 ? max(roof_z(x), canopy_z(x)) : roof_z(x);

// ---- CHECKED ENVELOPE TABLE: [name, group, tag, kind, v1..v6, inside]
//   box: v = x0 x1 y0 y1 z0 z1        cyl (axis along y): v = xc zc R y0 y1 0
SOLIDS = [
@@SOLIDS@@
];

// ---- DETAIL TABLE (the shapes that are drawn): [name, group, tag, kind, args, parents]
//   box   [x0, x1, y0, y1, z0, z1]        ecx   [x0, x1, yc, zc, ay, az]   elliptical cylinder along x
//   ecz   [xc, yc, r, z0, z1]             cyl   [xc, zc, r, y0, y1]        circular cylinder along y
//   rev   [xc, zc, [[y, r], ...]]         profile revolved about the y-parallel axis through (xc, zc)
//   polyy [y0, y1, [[x, z], ...]]         polyx [x0, x1, [[y, z], ...]]    polyz [z0, z1, [[x, y], ...]]
//   coil  [xc, yc, rm, rw, z0, z1, turns] helical coil along z (mean radius, wire radius)
// Each shape lies inside the envelope(s) named in `parents` (asserted below); the envelopes listed in
// REPLACED are drawn as these shapes instead of as boxes.
DETAILS = [
@@DETAILS@@
];
REPLACED = @@REPLACED@@;

GROUP_COLORS  = @@GROUPCOLORS@@;
EQUIP_COLORS  = @@EQUIPCOLORS@@;
DETAIL_COLORS = @@DETAILCOLORS@@;

SELF_EXEMPT  = @@SELF_EXEMPT@@;
RELIEF_TAGS  = @@RELIEF@@;
GROUP_EXEMPT = @@GROUP_EXEMPT@@;
BONDED_TAGS  = @@BONDED@@;
NOT_BODY_MOUNTED = @@NBM@@;
KEEPOUT_BY_DESIGN = @@KBD@@;

// ---- helpers ---------------------------------------------------------------
function has(list, v) = len([for (e = list) if (e == v) 1]) > 0;
function lookup(tbl, key, dflt) = let (m = [for (e = tbl) if (e[0] == key) e[1]]) len(m) > 0 ? m[0] : dflt;

function aabb(s) = s[3] == "box" ? [s[4], s[5], s[6], s[7], s[8], s[9]]
                                 : [s[4]-s[6], s[4]+s[6], s[7], s[8], s[5]-s[6], s[5]+s[6]];
function axgap(a0, a1, b0, b1) = max(a0 - b1, b0 - a1);
function bbgap(a, b) = max(axgap(a[0],a[1],b[0],b[1]), axgap(a[2],a[3],b[2],b[3]), axgap(a[4],a[5],b[4],b[5]));
function clampv(v, lo, hi) = min(max(v, lo), hi);
function cylbox_gap(c, bx, rr) =
    let (ab = aabb(bx),
         gy = axgap(c[7], c[8], ab[2], ab[3]),
         d  = norm([clampv(c[4], ab[0], ab[1]) - c[4], clampv(c[5], ab[4], ab[5]) - c[5]]) - (c[6] - rr))
    max(gy, d);
function relief(a, b) = len([for (p = RELIEF_TAGS)
    if ((a[2] == p[0] && b[2] == p[1]) || (a[2] == p[1] && b[2] == p[0])) 1]) > 0;
function gap(a, b) = (a[3] == "cyl" && b[3] == "box") ? cylbox_gap(a, b, relief(a, b) ? FLANGE_H : 0)
                   : (a[3] == "box" && b[3] == "cyl") ? cylbox_gap(b, a, relief(a, b) ? FLANGE_H : 0)
                   : bbgap(aabb(a), aabb(b));
function tag_bonded(a, b) = len([for (p = BONDED_TAGS)
    if ((a[2] == p[0] && b[2] == p[1]) || (a[2] == p[1] && b[2] == p[0])) 1]) > 0;
function grp_exempt(a, b) = len([for (p = GROUP_EXEMPT)
    if ((a[1] == p[0] && (p[1] == "*" || b[1] == p[1])) || (b[1] == p[0] && (p[1] == "*" || a[1] == p[1]))) 1]) > 0;
function exempt(a, b) = (a[1] == b[1] && has(SELF_EXEMPT, a[1])) || grp_exempt(a, b) || tag_bonded(a, b);

N = len(SOLIDS);
EPS = 1e-6;

// ---- checks (assert stops the render) ----------------------------------------
bad_pairs = [for (i = [0:N-2]) for (j = [i+1:N-1]) if (!exempt(SOLIDS[i], SOLIDS[j]))
             let (g = gap(SOLIDS[i], SOLIDS[j])) if (g < CLR - EPS) [SOLIDS[i][0], SOLIDS[j][0], g]];
assert(len(bad_pairs) == 0, str("INTERFERENCE / CLEARANCE < ", CLR*1000, " mm: ", bad_pairs));

bad_keep = [for (s = SOLIDS) if (!has(NOT_BODY_MOUNTED, s[1]) && !has(KEEPOUT_BY_DESIGN, s[2]))
            let (b = aabb(s))
            for (xb = [BOGIE_X, -BOGIE_X])
            if (b[0] < xb + KEEP_HALF - EPS && b[1] > xb - KEEP_HALF + EPS && b[4] < KEEP_Z - EPS) s[0]];
assert(len(bad_keep) == 0, str("BOGIE KEEP-OUT violated by: ", bad_keep));

function xs_of(b) = concat(
    [for (x = concat([b[0], b[1]], [for (p = ROOF_PTS) p[0]], [for (p = HW_PTS) p[0]], [for (p = CAN_PTS) p[0]]))
     if (x >= b[0] && x <= b[1]) x],
    [for (i = [1 : 39]) b[0] + (b[1] - b[0]) * i / 40]);
bad_hull = [for (s = SOLIDS) if (s[10])
            let (b = aabb(s), ym = max(abs(b[2]), abs(b[3])))
            if (len([for (x = xs_of(b))
                     if (b[5] > top_z(x, ym) - SHELL_T + EPS || ym > half_w(x) - SHELL_T + EPS) x]) > 0) s[0]];
assert(len(bad_hull) == 0, str("OUTSIDE SHELL ENVELOPE: ", bad_hull));

// detail shapes: bounding box of each shape inside the union box of its parent envelopes
function find_solid(name) = [for (s = SOLIDS) if (s[0] == name) s][0];
function pmin(pts, i) = min([for (p = pts) p[i]]);
function pmax(pts, i) = max([for (p = pts) p[i]]);
function daabb(d) =
    let (a = d[4], k = d[3])
    k == "box"   ? [a[0], a[1], a[2], a[3], a[4], a[5]] :
    k == "ecx"   ? [a[0], a[1], a[2]-a[4], a[2]+a[4], a[3]-a[5], a[3]+a[5]] :
    k == "ecz"   ? [a[0]-a[2], a[0]+a[2], a[1]-a[2], a[1]+a[2], a[3], a[4]] :
    k == "cyl"   ? [a[0]-a[2], a[0]+a[2], a[3], a[4], a[1]-a[2], a[1]+a[2]] :
    k == "coil"  ? [a[0]-a[2]-a[3], a[0]+a[2]+a[3], a[1]-a[2]-a[3], a[1]+a[2]+a[3], a[4], a[5]] :
    k == "rev"   ? [a[0]-pmax(a[2], 1), a[0]+pmax(a[2], 1), pmin(a[2], 0), pmax(a[2], 0),
                    a[1]-pmax(a[2], 1), a[1]+pmax(a[2], 1)] :
    k == "polyy" ? [pmin(a[2], 0), pmax(a[2], 0), a[0], a[1], pmin(a[2], 1), pmax(a[2], 1)] :
    k == "polyx" ? [a[0], a[1], pmin(a[2], 0), pmax(a[2], 0), pmin(a[2], 1), pmax(a[2], 1)] :
                   [pmin(a[2], 0), pmax(a[2], 0), pmin(a[2], 1), pmax(a[2], 1), a[0], a[1]];
function union_box(names) =
    let (bb = [for (n = names) aabb(find_solid(n))])
    [min([for (b = bb) b[0]]), max([for (b = bb) b[1]]), min([for (b = bb) b[2]]),
     max([for (b = bb) b[3]]), min([for (b = bb) b[4]]), max([for (b = bb) b[5]])];
function within(b, e) = b[0] >= e[0]-EPS && b[1] <= e[1]+EPS && b[2] >= e[2]-EPS && b[3] <= e[3]+EPS
                        && b[4] >= e[4]-EPS && b[5] <= e[5]+EPS;
bad_details = [for (d = DETAILS) if (!within(daabb(d), union_box(d[5]))) d[0]];
assert(len(bad_details) == 0, str("DETAIL SHAPE OUTSIDE ITS ENVELOPE: ", bad_details));

// ---- geometry ----------------------------------------------------------------
module solid(s) {
    if (s[3] == "box")
        translate([s[4], s[6], s[8]]) cube([s[5]-s[4], s[7]-s[6], s[9]-s[8]]);
    else
        translate([s[4], s[7], s[5]]) rotate([-90, 0, 0]) cylinder(r = s[6], h = s[8]-s[7], $fn = 64);
}

module ecx(x0, x1, yc, zc, ay, az)      // rotate maps local z to +x, local x to -z, local y to y
    translate([x0, yc, zc]) rotate([0, 90, 0]) scale([az, ay, 1]) cylinder(r = 1, h = x1 - x0, $fn = 48);
module ecz(xc, yc, r, z0, z1)
    translate([xc, yc, z0]) cylinder(r = r, h = z1 - z0, $fn = 32);
module cyly(xc, zc, r, y0, y1)
    translate([xc, y0, zc]) rotate([-90, 0, 0]) cylinder(r = r, h = y1 - y0, $fn = 64);
module rev(xc, zc, pts)                 // polygon x = radius, y = axial; rotate maps the axial z to +y
    translate([xc, 0, zc]) rotate([-90, 0, 0]) rotate_extrude($fn = 96) polygon([for (p = pts) [p[1], p[0]]]);
module polyy(y0, y1, pts)               // rotate([90,0,0]) maps polygon y to z and extrusion to -y
    translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(height = y1 - y0) polygon(pts);
module polyx(x0, x1, pts)               // rotate([90,0,90]) maps polygon x to y, polygon y to z, extrusion to +x
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = x1 - x0) polygon(pts);
module polyz(z0, z1, pts)
    translate([0, 0, z0]) linear_extrude(height = z1 - z0) polygon(pts);
module coil(xc, yc, rm, rw, z0, z1, turns) {
    // wire = circle of radius rw in the plane spanned by the radial direction and z, swept along the helix of
    // mean radius rm (the same surface as the CadQuery sweep); one polyhedron, no CSG
    K = 24;  M = 12;                    // steps per turn, points round the wire
    S = ceil(turns * K);
    h = z1 - z0 - 2*rw;
    pts = [for (i = [0 : S]) for (j = [0 : M - 1])
           let (ph = 360*turns*i/S, th = 360*j/M, rr = rm + rw*cos(th))
           [xc + rr*cos(ph), yc + rr*sin(ph), z0 + rw + h*i/S + rw*sin(th)]];
    side = [for (i = [0 : S - 1]) for (j = [0 : M - 1])
            [i*M + j, i*M + (j+1)%M, (i+1)*M + (j+1)%M, (i+1)*M + j]];
    polyhedron(points = pts, faces = concat(side, [[for (j = [M - 1 : -1 : 0]) j], [for (j = [0 : M - 1]) S*M + j]]),
               convexity = 10);
}
module detail(d) {
    a = d[4];
    if (d[3] == "box") translate([a[0], a[2], a[4]]) cube([a[1]-a[0], a[3]-a[2], a[5]-a[4]]);
    else if (d[3] == "ecx") ecx(a[0], a[1], a[2], a[3], a[4], a[5]);
    else if (d[3] == "ecz") ecz(a[0], a[1], a[2], a[3], a[4]);
    else if (d[3] == "cyl") cyly(a[0], a[1], a[2], a[3], a[4]);
    else if (d[3] == "rev") rev(a[0], a[1], a[2]);
    else if (d[3] == "polyy") polyy(a[0], a[1], a[2]);
    else if (d[3] == "polyx") polyx(a[0], a[1], a[2]);
    else if (d[3] == "polyz") polyz(a[0], a[1], a[2]);
    else if (d[3] == "coil") coil(a[0], a[1], a[2], a[3], a[4], a[5], a[6]);
}

function side_pts_outer() = [[-HALF_L, KEEP_Z], [HALF_L, KEEP_Z], [HALF_L, ROOF_NOSE_Z],
                             [X_NOSE_TAPER, ROOF_FULL_Z], [X_TAIL_TAPER, ROOF_FULL_Z], [-HALF_L, ROOF_TAIL_Z]];
function side_pts_inner() = [[-HALF_L+SHELL_T, KEEP_Z-0.1], [HALF_L-SHELL_T, KEEP_Z-0.1],
                             [HALF_L-SHELL_T, roof_z(HALF_L-SHELL_T)-SHELL_T],
                             [X_NOSE_TAPER, ROOF_FULL_Z-SHELL_T], [X_TAIL_TAPER, ROOF_FULL_Z-SHELL_T],
                             [-HALF_L+SHELL_T, roof_z(-HALF_L+SHELL_T)-SHELL_T]];
// plan outline: the +y half follows HW_PTS (end points moved in by t, half width reduced by t), then mirrored
function plan_xs(t) = concat([-(HALF_L - t)], [for (i = [1 : len(HW_PTS) - 2]) HW_PTS[i][0]], [HALF_L - t]);
function plan_half(t) = [for (x = plan_xs(t)) [x, half_w(x) - t]];
function plan_pts(t) = let (h = plan_half(t))
                       concat(h, [for (i = [len(h) - 1 : -1 : 0]) [h[i][0], -h[i][1]]]);

module prism(inner) {
    t = inner ? SHELL_T : 0;
    intersection() {
        rotate([90, 0, 0]) linear_extrude(height = 2*(HW_FULL+0.2), center = true)
            polygon(inner ? side_pts_inner() : side_pts_outer());
        linear_extrude(height = ROOF_FULL_Z + 0.5) polygon(plan_pts(t));
    }
}

module windscreen_prism() {
    m = (canopy_z(WS_X1) - canopy_z(WS_X0)) / (WS_X1 - WS_X0);
    nl = sqrt(m*m + 1);
    ix = m / nl * GLASS_T;  iz = -1 / nl * GLASS_T;
    p0 = [WS_X0, canopy_z(WS_X0)];  p1 = [WS_X1, canopy_z(WS_X1)];
    rotate([90, 0, 0]) linear_extrude(height = 2*WS_HW, center = true)
        polygon([p0, p1, [p1[0]+ix, p1[1]+iz], [p0[0]+ix, p0[1]+iz]]);
}

module side_window(sy) {
    ya = sy > 0 ? HW_FULL - GLASS_T : -HW_FULL;
    translate([SW_X0, ya, SW_Z0]) cube([SW_X1-SW_X0, GLASS_T, SW_Z1-SW_Z0]);
}

module canopy(inner) {                  // side profile extruded across the canopy half width
    t = inner ? SHELL_T : 0;
    zb = inner ? KEEP_Z - 0.1 : KEEP_Z;
    rotate([90, 0, 0]) linear_extrude(height = 2*(CAN_HW - t), center = true)
        polygon([[CAN_X0, zb], [CAN_X0, ROOF_FULL_Z - t], [CAN_X1, CAN_Z - t], [CAN_X2, CAN_Z - t],
                 [CAN_X3, CAN_Z3 - t], [CAN_X3, zb]]);
}

module canopy_window(sy) {
    ya = sy > 0 ? CAN_HW - GLASS_T : -CAN_HW;
    translate([CSW_X0, ya, CSW_Z0]) cube([CSW_X1-CSW_X0, GLASS_T, CSW_Z1-CSW_Z0]);
}

module hatch() translate([HATCH_X0, -HATCH_HW, CAN_Z - GLASS_T]) cube([HATCH_X1-HATCH_X0, 2*HATCH_HW, GLASS_T]);

module grille(sy) {                     // combustion air intake, flush in the body side
    ya = sy > 0 ? HW_FULL - GLASS_T : -HW_FULL;
    translate([GRILLE_X0, ya, GRILLE_Z0]) cube([GRILLE_X1-GRILLE_X0, GLASS_T, GRILLE_Z1-GRILLE_Z0]);
}

module glazing() {
    windscreen_prism(); side_window(1); side_window(-1); canopy_window(1); canopy_window(-1);
}

module shell() {
    color([0.85, 0.87, 0.90, 0.55])
    difference() {
        difference() { union() { prism(false); canopy(false); } union() { prism(true); canopy(true); } }
        glazing(); hatch(); grille(1); grille(-1);
        for (d = DETAILS) if (d[2] == "relhatch") detail(d);       // explosion relief hatches
    }
    color([0.1, 0.15, 0.25, 0.8]) glazing();
    color([0.85, 0.20, 0.15]) hatch();
    color([0.12, 0.12, 0.13]) { grille(1); grille(-1); }
}

function solid_color(s) = s[1] == "equip" ? lookup(EQUIP_COLORS, s[2], lookup(GROUP_COLORS, s[1], [0.5, 0.5, 0.5]))
                                          : lookup(GROUP_COLORS, s[1], [0.5, 0.5, 0.5]);
function detail_color(d) = lookup(DETAIL_COLORS, d[2], lookup(GROUP_COLORS, d[1], [0.5, 0.5, 0.5]));

module assembly() {
    for (s = SOLIDS) if (s[0] != "shellenv" && !has(REPLACED, s[0])) color(solid_color(s)) solid(s);
    for (d = DETAILS) color(detail_color(d)) detail(d);
    shell();
}

scale(1000) assembly();   // millimetres
'''


def _scad_expr(x) -> str:
    """Nested tuples of expression strings -> an OpenSCAD list literal."""
    return x if isinstance(x, str) else "[" + ", ".join(_scad_expr(i) for i in x) + "]"


def _scad_names(t) -> str:
    return "[" + ", ".join(f'"{x}"' for x in t) + "]"


def _scad_pairs(t) -> str:
    return "[" + ", ".join(f'["{a}", "{b}"]' for a, b in t) + "]"


def _scad_colors(d: dict) -> str:
    return "[" + ", ".join(f'["{k}", [{", ".join(repr(c) for c in v)}]]' for k, v in d.items()) + "]"


def _solid_rows() -> list[str]:
    return [f'["{s.name}", "{s.grp}", "{s.tag}", "{s.kind}", {", ".join(s.exprs)}, '
            f'{"true" if s.inside else "false"}],' for s in SOLIDS]


def _detail_rows() -> list[str]:
    return [f'["{d.name}", "{d.grp}", "{d.tag}", "{d.kind}", {_scad_expr(d.args)}, {_scad_names(d.parents)}],'
            for d in DETAILS]


def _scad_statements() -> dict:
    """Single-line statements that must appear verbatim in the .scad file (checked by --check-scad)."""
    return {
        "ROOF_PTS": _scad_expr(ROOF_PTS_X), "HW_PTS": _scad_expr(HW_PTS_X), "CAN_PTS": _scad_expr(CAN_PTS_X),
        "REPLACED": _scad_names(REPLACED), "GROUP_COLORS": _scad_colors(COLORS),
        "EQUIP_COLORS": _scad_colors(EQUIP_COLORS), "DETAIL_COLORS": _scad_colors(DETAIL_COLORS),
        "SELF_EXEMPT": _scad_names(SELF_EXEMPT), "RELIEF_TAGS": _scad_pairs(RELIEF_TAGS),
        "GROUP_EXEMPT": _scad_pairs(GROUP_EXEMPT), "BONDED_TAGS": _scad_pairs(BONDED_TAGS),
        "NOT_BODY_MOUNTED": _scad_names(NOT_BODY_MOUNTED), "KEEPOUT_BY_DESIGN": _scad_names(KEEPOUT_BY_DESIGN),
    }


def emit_scad(path: str) -> None:
    st = _scad_statements()
    text = (SCAD_TEMPLATE.replace("@@PARAMS@@", "\n".join(_param_block_lines()))
            .replace("@@SOLIDS@@", "\n".join("  " + r for r in _solid_rows()))
            .replace("@@DETAILS@@", "\n".join("  " + r for r in _detail_rows()))
            .replace("@@ROOF_PTS@@", st["ROOF_PTS"]).replace("@@HW_PTS@@", st["HW_PTS"])
            .replace("@@CAN_PTS@@", st["CAN_PTS"])
            .replace("@@REPLACED@@", st["REPLACED"])
            .replace("@@GROUPCOLORS@@", st["GROUP_COLORS"]).replace("@@EQUIPCOLORS@@", st["EQUIP_COLORS"])
            .replace("@@DETAILCOLORS@@", st["DETAIL_COLORS"])
            .replace("@@SELF_EXEMPT@@", st["SELF_EXEMPT"]).replace("@@GROUP_EXEMPT@@", st["GROUP_EXEMPT"])
            .replace("@@BONDED@@", st["BONDED_TAGS"]).replace("@@RELIEF@@", st["RELIEF_TAGS"])
            .replace("@@NBM@@", st["NOT_BODY_MOUNTED"]).replace("@@KBD@@", st["KEEPOUT_BY_DESIGN"]))
    assert "@@" not in text, "unreplaced template token"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"wrote {path}: {len(SOLIDS)} envelope rows, {len(DETAILS)} detail rows, "
          f"{len(_param_block_lines())} parameter-block lines")


def check_scad(path: str) -> bool:
    """The .scad must carry this script's parameters, both tables row for row, and the single-line statements."""
    import re
    text = open(path, encoding="utf-8").read()
    want = [ln for ln in _param_block_lines() if not ln.startswith("//")]
    names = {ln.split("=")[0].strip(): ln for ln in want}
    got = {}
    for m in re.finditer(r"^([A-Z][A-Z0-9_]*)\s*=\s*([^;]+);", text, flags=re.M):
        got.setdefault(m.group(1), m.group(2).strip())
    bad = []
    for n, ln in names.items():
        expr = ln.split("=", 1)[1].split(";")[0].strip()
        if got.get(n) != expr:
            bad.append((n, expr, got.get(n)))

    def table(name):
        m = re.search(rf"^{name} = \[\n(.*?)^\];", text, flags=re.M | re.S)
        return [ln.strip() for ln in m.group(1).splitlines() if ln.strip()] if m else None

    row_bad = []
    for tname, rows in (("SOLIDS", _solid_rows()), ("DETAILS", _detail_rows())):
        have = table(tname)
        if have is None:
            row_bad.append(f"{tname}: table not found")
        elif have != rows:
            diff = [i for i, (a, b) in enumerate(zip(have, rows)) if a != b]
            row_bad.append(f"{tname}: {len(have)} rows in .scad vs {len(rows)} in Python; "
                           f"first differing row {diff[0] if diff else min(len(have), len(rows))}")
    stmt_bad = []
    for k, v in _scad_statements().items():
        m = re.search(rf"^{k}\s*=\s*(.*);\s*$", text, flags=re.M)
        if not m or m.group(1).strip() != v:
            stmt_bad.append(k)
    ok = not bad and not row_bad and not stmt_bad
    print(f"check-scad: {len(names)} parameters compared, {len(bad)} mismatched; "
          f"tables: {len(_solid_rows())} envelope rows + {len(_detail_rows())} detail rows compared row by row "
          f"-> {'OK' if not row_bad else 'MISMATCH'}; single-line statements: {len(stmt_bad)} mismatched "
          f"-> {'OK' if ok else 'MISMATCH'}")
    for n, w, g in bad[:10]:
        print(f"   {n}: python '{w}' vs scad '{g}'")
    for r in row_bad:
        print("   " + r)
    for k in stmt_bad:
        print(f"   statement {k} differs from the Python script")
    return ok


# ============================================================================
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Steam 170-PWR (Power-to-Weight Ratio) parametric CAD (CadQuery)")
    ap.add_argument("--skip-build", action="store_true", help="run checks and the mass report only")
    ap.add_argument("--body", choices=("casing", "legacy", "none"), default="casing",
                    help="body to build: the streamlined casing (default), the earlier wedge-nose shell, or none")
    ap.add_argument("--emit-scad", metavar="PATH", help="write the OpenSCAD file and exit")
    ap.add_argument("--check-scad", metavar="PATH", help="verify an OpenSCAD file against this script and exit")
    args = ap.parse_args(argv)

    if args.emit_scad:
        emit_scad(args.emit_scad)
        return 0
    if args.check_scad:
        return 0 if check_scad(args.check_scad) else 1

    print("STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- steam170_cad.py (rev E).  Preliminary concept study; not a "
          "certified design.")
    try:
        import casing_geometry
        st = casing_geometry.STATIONS[BODY_VARIANT]
        caps = f"; {st[-1][0] - st[0][0]:.2f} m long with the end caps on"
    except ImportError:
        caps = ""
    print(f"Envelope: LOA {LOA:.2f} m over buffers{caps}, width {BODY_W:.2f} m, height {BODY_H:.2f} m; "
          f"Bo-Bo, bogie centres +/-{BOGIE_X} m, axles at +/-{AXLE_IN:.1f} and +/-{AXLE_OUT:.1f} m")
    try:
        run_checks()
        mass_report()
    except CadCheckError as exc:
        print("\nCAD CHECK FAILED -- nothing was built:\n" + str(exc), file=sys.stderr)
        return 2
    if args.skip_build:
        print("Build skipped (--skip-build).  CAD geometry was NOT built or exported in this run.")
        return 0
    try:
        assy, compound, notes, problems = build_geometry(args.body)
    except ImportError as exc:
        print(f"CadQuery is not installed ({exc}).  Checks passed, but geometry was NOT built or exported.",
              file=sys.stderr)
        return 3
    for n in notes:
        print("  note:", n)
    if problems:
        print(f"BUILT-GEOMETRY CHECK FAILED for {len(problems)} shape(s):", file=sys.stderr)
        for pr in problems:
            print("  - " + pr, file=sys.stderr)
        return 4
    print(f"Built-geometry check: all {len(DETAILS)} detail shapes are valid solids with the analytic bounding box "
          f"(within 0.5 mm)")
    res = export_all(assy, compound)
    print(f"Export Steam170_PWR_assembly.step: {res['step']}")
    print(f"Export Steam170_PWR_assembly.stl : {res['stl']}")
    print(f"Export Steam170_PWR_assembly.glb : {res['glb']}  (optional; named, coloured parts for steam170_blender.py)")
    return 0 if res["step"] == "OK" and res["stl"] == "OK" else 4


if __name__ == "__main__":
    sys.exit(main())
