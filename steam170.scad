// ============================================================================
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
// ============================================================================
// Reference track
GAUGE = 1.435;  // standard gauge, m
RAIL_HEAD_W = 0.070;  // m
RAIL_H = 0.150;  // m (shown below railhead)
RAIL_LEN = 18.0;  // m, reference length (the casing with its end caps is 12.9 m long)
// Vehicle envelope
BODY_L = 9.50;  // shell length, m (cab variant: 0.475 m added at each end for crush zones)
BODY_W = 2.28;  // overall width, m
BODY_H = 2.10;  // height above rail at the top of the cockpit canopy, m
LOA = 10.70;  // length over buffers, m
HALF_L = BODY_L / 2;  // body end, x = +/-4.75
// Bogies and wheels
BOGIE_X = 2.8;  // bogie centres at x = +/-BOGIE_X
WB = 2.2;  // bogie wheelbase
WHEEL_R = 0.457;  // 914 mm wheel
FLANGE_H = 0.028;  // flange height beyond the tread
WHEEL_BB = 1.360;  // back-to-back
TREAD_W = 0.135;  // tread width
FLANGE_T = 0.030;  // flange thickness
AXLE_R = 0.090;
AXLE_HALF = 0.950;  // axle half length
AXLE_IN = BOGIE_X - WB / 2;  // inner axle x = 1.7
AXLE_OUT = BOGIE_X + WB / 2;  // outer axle x = 3.9
WHEEL_Y0 = WHEEL_BB / 2;  // inner wheel face, 0.680
WHEEL_Y1 = WHEEL_Y0 + TREAD_W;  // outer wheel face, 0.815
FLANGE_R = WHEEL_R + FLANGE_H;
// Packaging rules (section 5.1)
KEEP_Z = 0.98;  // body-mounted solids may not go below this inside a bogie keep-out
KEEP_HALF = WB / 2 + WHEEL_R;  // keep-out half length about each bogie centre = 1.557
CLR = 0.020;  // minimum clearance between placed solids, m
// Wheel and axle detail (revolved profiles; every point lies inside the tread/flange and axle envelopes)
AXLE_BODY_R = 0.080;  // axle body radius between the seats
AXLE_JOURNAL_R = 0.066;  // journal radius inside the axlebox
WHEEL_RIM_IN = 0.395;  // rim underside radius
WHEEL_HUB_R = 0.170;  // hub boss outer radius
WHEEL_HUB_Y0 = 0.705;  // hub boss inner face
WHEEL_HUB_Y1 = 0.800;  // hub boss outer face
WHEEL_WEB_T = 0.032;  // web thickness at the rim
WHEEL_WEB_TH = 0.050;  // web thickness at the hub
TREAD_TAPER = 0.05;  // 1:20 tread cone: radius falls 1 mm per 20 mm toward the outer face (simplified, not a verified profile)
// Bogie details (illustrative: springs and dampers are drawn for packaging, not sized)
AXLEBOX_L = 0.250;
AXLEBOX_Y0 = 0.830;
AXLEBOX_Y1 = 0.980;
AXLEBOX_Z0 = 0.332;
AXLEBOX_Z1 = 0.582;
AXLEBOX_CAP_R = 0.075;  // journal end-cap radius
AXLEBOX_CAP_L = 0.030;  // end-cap length, outboard of the box body
PSPR_L = 0.220;  // primary spring envelope length: two coils side by side
PSPR_Y0 = 0.860;
PSPR_Y1 = 0.960;
PSPR_Z1 = 0.700;
PSPR_RW = 0.008;  // primary coil wire radius
PSPR_TURNS = 5;  // primary coil turns drawn
PDAMP_X = 0.147;  // primary damper offset from the axle line, toward the bogie centre
PDAMP_R = 0.022;  // damper body radius
PDAMP_ROD_R = 0.010;  // damper rod radius
PDAMP_Y = 0.910;  // damper y (under the side frame)
PDAMP_Z0 = 0.470;  // damper foot height
SFRAME_HL = 1.400;  // bogie side-frame half length
SFRAME_Y0 = 0.860;
SFRAME_Y1 = 0.960;
SFRAME_Z0 = 0.700;
SFRAME_Z1 = 0.880;  // raised centre section carries the bolster
BOLSTER_HL = 0.200;
BOLSTER_Y = 0.860;
BOLSTER_Z0 = 0.780;
BOLSTER_Z1 = 0.880;
BOLSTER_CH = 0.020;  // bolster section chamfer
SSPR_DX = 0.120;  // secondary coil offset from bogie centre (on the bolster)
SSPR_HL = 0.050;
SSPR_Y0 = 0.550;
SSPR_Y1 = 0.650;
SSPR_Z0 = 0.880;
SSPR_Z1 = KEEP_Z;  // coils bear on the deck underside
SSPR_RW = 0.007;  // secondary coil wire radius
SSPR_TURNS = 3;  // secondary coil turns drawn
FD_HL = 0.200;  // final drive housing half length
FD_HW = 0.250;
FD_Z0 = 0.257;
FD_Z1 = 0.657;
FD_BORE_R = 0.085;  // housing bore (clears the 0.080 axle body)
FD_END_R = 0.125;  // housing end-bell radius
FD_STUB_R = 0.085;  // pinion housing stub radius
FD_STUB_L = 0.100;  // pinion housing stub length
SHAFT_R = 0.053;  // cardan shaft radius, axis at axle height (top 0.510 m keeps 20 mm under the clutch)
DISC_R = 0.300;
DISC_Y0 = 0.300;
DISC_Y1 = 0.340;
DISC_HUB_R = 0.150;  // disc hub radius
DISC_RING_R = 0.205;  // friction ring inner radius
DISC_WEB = 0.010;  // web is this much thinner on each side
CAL_HL = 0.070;  // brake calliper half length (along x)
CAL_Y0 = 0.270;
CAL_Y1 = 0.370;
CAL_Z0 = 0.620;
CAL_Z1 = 0.790;
CAL_SLOT = 0.005;  // calliper slot clearance each side of the disc
// Yaw dampers (BOGIE_HUNTING.md): one under each side frame, between the wheels, from a bracket under the floor at the
// bogie centre to a lug on the side frame.  Only the diameter comes from a maker's list; nothing is sized or designed.
YDAMP_Y = 0.940;  // damper axis, either side of the centre line
YDAMP_Z = 0.575;  // damper axis height
YDAMP_R = 0.060;  // dust cover radius: 120 mm across, the largest yaw damper one maker lists
YDAMP_ROD_R = 0.030;  // rod radius
YDAMP_EYE = 0.750;  // mounting eye to mounting eye
YDAMP_EYE_R = 0.045;  // eye radius
YDAMP_EYE_HW = 0.035;  // eye half width
YDAMP_COVER_L = 0.470;  // dust cover reaches this far from the bracket's eye
YDAMP_END = 0.050;  // envelope past each eye
YBRK_HL = 0.075;  // bracket half length along the vehicle
YBRK_Y0 = 1.030;  // bracket leg inner face: outside the side frame with the bogie swayed
YBRK_Y1 = 1.085;  // bracket leg outer face: inside the skirts
YLUG_HL = 0.050;  // lug half length
YLUG_Y0 = 0.900;  // lug inner face (its outer face is the side frame's)
// Chassis (steel ladder, stepped deck)
HS_T = 0.080;  // headstock thickness
HS_HW = 0.950;
HS_Z1 = 1.300;
DECK_HW = 1.100;
DECK_Z1 = 1.000;  // deck top over the bogies
DECK_X0 = 1.260;  // deck starts beyond the well
GIRD_X = 1.220;  // girder half length (inside the well, < 1.243)
GIRD_Y0 = 1.040;
GIRD_Y1 = 1.100;
GIRD_Z0 = 0.200;
RUNG_Z0 = 0.200;
RUNG_Z1 = 0.280;
RUNG1_X0 = -1.100;
RUNG1_X1 = -0.900;
RUNG2_X0 = 0.300;
RUNG2_X1 = 0.400;
// Buffers and couplers (UK oval buffers, centres about 1.753 m apart: confirm)
BUF_Y = 0.876;
BUF_Z = 1.050;  // nominal buffer centre height above rail
BUF_CASING_L = 0.400;  // round casing, fixed to the headstock (r = 0.070 keeps its underside at the 0.98 m keep-out line)
BUF_CASING_HW = 0.070;
BUF_CASING_HZ = 0.070;
BUF_RAM_L = 0.125;  // plunger, shown extended
BUF_RAM_HW = 0.050;
BUF_RAM_HZ = 0.050;
BUF_HEAD_L = 0.075;  // oval head: 0.370 wide x 0.280 high
BUF_HEAD_HW = 0.185;
BUF_HEAD_HZ = 0.140;
BUF_HEAD_PLATE = 0.035;  // flat plate thickness; the rest of the head length is the domed face
BUF_FACE_K = 0.92;  // face ellipse scale against the plate
COUPLER_L = 0.425;
COUPLER_HW = 0.060;
COUPLER_Z0 = 1.000;
COUPLER_Z1 = 1.120;
COUPLER_ZC = (COUPLER_Z0 + COUPLER_Z1) / 2;
// Boilers: two casings side by side, 2.34 x 0.89 x 0.64 each, holding two once-through coils apiece (spec: four units in
// a 1.6 x 1.8 x 0.64 block at x = -0.90, which leaves no room for a burner).  A gas-tight dividing wall across the middle
// of each casing gives every boiler its own sealed chamber, so a burner that goes out cannot fill a space that its
// neighbour is firing into.  Along x from each end: insulation, burner box, flame space, tube banks, its own gas outlet,
// then the dividing wall.  Each burner covers the end, floor and both sides of its flame space; the roof of that space
// is an explosion relief panel venting through the body roof.
BOIL_CX = -0.51;
BOIL_CZ = 1.34;
BOIL_W = 1.8;
BOIL_H = 0.64;
BOIL_INS = 0.05;  // casing and insulation thickness
BURN_D = 0.06;  // air-and-gas box behind each burner face
FLAME_L = 0.40;  // flame space between the end burner and the first tube row
BANK_L = 0.60;  // tube bank depth along the gas flow (boiler_sizing.py)
OUTLET_L = 0.12;  // the two gas outlets of a casing together with the dividing wall between them
DIV_T = 0.02;  // dividing wall: double skin with insulation
BOIL_L = 2.34;  // = 2 x (BOIL_INS + BURN_D + FLAME_L + BANK_L) + OUTLET_L
FACE_W = 0.65;  // tube bank width (along the tubes, across the vehicle) and height
FACE_H = 0.40;
// Combustion air: a fan each side beside the turbine draws through a side grille and feeds a duct running back past
// both burners of that casing.  Flue: its own passage through the roof for each boiler.  LPG vaporiser behind the shield.
FAN_X0 = 1.15;
FAN_X1 = 1.65;
FAN_Y0 = 0.55;
FAN_Y1 = 1.08;
FAN_Z0 = 1.10;
FAN_Z1 = 1.55;
AIRD_X0 = -1.66;
AIRD_Y0 = 0.92;
AIRD_Y1 = 1.08;
AIRD_Z0 = 1.30;  // high enough to leave room below for the gas pipe sleeve
AIRD_Z1 = 1.64;
GRILLE_X0 = 1.17;  // air intake grille, flush in the body side
GRILLE_X1 = 1.63;
GRILLE_Z0 = 1.14;
GRILLE_Z1 = 1.52;
VAP_X0 = -2.22;
VAP_X1 = -1.94;
VAP_HW = 0.35;
VAP_Z0 = 1.05;
VAP_Z1 = 1.40;
// Gas safety: a valve unit above the vaporiser (for each burner two shut-off valves in series with a vent between, plus
// the controls and detectors) and a ventilated sleeve carrying the gas pipes along the cool outer side, under the air duct.
GASV_X0 = -2.22;
GASV_X1 = -1.94;
GASV_HW = 0.35;
GASV_Z0 = 1.43;
GASV_Z1 = 1.62;
GASL_X0 = -1.98;  // sleeve from beside the valve unit forward to the front burner
GASL_X1 = 0.62;
GASL_Y0 = 0.95;
GASL_Y1 = 1.01;
GASL_Z0 = 1.23;
GASL_Z1 = 1.27;
GSTUB_X1 = -1.92;  // cross-piece from beside the vaporiser out to the sleeve
GSTUB_Y0 = 0.38;
// Turbine 0.8 x 0.5 x 0.5 at (+1.45, 1.30)
TURB_CX = 1.45;
TURB_CZ = 1.30;
TURB_L = 0.8;
TURB_W = 0.5;
TURB_H = 0.5;
// Clutch and F/R box (spec 0.5 long, 0.48 used so a 20 mm coupling gap exists to the gearbox)
CLUT_CX = 0.97;
CLUT_CZ = 0.78;
CLUT_L = 0.48;
CLUT_W = 0.6;
CLUT_H = 0.5;
// Reduction gearbox (spec 0.7 long, 0.68 used for the same reason)
GBOX_CX = 0.37;
GBOX_CZ = 0.70;
GBOX_L = 0.68;
GBOX_W = 0.8;
GBOX_H = 0.6;
// Split feedwater tank: two units flanking a drive-line tunnel
TANK_X0 = -1.22;
TANK_X1 = -0.02;
TANK_Z0 = 0.30;
TANK_Z1 = 1.00;
TUNNEL_W = 0.40;
TANK_UNIT_W = 0.80;  // spec 0.75; widened so the split tank holds 1,200 kg (40 mm to the girder)
// Wheel-flange relief pocket in the wheel-side (x = TANK_X0) face of each tank unit: depth into the tank and top of the
// pocket.  The flange tip reaches 5 mm past the spec face, so the pocket must be >= 25 mm deep; its width is the flange
// thickness plus 2 x CLR, centred on the flange.
TANK_RELIEF_D = 0.030;
TANK_RELIEF_Z1 = 0.62;
// LPG tanks 0.9 x 1.6 x 0.34 at (-3.40, 1.20); spec x = -3.70, moved forward to balance the cab end, which also
// puts more structure between them and the tail
LPG_CX = -3.40;
LPG_CZ = 1.20;
LPG_L = 0.9;
LPG_W = 1.6;
LPG_H = 0.34;
// Air brake equipment 0.4 x 1.8 x 0.4 at (+2.10, 1.25)
ABRK_CX = -2.64;  // air brake equipment at the back, over the fire bottles (2.10 before the safety kit): it
ABRK_CZ = 1.53;  // balances the crush nose and roll hoops, and being near the gas needs a spark-proof motor
ABRK_L = 0.4;
ABRK_W = 1.8;
ABRK_H = 0.4;
// Front ballast pocket (lead): x 1.04..1.20, z 0.225..0.375 (short: the safety systems took most of the ballast)
BAL_X0 = 1.04;
BAL_X1 = 1.20;
BAL_W = 2.0;  // spec 1.8; widened so the lead fits at 92 % fill (40 mm to the girders)
BAL_Z0 = 0.225;
BAL_Z1 = 0.375;
// Instrumentation, train protection and event recorder: two racks in the cab, outboard of the crew
INS_X0 = 2.45;  // clear of the main roll hoop
INS_X1 = 3.32;
INS_Y0 = 0.67;
INS_Y1 = 0.97;
INS_Z0 = 1.02;
INS_Z1 = 1.26;  // under the side exits; part of the equipment moved to the back (protect_*)
// Cab: raised floor (floor top 1.00 m), crew in reclined bucket seats under a raised canopy
CAB_X0 = 2.36;  // cab face of the fire bulkhead
CAB_X1 = 4.05;  // front of the survival cell (footwell); 4.00 before the seats moved 6 cm forward
CAB_HW = 1.00;
CAB_Z0 = 1.02;
CAB_Z1 = 1.46;
// Crew boxes, one set each side, back to front: trunk and head, thigh, shank, foot
CREW_Y0 = 0.08;
CREW_Y1 = 0.64;
CREW_Z0 = 1.04;  // seat surface
CREW_B_X0 = 2.45;  // seats 6 cm forward for the head restraints
CREW_B_X1 = 3.21;
CREW_B_Z1 = 2.02;
CREW_T_X1 = 3.58;
CREW_T_Z1 = 1.49;
CREW_S_X1 = 3.90;
CREW_S_Z1 = 1.43;
CREW_F_X1 = 4.05;
CREW_F_Z1 = 1.33;
// Thermal shield (behind boilers), battery and pump/pipe lanes beside the boilers
SHLD_X0 = -1.90;
SHLD_X1 = -1.70;
SHLD_HW = 0.92;
SHLD_Z0 = 1.02;
SHLD_Z1 = 1.66;
LANE_Y0 = 0.95;
LANE_Y1 = 1.09;
LANE_Z0 = 1.02;
LANE_Z1 = 1.20;
BATT_X0 = -2.20;
BATT_X1 = -1.60;
PUMP_X0 = -1.44;  // -0.40 to -0.04 before the safety kit, whose weight is mostly at the front
PUMP_X1 = -1.08;
// Cooling and ventilation (COOLING.md): space allowances, not designs.  Oil cooler and oil pump beside the reduction
// gearbox; fans for the plant space (in at the front, out low at the back), the cab and the battery
OILC_X0 = 0.08;
OILC_X1 = 0.52;
OILC_Y0 = 0.45;
OILC_Y1 = 0.75;
OILC_Z0 = 0.55;
OILC_Z1 = 0.85;
OILP_X0 = 0.35;
OILP_X1 = 0.65;
OILP_Y0 = -0.72;
OILP_Y1 = -0.48;
OILP_Z0 = 0.45;
OILP_Z1 = 0.70;
PFAN_X0 = 1.95;  // plant-space air fans, above the air brake equipment, each behind a side vent
PFAN_X1 = 2.27;
PFAN_Y0 = 0.70;
PFAN_Y1 = 1.05;
PFAN_Z0 = 1.49;
PFAN_Z1 = 1.77;
CFAN_X0 = 3.40;  // cab fresh air fans, outboard of the crew's legs
CFAN_X1 = 3.70;
CFAN_Y0 = 0.75;  // outboard of the front roll hoop
CFAN_Y1 = 0.95;
CFAN_Z0 = 1.05;
CFAN_Z1 = 1.25;
BFAN_X0 = -1.58;  // outside air for the battery, which sits at the warm end of the plant space
BFAN_X1 = -1.46;
BFAN_Y0 = 0.97;
BFAN_Y1 = 1.08;
BFAN_Z0 = 1.04;
BFAN_Z1 = 1.18;
POUT_X0 = -4.05;  // side louvres where the plant-space air leaves, behind the LPG tanks
POUT_X1 = -3.90;
POUT_Z0 = 1.04;
POUT_Z1 = 1.20;
// Shell (original wedge nose, tapered tail), exhaust duct, skirts, glazing
SHELL_T = 0.030;  // wall, measured along y and z (about 21 mm normal to the 46 degree nose chamfer)
ROOF_FULL_Z = 1.88;
ROOF_TAIL_Z = 1.50;  // roof height at the tail end
ROOF_NOSE_Z = 1.30;  // roof height at the nose tip
X_TAIL_TAPER = -3.00;  // tail roof/plan taper starts here
X_NOSE_TAPER = 3.00;  // nose roof/plan taper starts here (a longer, shallower nose)
HW_FULL = 1.14;  // half width, BODY_W/2
X_TAIL_CH = -3.60;  // tail plan chamfer starts here (after the gentle taper)
HW_TAIL_CH = 1.10;  // half width where the tail chamfer starts
HW_TAIL = 0.90;  // half width at the tail end face
X_NOSE_CH = 4.30;  // nose plan chamfer starts here (clear of the cab front, x 4.00)
HW_NOSE_CH = 1.04;  // half width where the nose chamfer starts
HW_NOSE = 0.70;  // half width at the nose end face (about 46 degree corner chamfer)
DECK_EDGE = 0.010;  // deck outline inset from the shell skin
SKIRT_Y0 = 1.10;
SKIRT_Y1 = 1.14;
SKIRT_Z0 = 0.20;
DUCT_X0 = 1.30;  // turbine exhaust, 0.3 x 0.3 m (was 0.2 x 0.2), up through the canopy fairing
DUCT_X1 = 1.60;
DUCT_HW = 0.15;
DUCT_Z0 = 1.57;
DUCT_Z1 = 1.98;  // its mouth, at the canopy skin
GLASS_T = 0.008;
WS_X0 = 3.34;  // windscreen on the sloping front of the cockpit canopy
WS_X1 = 4.00;
WS_HW = 0.62;
SW_X0 = 2.45;  // lower side windows in the body side
SW_X1 = 3.10;
SW_Z0 = 1.48;
SW_Z1 = 1.72;
// Cockpit canopy: a narrow raised roof over the two crew, faired into the body roof
CAN_HW = 0.80;  // half width
CAN_Z = 2.10;  // top
CAN_X0 = 1.75;  // rear fairing leaves the body roof here
CAN_X1 = 2.35;  // full height from here
CAN_X2 = 3.30;  // front face starts here
CAN_X3 = 4.15;  // front face runs down into the nose roof
CAN_Z3 = 1.45;
CSW_X0 = 2.50;  // canopy side windows
CSW_X1 = 3.25;
CSW_Z0 = 1.91;
CSW_Z1 = 2.03;
HATCH_X0 = 2.42;  // escape hatch panel in the canopy top
HATCH_X1 = 3.22;
HATCH_HW = 0.68;
HEAD_CLR = 0.075;  // least helmet headroom allowed
// Safety systems: the envelopes are space allowances, not designs
BKHD_X0 = 2.32;  // fire and blast bulkhead between the plant and the cab
BKHD_X1 = 2.34;
BKHD_HW = 0.95;
BKHD_Z0 = 1.02;
BKHD_Z1 = 1.85;
BKHD_TOP_HW = 0.72;  // its upper part, inside the canopy
BKHD_TOP_Z1 = 2.03;
CRUSH_X0 = 4.07;  // crash absorbers run from here to the headstock, at both ends
CRUSH_Y0 = 0.45;
CRUSH_Y1 = 0.65;
CRUSH_Z0 = 1.02;
CRUSH_Z1 = 1.22;
FIRE_X0 = -2.88;  // fire suppression bottles and crew breathing air
FIRE_X1 = -2.34;
FIRE_HW = 0.50;
FIRE_Z0 = 1.02;
FIRE_Z1 = 1.30;
CHUTE_X0 = -6.55;  // drag parachute canister in the rear end cap (it comes off with the cap); was x -4.64 to -4.40
CHUTE_X1 = -6.31;
CHUTE_HW = 0.25;
CHUTE_Z0 = 0.67;  // the cap's tail face is only 0.45 m high, so the canister sits lower than before (z 1.12 to 1.38)
CHUTE_Z1 = 0.93;
VENT_X0 = -0.10;  // boiler safety-valve vent through the roof, clear of the flue slots
VENT_X1 = 0.10;
VENT_HW = 0.08;
VENT_Z0 = 1.68;
// safety kit (SAFETY.md, F1_COCKPIT.md, REAR_CAB.md): space and weight allowances; nothing is sized or designed
HOOP_T = 0.07;  // section of the roll hoops and halo bars
HOOP_Y0 = 0.66;  // hoop legs and side bars, outboard of each seat
HOOP_Y1 = 0.73;
HOOP_X0 = 2.36;  // main roll hoop, between the fire bulkhead and the heads
HOOP_Z1 = 2.03;
HOOPF_X0 = 3.52;  // front hoop, over the knees
HOOPF_Z1 = 1.62;
HALO_X1 = 2.95;  // halo bars: level to here, then down to the front hoop
HALO_X2 = 3.25;
HALO_HW = 0.03;  // half width of the bar between the two seats
REST_Y0 = 0.22;  // head restraint behind each helmet
REST_Y1 = 0.50;
REST_Z0 = 1.74;
REST_Z1 = 1.92;
BAIR_X0 = 2.46;  // the crew's breathing air, low between the seats
BAIR_X1 = 2.96;
BAIR_HW = 0.06;
BAIR_Z0 = 1.04;
BAIR_Z1 = 1.16;
EXIT_X0 = 2.46;  // a second way out in each side of the cab, round the side window
EXIT_X1 = 3.16;
EXIT_Z0 = 1.28;
EXIT_Z1 = 1.76;
NOSE_X1 = 5.45;  // crush nose in the front end cap, from the headstock to 1.25 m ahead of it
NOSE_X2 = 6.00;
NOSE_Y0 = 0.10;  // between the draw hook and the buffers
NOSE_Y1 = 0.60;
NOSE_Z0 = 0.70;  // the back block
NOSE_Z1 = 1.18;
NOSE_TIP_Z0 = 0.60;  // the front block, lower to stay inside the cap's falling roof
NOSE_TIP_Z1 = 0.95;
AUTO_X0 = 1.95;  // automatic stop and its own battery, where the air brake equipment was
AUTO_X1 = 2.25;
AUTO_HW = 0.30;
AUTO_Z0 = 1.05;
AUTO_Z1 = 1.30;
PROT_X0 = -3.05;  // train protection equipment, moved out of the cab to the back
PROT_X1 = -2.45;
PROT_Z0 = 1.02;
PROT_Z1 = 1.70;
REC_X0 = -4.02;  // data recorder and remote driving kit in the tail, where aircraft carry their recorder
REC_X1 = -3.88;
REC_HW = 0.30;
REC_Z0 = 1.40;
REC_Z1 = 1.55;
GUIDE_HL = 0.10;  // derailment guides under the axleboxes, outboard of the rail head
GUIDE_Y0 = 0.865;
GUIDE_Y1 = 0.895;
GUIDE_Z0 = 0.08;  // clearance above the rail (assumed)
SENSOR_HL = 0.06;  // shake sensors on top of each bogie side frame
// Mass-model constants
G0 = 9.81;
OPERATING_MASS = 21400.0;  // kg, ceiling (20,000 kg until the casing's skin took 503 kg of the room under it,
// 20,500 kg until the safety kit added 760 kg)
CONTINGENCY = 0.076;  // growth allowance as a fraction of the calculated mass (0.10 at 20,000 kg, 0.097 before the
// cooling kit and end cap fixings came out of it, 0.086 before the yaw dampers did); ballast
// takes the rest
ADHESION_MU = 0.15;
// ---- END PARAMETER BLOCK ---------------------------------------------------

// ---- hull envelope: shell skin roof height and half width, piecewise linear in x ----
ROOF_PTS = [[-HALF_L, ROOF_TAIL_Z], [X_TAIL_TAPER, ROOF_FULL_Z], [X_NOSE_TAPER, ROOF_FULL_Z], [HALF_L, ROOF_NOSE_Z]];
HW_PTS   = [[-HALF_L, HW_TAIL], [X_TAIL_CH, HW_TAIL_CH], [X_TAIL_TAPER, HW_FULL], [X_NOSE_TAPER, HW_FULL], [X_NOSE_CH, HW_NOSE_CH], [HALF_L, HW_NOSE]];
CAN_PTS  = [[CAN_X0, ROOF_FULL_Z], [CAN_X1, CAN_Z], [CAN_X2, CAN_Z], [CAN_X3, CAN_Z3]];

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
  ["rail_P", "ref", "rail", "box", -RAIL_LEN/2, RAIL_LEN/2, GAUGE/2, GAUGE/2+RAIL_HEAD_W, -RAIL_H, 0, false],
  ["rail_N", "ref", "rail", "box", -RAIL_LEN/2, RAIL_LEN/2, -(GAUGE/2+RAIL_HEAD_W), -(GAUGE/2), -RAIL_H, 0, false],
  ["headstock_F", "chassis", "headstock", "box", HALF_L-HS_T, HALF_L, -HS_HW, HS_HW, KEEP_Z, HS_Z1, false],
  ["headstock_R", "chassis", "headstock", "box", -(HALF_L), -(HALF_L-HS_T), -HS_HW, HS_HW, KEEP_Z, HS_Z1, false],
  ["step_F_P", "chassis", "step", "box", GIRD_X, DECK_X0, GIRD_Y0, GIRD_Y1, KEEP_Z, DECK_Z1, false],
  ["step_F_N", "chassis", "step", "box", GIRD_X, DECK_X0, -(GIRD_Y1), -(GIRD_Y0), KEEP_Z, DECK_Z1, false],
  ["step_R_P", "chassis", "step", "box", -(DECK_X0), -(GIRD_X), GIRD_Y0, GIRD_Y1, KEEP_Z, DECK_Z1, false],
  ["step_R_N", "chassis", "step", "box", -(DECK_X0), -(GIRD_X), -(GIRD_Y1), -(GIRD_Y0), KEEP_Z, DECK_Z1, false],
  ["deck_F", "chassis", "deck", "box", DECK_X0, HALF_L-HS_T, -DECK_HW, DECK_HW, KEEP_Z, DECK_Z1, false],
  ["deck_R", "chassis", "deck", "box", -(HALF_L-HS_T), -(DECK_X0), -DECK_HW, DECK_HW, KEEP_Z, DECK_Z1, false],
  ["girder_P", "chassis", "girder", "box", -GIRD_X, GIRD_X, GIRD_Y0, GIRD_Y1, GIRD_Z0, DECK_Z1, false],
  ["girder_N", "chassis", "girder", "box", -GIRD_X, GIRD_X, -(GIRD_Y1), -(GIRD_Y0), GIRD_Z0, DECK_Z1, false],
  ["rung_1", "chassis", "rung", "box", RUNG1_X0, RUNG1_X1, -GIRD_Y0, GIRD_Y0, RUNG_Z0, RUNG_Z1, false],
  ["rung_2", "chassis", "rung", "box", RUNG2_X0, RUNG2_X1, -GIRD_Y0, GIRD_Y0, RUNG_Z0, RUNG_Z1, false],
  ["buf_F_P_casing", "buffers", "buf", "box", HALF_L, HALF_L+BUF_CASING_L, BUF_Y-(BUF_CASING_HW), BUF_Y+(BUF_CASING_HW), BUF_Z-BUF_CASING_HZ, BUF_Z+BUF_CASING_HZ, false],
  ["buf_F_P_ram", "buffers", "buf", "box", HALF_L+BUF_CASING_L, HALF_L+BUF_CASING_L+BUF_RAM_L, BUF_Y-(BUF_RAM_HW), BUF_Y+(BUF_RAM_HW), BUF_Z-BUF_RAM_HZ, BUF_Z+BUF_RAM_HZ, false],
  ["buf_F_P_head", "buffers", "buf", "box", HALF_L+BUF_CASING_L+BUF_RAM_L, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L, BUF_Y-(BUF_HEAD_HW), BUF_Y+(BUF_HEAD_HW), BUF_Z-BUF_HEAD_HZ, BUF_Z+BUF_HEAD_HZ, false],
  ["buf_F_N_casing", "buffers", "buf", "box", HALF_L, HALF_L+BUF_CASING_L, -BUF_Y-(BUF_CASING_HW), -BUF_Y+(BUF_CASING_HW), BUF_Z-BUF_CASING_HZ, BUF_Z+BUF_CASING_HZ, false],
  ["buf_F_N_ram", "buffers", "buf", "box", HALF_L+BUF_CASING_L, HALF_L+BUF_CASING_L+BUF_RAM_L, -BUF_Y-(BUF_RAM_HW), -BUF_Y+(BUF_RAM_HW), BUF_Z-BUF_RAM_HZ, BUF_Z+BUF_RAM_HZ, false],
  ["buf_F_N_head", "buffers", "buf", "box", HALF_L+BUF_CASING_L+BUF_RAM_L, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L, -BUF_Y-(BUF_HEAD_HW), -BUF_Y+(BUF_HEAD_HW), BUF_Z-BUF_HEAD_HZ, BUF_Z+BUF_HEAD_HZ, false],
  ["coupler_F", "buffers", "coupler", "box", HALF_L, HALF_L+COUPLER_L, -COUPLER_HW, COUPLER_HW, COUPLER_Z0, COUPLER_Z1, false],
  ["buf_R_P_casing", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L), -(HALF_L), BUF_Y-(BUF_CASING_HW), BUF_Y+(BUF_CASING_HW), BUF_Z-BUF_CASING_HZ, BUF_Z+BUF_CASING_HZ, false],
  ["buf_R_P_ram", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L+BUF_RAM_L), -(HALF_L+BUF_CASING_L), BUF_Y-(BUF_RAM_HW), BUF_Y+(BUF_RAM_HW), BUF_Z-BUF_RAM_HZ, BUF_Z+BUF_RAM_HZ, false],
  ["buf_R_P_head", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L), -(HALF_L+BUF_CASING_L+BUF_RAM_L), BUF_Y-(BUF_HEAD_HW), BUF_Y+(BUF_HEAD_HW), BUF_Z-BUF_HEAD_HZ, BUF_Z+BUF_HEAD_HZ, false],
  ["buf_R_N_casing", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L), -(HALF_L), -BUF_Y-(BUF_CASING_HW), -BUF_Y+(BUF_CASING_HW), BUF_Z-BUF_CASING_HZ, BUF_Z+BUF_CASING_HZ, false],
  ["buf_R_N_ram", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L+BUF_RAM_L), -(HALF_L+BUF_CASING_L), -BUF_Y-(BUF_RAM_HW), -BUF_Y+(BUF_RAM_HW), BUF_Z-BUF_RAM_HZ, BUF_Z+BUF_RAM_HZ, false],
  ["buf_R_N_head", "buffers", "buf", "box", -(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L), -(HALF_L+BUF_CASING_L+BUF_RAM_L), -BUF_Y-(BUF_HEAD_HW), -BUF_Y+(BUF_HEAD_HW), BUF_Z-BUF_HEAD_HZ, BUF_Z+BUF_HEAD_HZ, false],
  ["coupler_R", "buffers", "coupler", "box", -(HALF_L+COUPLER_L), -(HALF_L), -COUPLER_HW, COUPLER_HW, COUPLER_Z0, COUPLER_Z1, false],
  ["wheel_F_in_P_tread", "bogie", "wheel", "cyl", AXLE_IN, WHEEL_R, WHEEL_R, WHEEL_Y0, WHEEL_Y1, 0, false],
  ["wheel_F_in_N_tread", "bogie", "wheel", "cyl", AXLE_IN, WHEEL_R, WHEEL_R, -WHEEL_Y1, -WHEEL_Y0, 0, false],
  ["wheel_F_in_P_flange", "bogie", "flange", "cyl", AXLE_IN, WHEEL_R, FLANGE_R, WHEEL_Y0, WHEEL_Y0+FLANGE_T, 0, false],
  ["wheel_F_in_N_flange", "bogie", "flange", "cyl", AXLE_IN, WHEEL_R, FLANGE_R, -(WHEEL_Y0+FLANGE_T), -WHEEL_Y0, 0, false],
  ["axle_F_in", "bogie", "axle", "cyl", AXLE_IN, WHEEL_R, AXLE_R, -AXLE_HALF, AXLE_HALF, 0, false],
  ["axlebox_F_in_P", "bogie", "axlebox", "box", AXLE_IN-AXLEBOX_L/2, AXLE_IN+AXLEBOX_L/2, AXLEBOX_Y0, AXLEBOX_Y1, AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["axlebox_F_in_N", "bogie", "axlebox", "box", AXLE_IN-AXLEBOX_L/2, AXLE_IN+AXLEBOX_L/2, -(AXLEBOX_Y1), -(AXLEBOX_Y0), AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["pspring_F_in_P", "bogie", "pspring", "box", AXLE_IN-PSPR_L/2, AXLE_IN+PSPR_L/2, PSPR_Y0, PSPR_Y1, AXLEBOX_Z1, PSPR_Z1, false],
  ["pspring_F_in_N", "bogie", "pspring", "box", AXLE_IN-PSPR_L/2, AXLE_IN+PSPR_L/2, -(PSPR_Y1), -(PSPR_Y0), AXLEBOX_Z1, PSPR_Z1, false],
  ["pdamp_F_in_P", "bogie", "pdamp", "box", AXLE_IN+PDAMP_X-PDAMP_R, AXLE_IN+PDAMP_X+PDAMP_R, PDAMP_Y-PDAMP_R, PDAMP_Y+PDAMP_R, PDAMP_Z0, PSPR_Z1, false],
  ["pdamp_F_in_N", "bogie", "pdamp", "box", AXLE_IN+PDAMP_X-PDAMP_R, AXLE_IN+PDAMP_X+PDAMP_R, -(PDAMP_Y+PDAMP_R), -(PDAMP_Y-PDAMP_R), PDAMP_Z0, PSPR_Z1, false],
  ["fd_F_in", "bogie", "fd", "box", AXLE_IN-FD_HL, AXLE_IN+FD_HL, -FD_HW, FD_HW, FD_Z0, FD_Z1, false],
  ["disc_F_in_P", "bogie", "disc", "cyl", AXLE_IN, WHEEL_R, DISC_R, DISC_Y0, DISC_Y1, 0, false],
  ["disc_F_in_N", "bogie", "disc", "cyl", AXLE_IN, WHEEL_R, DISC_R, -DISC_Y1, -DISC_Y0, 0, false],
  ["calliper_F_in_P", "bogie", "calliper", "box", AXLE_IN-CAL_HL, AXLE_IN+CAL_HL, CAL_Y0, CAL_Y1, CAL_Z0, CAL_Z1, false],
  ["calliper_F_in_N", "bogie", "calliper", "box", AXLE_IN-CAL_HL, AXLE_IN+CAL_HL, -(CAL_Y1), -(CAL_Y0), CAL_Z0, CAL_Z1, false],
  ["wheel_F_out_P_tread", "bogie", "wheel", "cyl", AXLE_OUT, WHEEL_R, WHEEL_R, WHEEL_Y0, WHEEL_Y1, 0, false],
  ["wheel_F_out_N_tread", "bogie", "wheel", "cyl", AXLE_OUT, WHEEL_R, WHEEL_R, -WHEEL_Y1, -WHEEL_Y0, 0, false],
  ["wheel_F_out_P_flange", "bogie", "flange", "cyl", AXLE_OUT, WHEEL_R, FLANGE_R, WHEEL_Y0, WHEEL_Y0+FLANGE_T, 0, false],
  ["wheel_F_out_N_flange", "bogie", "flange", "cyl", AXLE_OUT, WHEEL_R, FLANGE_R, -(WHEEL_Y0+FLANGE_T), -WHEEL_Y0, 0, false],
  ["axle_F_out", "bogie", "axle", "cyl", AXLE_OUT, WHEEL_R, AXLE_R, -AXLE_HALF, AXLE_HALF, 0, false],
  ["axlebox_F_out_P", "bogie", "axlebox", "box", AXLE_OUT-AXLEBOX_L/2, AXLE_OUT+AXLEBOX_L/2, AXLEBOX_Y0, AXLEBOX_Y1, AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["axlebox_F_out_N", "bogie", "axlebox", "box", AXLE_OUT-AXLEBOX_L/2, AXLE_OUT+AXLEBOX_L/2, -(AXLEBOX_Y1), -(AXLEBOX_Y0), AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["pspring_F_out_P", "bogie", "pspring", "box", AXLE_OUT-PSPR_L/2, AXLE_OUT+PSPR_L/2, PSPR_Y0, PSPR_Y1, AXLEBOX_Z1, PSPR_Z1, false],
  ["pspring_F_out_N", "bogie", "pspring", "box", AXLE_OUT-PSPR_L/2, AXLE_OUT+PSPR_L/2, -(PSPR_Y1), -(PSPR_Y0), AXLEBOX_Z1, PSPR_Z1, false],
  ["pdamp_F_out_P", "bogie", "pdamp", "box", AXLE_OUT-PDAMP_X-PDAMP_R, AXLE_OUT-PDAMP_X+PDAMP_R, PDAMP_Y-PDAMP_R, PDAMP_Y+PDAMP_R, PDAMP_Z0, PSPR_Z1, false],
  ["pdamp_F_out_N", "bogie", "pdamp", "box", AXLE_OUT-PDAMP_X-PDAMP_R, AXLE_OUT-PDAMP_X+PDAMP_R, -(PDAMP_Y+PDAMP_R), -(PDAMP_Y-PDAMP_R), PDAMP_Z0, PSPR_Z1, false],
  ["fd_F_out", "bogie", "fd", "box", AXLE_OUT-FD_HL, AXLE_OUT+FD_HL, -FD_HW, FD_HW, FD_Z0, FD_Z1, false],
  ["disc_F_out_P", "bogie", "disc", "cyl", AXLE_OUT, WHEEL_R, DISC_R, DISC_Y0, DISC_Y1, 0, false],
  ["disc_F_out_N", "bogie", "disc", "cyl", AXLE_OUT, WHEEL_R, DISC_R, -DISC_Y1, -DISC_Y0, 0, false],
  ["calliper_F_out_P", "bogie", "calliper", "box", AXLE_OUT-CAL_HL, AXLE_OUT+CAL_HL, CAL_Y0, CAL_Y1, CAL_Z0, CAL_Z1, false],
  ["calliper_F_out_N", "bogie", "calliper", "box", AXLE_OUT-CAL_HL, AXLE_OUT+CAL_HL, -(CAL_Y1), -(CAL_Y0), CAL_Z0, CAL_Z1, false],
  ["sframe_F_P", "bogie", "sframe", "box", BOGIE_X-SFRAME_HL, BOGIE_X+SFRAME_HL, SFRAME_Y0, SFRAME_Y1, SFRAME_Z0, SFRAME_Z1, false],
  ["sframe_F_N", "bogie", "sframe", "box", BOGIE_X-SFRAME_HL, BOGIE_X+SFRAME_HL, -(SFRAME_Y1), -(SFRAME_Y0), SFRAME_Z0, SFRAME_Z1, false],
  ["bolster_F", "bogie", "bolster", "box", BOGIE_X-BOLSTER_HL, BOGIE_X+BOLSTER_HL, -BOLSTER_Y, BOLSTER_Y, BOLSTER_Z0, BOLSTER_Z1, false],
  ["sec_F_1_P", "bogie", "sec", "box", BOGIE_X+SSPR_DX-SSPR_HL, BOGIE_X+SSPR_DX+SSPR_HL, SSPR_Y0, SSPR_Y1, SSPR_Z0, SSPR_Z1, false],
  ["sec_F_1_N", "bogie", "sec", "box", BOGIE_X+SSPR_DX-SSPR_HL, BOGIE_X+SSPR_DX+SSPR_HL, -(SSPR_Y1), -(SSPR_Y0), SSPR_Z0, SSPR_Z1, false],
  ["sec_F_2_P", "bogie", "sec", "box", BOGIE_X-SSPR_DX-SSPR_HL, BOGIE_X-SSPR_DX+SSPR_HL, SSPR_Y0, SSPR_Y1, SSPR_Z0, SSPR_Z1, false],
  ["sec_F_2_N", "bogie", "sec", "box", BOGIE_X-SSPR_DX-SSPR_HL, BOGIE_X-SSPR_DX+SSPR_HL, -(SSPR_Y1), -(SSPR_Y0), SSPR_Z0, SSPR_Z1, false],
  ["yawdamp_F_P", "bogie", "yawdamp", "box", BOGIE_X-YDAMP_EYE-YDAMP_END, BOGIE_X+YDAMP_END, YDAMP_Y-YDAMP_R, YDAMP_Y+YDAMP_R, YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, false],
  ["yawdamp_F_N", "bogie", "yawdamp", "box", BOGIE_X-YDAMP_EYE-YDAMP_END, BOGIE_X+YDAMP_END, -(YDAMP_Y+YDAMP_R), -(YDAMP_Y-YDAMP_R), YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, false],
  ["yawlug_F_P", "bogie", "yawlug", "box", BOGIE_X-YDAMP_EYE-YLUG_HL, BOGIE_X-YDAMP_EYE+YLUG_HL, YLUG_Y0, SFRAME_Y1, YDAMP_Z, SFRAME_Z0, false],
  ["yawlug_F_N", "bogie", "yawlug", "box", BOGIE_X-YDAMP_EYE-YLUG_HL, BOGIE_X-YDAMP_EYE+YLUG_HL, -(SFRAME_Y1), -(YLUG_Y0), YDAMP_Z, SFRAME_Z0, false],
  ["yawbrk_F_leg_P", "chassis", "yawbrk", "box", BOGIE_X-YBRK_HL, BOGIE_X+YBRK_HL, YBRK_Y0, YBRK_Y1, YDAMP_Z-YDAMP_R, KEEP_Z, true],
  ["yawbrk_F_leg_N", "chassis", "yawbrk", "box", BOGIE_X-YBRK_HL, BOGIE_X+YBRK_HL, -(YBRK_Y1), -(YBRK_Y0), YDAMP_Z-YDAMP_R, KEEP_Z, true],
  ["yawbrk_F_foot_P", "chassis", "yawbrk", "box", BOGIE_X-YBRK_HL, BOGIE_X+YBRK_HL, YDAMP_Y-YDAMP_R, YBRK_Y0, YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, true],
  ["yawbrk_F_foot_N", "chassis", "yawbrk", "box", BOGIE_X-YBRK_HL, BOGIE_X+YBRK_HL, -(YBRK_Y0), -(YDAMP_Y-YDAMP_R), YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, true],
  ["wheel_R_in_P_tread", "bogie", "wheel", "cyl", -(AXLE_IN), WHEEL_R, WHEEL_R, WHEEL_Y0, WHEEL_Y1, 0, false],
  ["wheel_R_in_N_tread", "bogie", "wheel", "cyl", -(AXLE_IN), WHEEL_R, WHEEL_R, -WHEEL_Y1, -WHEEL_Y0, 0, false],
  ["wheel_R_in_P_flange", "bogie", "flange", "cyl", -(AXLE_IN), WHEEL_R, FLANGE_R, WHEEL_Y0, WHEEL_Y0+FLANGE_T, 0, false],
  ["wheel_R_in_N_flange", "bogie", "flange", "cyl", -(AXLE_IN), WHEEL_R, FLANGE_R, -(WHEEL_Y0+FLANGE_T), -WHEEL_Y0, 0, false],
  ["axle_R_in", "bogie", "axle", "cyl", -(AXLE_IN), WHEEL_R, AXLE_R, -AXLE_HALF, AXLE_HALF, 0, false],
  ["axlebox_R_in_P", "bogie", "axlebox", "box", -(AXLE_IN+AXLEBOX_L/2), -(AXLE_IN-AXLEBOX_L/2), AXLEBOX_Y0, AXLEBOX_Y1, AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["axlebox_R_in_N", "bogie", "axlebox", "box", -(AXLE_IN+AXLEBOX_L/2), -(AXLE_IN-AXLEBOX_L/2), -(AXLEBOX_Y1), -(AXLEBOX_Y0), AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["pspring_R_in_P", "bogie", "pspring", "box", -(AXLE_IN+PSPR_L/2), -(AXLE_IN-PSPR_L/2), PSPR_Y0, PSPR_Y1, AXLEBOX_Z1, PSPR_Z1, false],
  ["pspring_R_in_N", "bogie", "pspring", "box", -(AXLE_IN+PSPR_L/2), -(AXLE_IN-PSPR_L/2), -(PSPR_Y1), -(PSPR_Y0), AXLEBOX_Z1, PSPR_Z1, false],
  ["pdamp_R_in_P", "bogie", "pdamp", "box", -(AXLE_IN+PDAMP_X+PDAMP_R), -(AXLE_IN+PDAMP_X-PDAMP_R), PDAMP_Y-PDAMP_R, PDAMP_Y+PDAMP_R, PDAMP_Z0, PSPR_Z1, false],
  ["pdamp_R_in_N", "bogie", "pdamp", "box", -(AXLE_IN+PDAMP_X+PDAMP_R), -(AXLE_IN+PDAMP_X-PDAMP_R), -(PDAMP_Y+PDAMP_R), -(PDAMP_Y-PDAMP_R), PDAMP_Z0, PSPR_Z1, false],
  ["fd_R_in", "bogie", "fd", "box", -(AXLE_IN+FD_HL), -(AXLE_IN-FD_HL), -FD_HW, FD_HW, FD_Z0, FD_Z1, false],
  ["disc_R_in_P", "bogie", "disc", "cyl", -(AXLE_IN), WHEEL_R, DISC_R, DISC_Y0, DISC_Y1, 0, false],
  ["disc_R_in_N", "bogie", "disc", "cyl", -(AXLE_IN), WHEEL_R, DISC_R, -DISC_Y1, -DISC_Y0, 0, false],
  ["calliper_R_in_P", "bogie", "calliper", "box", -(AXLE_IN+CAL_HL), -(AXLE_IN-CAL_HL), CAL_Y0, CAL_Y1, CAL_Z0, CAL_Z1, false],
  ["calliper_R_in_N", "bogie", "calliper", "box", -(AXLE_IN+CAL_HL), -(AXLE_IN-CAL_HL), -(CAL_Y1), -(CAL_Y0), CAL_Z0, CAL_Z1, false],
  ["wheel_R_out_P_tread", "bogie", "wheel", "cyl", -(AXLE_OUT), WHEEL_R, WHEEL_R, WHEEL_Y0, WHEEL_Y1, 0, false],
  ["wheel_R_out_N_tread", "bogie", "wheel", "cyl", -(AXLE_OUT), WHEEL_R, WHEEL_R, -WHEEL_Y1, -WHEEL_Y0, 0, false],
  ["wheel_R_out_P_flange", "bogie", "flange", "cyl", -(AXLE_OUT), WHEEL_R, FLANGE_R, WHEEL_Y0, WHEEL_Y0+FLANGE_T, 0, false],
  ["wheel_R_out_N_flange", "bogie", "flange", "cyl", -(AXLE_OUT), WHEEL_R, FLANGE_R, -(WHEEL_Y0+FLANGE_T), -WHEEL_Y0, 0, false],
  ["axle_R_out", "bogie", "axle", "cyl", -(AXLE_OUT), WHEEL_R, AXLE_R, -AXLE_HALF, AXLE_HALF, 0, false],
  ["axlebox_R_out_P", "bogie", "axlebox", "box", -(AXLE_OUT+AXLEBOX_L/2), -(AXLE_OUT-AXLEBOX_L/2), AXLEBOX_Y0, AXLEBOX_Y1, AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["axlebox_R_out_N", "bogie", "axlebox", "box", -(AXLE_OUT+AXLEBOX_L/2), -(AXLE_OUT-AXLEBOX_L/2), -(AXLEBOX_Y1), -(AXLEBOX_Y0), AXLEBOX_Z0, AXLEBOX_Z1, false],
  ["pspring_R_out_P", "bogie", "pspring", "box", -(AXLE_OUT+PSPR_L/2), -(AXLE_OUT-PSPR_L/2), PSPR_Y0, PSPR_Y1, AXLEBOX_Z1, PSPR_Z1, false],
  ["pspring_R_out_N", "bogie", "pspring", "box", -(AXLE_OUT+PSPR_L/2), -(AXLE_OUT-PSPR_L/2), -(PSPR_Y1), -(PSPR_Y0), AXLEBOX_Z1, PSPR_Z1, false],
  ["pdamp_R_out_P", "bogie", "pdamp", "box", -(AXLE_OUT-PDAMP_X+PDAMP_R), -(AXLE_OUT-PDAMP_X-PDAMP_R), PDAMP_Y-PDAMP_R, PDAMP_Y+PDAMP_R, PDAMP_Z0, PSPR_Z1, false],
  ["pdamp_R_out_N", "bogie", "pdamp", "box", -(AXLE_OUT-PDAMP_X+PDAMP_R), -(AXLE_OUT-PDAMP_X-PDAMP_R), -(PDAMP_Y+PDAMP_R), -(PDAMP_Y-PDAMP_R), PDAMP_Z0, PSPR_Z1, false],
  ["fd_R_out", "bogie", "fd", "box", -(AXLE_OUT+FD_HL), -(AXLE_OUT-FD_HL), -FD_HW, FD_HW, FD_Z0, FD_Z1, false],
  ["disc_R_out_P", "bogie", "disc", "cyl", -(AXLE_OUT), WHEEL_R, DISC_R, DISC_Y0, DISC_Y1, 0, false],
  ["disc_R_out_N", "bogie", "disc", "cyl", -(AXLE_OUT), WHEEL_R, DISC_R, -DISC_Y1, -DISC_Y0, 0, false],
  ["calliper_R_out_P", "bogie", "calliper", "box", -(AXLE_OUT+CAL_HL), -(AXLE_OUT-CAL_HL), CAL_Y0, CAL_Y1, CAL_Z0, CAL_Z1, false],
  ["calliper_R_out_N", "bogie", "calliper", "box", -(AXLE_OUT+CAL_HL), -(AXLE_OUT-CAL_HL), -(CAL_Y1), -(CAL_Y0), CAL_Z0, CAL_Z1, false],
  ["sframe_R_P", "bogie", "sframe", "box", -(BOGIE_X+SFRAME_HL), -(BOGIE_X-SFRAME_HL), SFRAME_Y0, SFRAME_Y1, SFRAME_Z0, SFRAME_Z1, false],
  ["sframe_R_N", "bogie", "sframe", "box", -(BOGIE_X+SFRAME_HL), -(BOGIE_X-SFRAME_HL), -(SFRAME_Y1), -(SFRAME_Y0), SFRAME_Z0, SFRAME_Z1, false],
  ["bolster_R", "bogie", "bolster", "box", -(BOGIE_X+BOLSTER_HL), -(BOGIE_X-BOLSTER_HL), -BOLSTER_Y, BOLSTER_Y, BOLSTER_Z0, BOLSTER_Z1, false],
  ["sec_R_1_P", "bogie", "sec", "box", -(BOGIE_X+SSPR_DX+SSPR_HL), -(BOGIE_X+SSPR_DX-SSPR_HL), SSPR_Y0, SSPR_Y1, SSPR_Z0, SSPR_Z1, false],
  ["sec_R_1_N", "bogie", "sec", "box", -(BOGIE_X+SSPR_DX+SSPR_HL), -(BOGIE_X+SSPR_DX-SSPR_HL), -(SSPR_Y1), -(SSPR_Y0), SSPR_Z0, SSPR_Z1, false],
  ["sec_R_2_P", "bogie", "sec", "box", -(BOGIE_X-SSPR_DX+SSPR_HL), -(BOGIE_X-SSPR_DX-SSPR_HL), SSPR_Y0, SSPR_Y1, SSPR_Z0, SSPR_Z1, false],
  ["sec_R_2_N", "bogie", "sec", "box", -(BOGIE_X-SSPR_DX+SSPR_HL), -(BOGIE_X-SSPR_DX-SSPR_HL), -(SSPR_Y1), -(SSPR_Y0), SSPR_Z0, SSPR_Z1, false],
  ["yawdamp_R_P", "bogie", "yawdamp", "box", -(BOGIE_X+YDAMP_END), -(BOGIE_X-YDAMP_EYE-YDAMP_END), YDAMP_Y-YDAMP_R, YDAMP_Y+YDAMP_R, YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, false],
  ["yawdamp_R_N", "bogie", "yawdamp", "box", -(BOGIE_X+YDAMP_END), -(BOGIE_X-YDAMP_EYE-YDAMP_END), -(YDAMP_Y+YDAMP_R), -(YDAMP_Y-YDAMP_R), YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, false],
  ["yawlug_R_P", "bogie", "yawlug", "box", -(BOGIE_X-YDAMP_EYE+YLUG_HL), -(BOGIE_X-YDAMP_EYE-YLUG_HL), YLUG_Y0, SFRAME_Y1, YDAMP_Z, SFRAME_Z0, false],
  ["yawlug_R_N", "bogie", "yawlug", "box", -(BOGIE_X-YDAMP_EYE+YLUG_HL), -(BOGIE_X-YDAMP_EYE-YLUG_HL), -(SFRAME_Y1), -(YLUG_Y0), YDAMP_Z, SFRAME_Z0, false],
  ["yawbrk_R_leg_P", "chassis", "yawbrk", "box", -(BOGIE_X+YBRK_HL), -(BOGIE_X-YBRK_HL), YBRK_Y0, YBRK_Y1, YDAMP_Z-YDAMP_R, KEEP_Z, true],
  ["yawbrk_R_leg_N", "chassis", "yawbrk", "box", -(BOGIE_X+YBRK_HL), -(BOGIE_X-YBRK_HL), -(YBRK_Y1), -(YBRK_Y0), YDAMP_Z-YDAMP_R, KEEP_Z, true],
  ["yawbrk_R_foot_P", "chassis", "yawbrk", "box", -(BOGIE_X+YBRK_HL), -(BOGIE_X-YBRK_HL), YDAMP_Y-YDAMP_R, YBRK_Y0, YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, true],
  ["yawbrk_R_foot_N", "chassis", "yawbrk", "box", -(BOGIE_X+YBRK_HL), -(BOGIE_X-YBRK_HL), -(YBRK_Y0), -(YDAMP_Y-YDAMP_R), YDAMP_Z-YDAMP_R, YDAMP_Z+YDAMP_R, true],
  ["shaft_F1", "driveline", "shaft", "box", GBOX_CX+GBOX_L/2, AXLE_IN-FD_HL, -SHAFT_R, SHAFT_R, WHEEL_R-SHAFT_R, WHEEL_R+SHAFT_R, false],
  ["shaft_R1", "driveline", "shaft", "box", -(AXLE_IN-FD_HL), GBOX_CX-GBOX_L/2, -SHAFT_R, SHAFT_R, WHEEL_R-SHAFT_R, WHEEL_R+SHAFT_R, false],
  ["shaft_F2", "driveline", "shaft", "box", AXLE_IN+FD_HL, AXLE_OUT-FD_HL, -SHAFT_R, SHAFT_R, WHEEL_R-SHAFT_R, WHEEL_R+SHAFT_R, false],
  ["shaft_R2", "driveline", "shaft", "box", -(AXLE_OUT-FD_HL), -(AXLE_IN+FD_HL), -SHAFT_R, SHAFT_R, WHEEL_R-SHAFT_R, WHEEL_R+SHAFT_R, false],
  ["boiler_P", "equip", "boiler", "box", BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, CLR/2, BOIL_W/2, BOIL_CZ-BOIL_H/2, BOIL_CZ+BOIL_H/2, true],
  ["boiler_N", "equip", "boiler", "box", BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, -(BOIL_W/2), -(CLR/2), BOIL_CZ-BOIL_H/2, BOIL_CZ+BOIL_H/2, true],
  ["fan_P", "equip", "fan", "box", FAN_X0, FAN_X1, FAN_Y0, FAN_Y1, FAN_Z0, FAN_Z1, true],
  ["fan_N", "equip", "fan", "box", FAN_X0, FAN_X1, -(FAN_Y1), -(FAN_Y0), FAN_Z0, FAN_Z1, true],
  ["airduct_P", "equip", "airduct", "box", AIRD_X0, FAN_X0, AIRD_Y0, AIRD_Y1, AIRD_Z0, AIRD_Z1, true],
  ["airduct_N", "equip", "airduct", "box", AIRD_X0, FAN_X0, -(AIRD_Y1), -(AIRD_Y0), AIRD_Z0, AIRD_Z1, true],
  ["flue_P", "equip", "flue", "box", BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["flue_N", "equip", "flue", "box", BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["vaporiser", "equip", "vaporiser", "box", VAP_X0, VAP_X1, -VAP_HW, VAP_HW, VAP_Z0, VAP_Z1, true],
  ["relief_R_P", "equip", "relief", "box", BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D, BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D+FLAME_L, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["relief_R_N", "equip", "relief", "box", BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D, BOIL_CX-BOIL_L/2+BOIL_INS+BURN_D+FLAME_L, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["relief_F_P", "equip", "relief", "box", BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D-FLAME_L, BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["relief_F_N", "equip", "relief", "box", BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D-FLAME_L, BOIL_CX+BOIL_L/2-BOIL_INS-BURN_D, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z, false],
  ["gasvalves", "equip", "gasvalves", "box", GASV_X0, GASV_X1, -GASV_HW, GASV_HW, GASV_Z0, GASV_Z1, true],
  ["gasline_P", "equip", "gasline", "box", GASL_X0, GASL_X1, GASL_Y0, GASL_Y1, GASL_Z0, GASL_Z1, true],
  ["gasline_N", "equip", "gasline", "box", GASL_X0, GASL_X1, -(GASL_Y1), -(GASL_Y0), GASL_Z0, GASL_Z1, true],
  ["gasstub_P", "equip", "gasstub", "box", GASL_X0, GSTUB_X1, GSTUB_Y0, GASL_Y0, GASL_Z0, GASL_Z1, true],
  ["gasstub_N", "equip", "gasstub", "box", GASL_X0, GSTUB_X1, -(GASL_Y0), -(GSTUB_Y0), GASL_Z0, GASL_Z1, true],
  ["turbine", "equip", "turbine", "box", TURB_CX-TURB_L/2, TURB_CX+TURB_L/2, -TURB_W/2, TURB_W/2, TURB_CZ-TURB_H/2, TURB_CZ+TURB_H/2, true],
  ["clutch", "equip", "clutch", "box", CLUT_CX-CLUT_L/2, CLUT_CX+CLUT_L/2, -CLUT_W/2, CLUT_W/2, CLUT_CZ-CLUT_H/2, CLUT_CZ+CLUT_H/2, true],
  ["gearbox", "equip", "gearbox", "box", GBOX_CX-GBOX_L/2, GBOX_CX+GBOX_L/2, -GBOX_W/2, GBOX_W/2, GBOX_CZ-GBOX_H/2, GBOX_CZ+GBOX_H/2, true],
  ["tank_P", "equip", "tank", "box", TANK_X0, TANK_X1, TUNNEL_W/2, TUNNEL_W/2+TANK_UNIT_W, TANK_Z0, TANK_Z1, true],
  ["tank_N", "equip", "tank", "box", TANK_X0, TANK_X1, -(TUNNEL_W/2+TANK_UNIT_W), -(TUNNEL_W/2), TANK_Z0, TANK_Z1, true],
  ["lpg", "equip", "lpg", "box", LPG_CX-LPG_L/2, LPG_CX+LPG_L/2, -LPG_W/2, LPG_W/2, LPG_CZ-LPG_H/2, LPG_CZ+LPG_H/2, true],
  ["airbrake", "equip", "airbrake", "box", ABRK_CX-ABRK_L/2, ABRK_CX+ABRK_L/2, -ABRK_W/2, ABRK_W/2, ABRK_CZ-ABRK_H/2, ABRK_CZ+ABRK_H/2, true],
  ["ballast", "equip", "ballast", "box", BAL_X0, BAL_X1, -BAL_W/2, BAL_W/2, BAL_Z0, BAL_Z1, true],
  ["instr_P", "equip", "instr", "box", INS_X0, INS_X1, INS_Y0, INS_Y1, INS_Z0, INS_Z1, true],
  ["instr_N", "equip", "instr", "box", INS_X0, INS_X1, -(INS_Y1), -(INS_Y0), INS_Z0, INS_Z1, true],
  ["cab", "equip", "cab", "box", CAB_X0, CAB_X1, -CAB_HW, CAB_HW, CAB_Z0, CAB_Z1, true],
  ["crew_body_P", "equip", "crew", "box", CREW_B_X0, CREW_B_X1, CREW_Y0, CREW_Y1, CREW_Z0, CREW_B_Z1, true],
  ["crew_body_N", "equip", "crew", "box", CREW_B_X0, CREW_B_X1, -(CREW_Y1), -(CREW_Y0), CREW_Z0, CREW_B_Z1, true],
  ["crew_thigh_P", "equip", "crew", "box", CREW_B_X1, CREW_T_X1, CREW_Y0, CREW_Y1, CREW_Z0, CREW_T_Z1, true],
  ["crew_thigh_N", "equip", "crew", "box", CREW_B_X1, CREW_T_X1, -(CREW_Y1), -(CREW_Y0), CREW_Z0, CREW_T_Z1, true],
  ["crew_shank_P", "equip", "crew", "box", CREW_T_X1, CREW_S_X1, CREW_Y0, CREW_Y1, CREW_Z0, CREW_S_Z1, true],
  ["crew_shank_N", "equip", "crew", "box", CREW_T_X1, CREW_S_X1, -(CREW_Y1), -(CREW_Y0), CREW_Z0, CREW_S_Z1, true],
  ["crew_foot_P", "equip", "crew", "box", CREW_S_X1, CREW_F_X1, CREW_Y0, CREW_Y1, CREW_Z0, CREW_F_Z1, true],
  ["crew_foot_N", "equip", "crew", "box", CREW_S_X1, CREW_F_X1, -(CREW_Y1), -(CREW_Y0), CREW_Z0, CREW_F_Z1, true],
  ["shield", "equip", "shield", "box", SHLD_X0, SHLD_X1, -SHLD_HW, SHLD_HW, SHLD_Z0, SHLD_Z1, true],
  ["batt_P", "equip", "batt", "box", BATT_X0, BATT_X1, LANE_Y0, LANE_Y1, LANE_Z0, LANE_Z1, true],
  ["batt_N", "equip", "batt", "box", BATT_X0, BATT_X1, -(LANE_Y1), -(LANE_Y0), LANE_Z0, LANE_Z1, true],
  ["pump_P", "equip", "pump", "box", PUMP_X0, PUMP_X1, LANE_Y0, LANE_Y1, LANE_Z0, LANE_Z1, true],
  ["pump_N", "equip", "pump", "box", PUMP_X0, PUMP_X1, -(LANE_Y1), -(LANE_Y0), LANE_Z0, LANE_Z1, true],
  ["oilcooler", "equip", "oilcooler", "box", OILC_X0, OILC_X1, OILC_Y0, OILC_Y1, OILC_Z0, OILC_Z1, true],
  ["oilpump", "equip", "oilpump", "box", OILP_X0, OILP_X1, OILP_Y0, OILP_Y1, OILP_Z0, OILP_Z1, true],
  ["plantfan_P", "equip", "plantfan", "box", PFAN_X0, PFAN_X1, PFAN_Y0, PFAN_Y1, PFAN_Z0, PFAN_Z1, true],
  ["plantfan_N", "equip", "plantfan", "box", PFAN_X0, PFAN_X1, -(PFAN_Y1), -(PFAN_Y0), PFAN_Z0, PFAN_Z1, true],
  ["cabfan_P", "equip", "cabfan", "box", CFAN_X0, CFAN_X1, CFAN_Y0, CFAN_Y1, CFAN_Z0, CFAN_Z1, true],
  ["cabfan_N", "equip", "cabfan", "box", CFAN_X0, CFAN_X1, -(CFAN_Y1), -(CFAN_Y0), CFAN_Z0, CFAN_Z1, true],
  ["battfan_P", "equip", "battfan", "box", BFAN_X0, BFAN_X1, BFAN_Y0, BFAN_Y1, BFAN_Z0, BFAN_Z1, true],
  ["battfan_N", "equip", "battfan", "box", BFAN_X0, BFAN_X1, -(BFAN_Y1), -(BFAN_Y0), BFAN_Z0, BFAN_Z1, true],
  ["duct", "equip", "duct", "box", DUCT_X0, DUCT_X1, -DUCT_HW, DUCT_HW, DUCT_Z0, DUCT_Z1, false],
  ["crush_F_P", "equip", "crush", "box", CRUSH_X0, HALF_L-HS_T-CLR, CRUSH_Y0, CRUSH_Y1, CRUSH_Z0, CRUSH_Z1, true],
  ["crush_F_N", "equip", "crush", "box", CRUSH_X0, HALF_L-HS_T-CLR, -(CRUSH_Y1), -(CRUSH_Y0), CRUSH_Z0, CRUSH_Z1, true],
  ["crush_R_P", "equip", "crush", "box", -(HALF_L-HS_T-CLR), -CRUSH_X0, CRUSH_Y0, CRUSH_Y1, CRUSH_Z0, CRUSH_Z1, true],
  ["crush_R_N", "equip", "crush", "box", -(HALF_L-HS_T-CLR), -CRUSH_X0, -(CRUSH_Y1), -(CRUSH_Y0), CRUSH_Z0, CRUSH_Z1, true],
  ["bulkhead", "equip", "bulkhead", "box", BKHD_X0, BKHD_X1, -BKHD_HW, BKHD_HW, BKHD_Z0, BKHD_Z1, true],
  ["bulkheadtop", "equip", "bulkhead", "box", BKHD_X0, BKHD_X1, -BKHD_TOP_HW, BKHD_TOP_HW, BKHD_Z1+CLR, BKHD_TOP_Z1, true],
  ["firesys", "equip", "firesys", "box", FIRE_X0, FIRE_X1, -FIRE_HW, FIRE_HW, FIRE_Z0, FIRE_Z1, true],
  ["chute", "equip", "chute", "box", CHUTE_X0, CHUTE_X1, -CHUTE_HW, CHUTE_HW, CHUTE_Z0, CHUTE_Z1, false],
  ["vent", "equip", "vent", "box", VENT_X0, VENT_X1, -VENT_HW, VENT_HW, VENT_Z0, ROOF_FULL_Z, false],
  ["hoop_main_leg_P", "equip", "hoop", "box", HOOP_X0, HOOP_X0+HOOP_T, HOOP_Y0, HOOP_Y1, CAB_Z0, HOOP_Z1-HOOP_T, true],
  ["hoop_main_leg_N", "equip", "hoop", "box", HOOP_X0, HOOP_X0+HOOP_T, -(HOOP_Y1), -(HOOP_Y0), CAB_Z0, HOOP_Z1-HOOP_T, true],
  ["hoop_main_top", "equip", "hoop", "box", HOOP_X0, HOOP_X0+HOOP_T, -HOOP_Y1, HOOP_Y1, HOOP_Z1-HOOP_T, HOOP_Z1, true],
  ["hoop_halo_a_P", "equip", "hoop", "box", HOOP_X0+HOOP_T, HALO_X1, HOOP_Y0, HOOP_Y1, 1.98, 2.05, true],
  ["hoop_halo_a_N", "equip", "hoop", "box", HOOP_X0+HOOP_T, HALO_X1, -(HOOP_Y1), -(HOOP_Y0), 1.98, 2.05, true],
  ["hoop_halomid_a", "equip", "hoop", "box", HOOP_X0+HOOP_T, HALO_X1, -HALO_HW, HALO_HW, 1.98, 2.05, true],
  ["hoop_halo_b_P", "equip", "hoop", "box", HALO_X1, HALO_X2, HOOP_Y0, HOOP_Y1, 1.78, 2.05, true],
  ["hoop_halo_b_N", "equip", "hoop", "box", HALO_X1, HALO_X2, -(HOOP_Y1), -(HOOP_Y0), 1.78, 2.05, true],
  ["hoop_halomid_b", "equip", "hoop", "box", HALO_X1, HALO_X2, -HALO_HW, HALO_HW, 1.78, 2.05, true],
  ["hoop_halo_c_P", "equip", "hoop", "box", HALO_X2, HOOPF_X0, HOOP_Y0, HOOP_Y1, 1.58, 1.85, true],
  ["hoop_halo_c_N", "equip", "hoop", "box", HALO_X2, HOOPF_X0, -(HOOP_Y1), -(HOOP_Y0), 1.58, 1.85, true],
  ["hoop_halomid_c", "equip", "hoop", "box", HALO_X2, HOOPF_X0, -HALO_HW, HALO_HW, 1.58, 1.85, true],
  ["hoop_front_leg_P", "equip", "hoop", "box", HOOPF_X0, HOOPF_X0+HOOP_T, HOOP_Y0, HOOP_Y1, CAB_Z0, HOOPF_Z1-HOOP_T, true],
  ["hoop_front_leg_N", "equip", "hoop", "box", HOOPF_X0, HOOPF_X0+HOOP_T, -(HOOP_Y1), -(HOOP_Y0), CAB_Z0, HOOPF_Z1-HOOP_T, true],
  ["hoop_front_top", "equip", "hoop", "box", HOOPF_X0, HOOPF_X0+HOOP_T, -HOOP_Y1, HOOP_Y1, HOOPF_Z1-HOOP_T, HOOPF_Z1, true],
  ["headrest_P", "equip", "headrest", "box", HOOP_X0, HOOP_X0+HOOP_T, REST_Y0, REST_Y1, REST_Z0, REST_Z1, true],
  ["headrest_N", "equip", "headrest", "box", HOOP_X0, HOOP_X0+HOOP_T, -(REST_Y1), -(REST_Y0), REST_Z0, REST_Z1, true],
  ["breathair", "equip", "breathair", "box", BAIR_X0, BAIR_X1, -BAIR_HW, BAIR_HW, BAIR_Z0, BAIR_Z1, true],
  ["crush_nose_a_P", "equip", "crush", "box", HALF_L+CLR, NOSE_X1, NOSE_Y0, NOSE_Y1, NOSE_Z0, NOSE_Z1, false],
  ["crush_nose_a_N", "equip", "crush", "box", HALF_L+CLR, NOSE_X1, -(NOSE_Y1), -(NOSE_Y0), NOSE_Z0, NOSE_Z1, false],
  ["crush_nose_b_P", "equip", "crush", "box", NOSE_X1, NOSE_X2, NOSE_Y0, NOSE_Y1, NOSE_TIP_Z0, NOSE_TIP_Z1, false],
  ["crush_nose_b_N", "equip", "crush", "box", NOSE_X1, NOSE_X2, -(NOSE_Y1), -(NOSE_Y0), NOSE_TIP_Z0, NOSE_TIP_Z1, false],
  ["autostop", "equip", "autostop", "box", AUTO_X0, AUTO_X1, -AUTO_HW, AUTO_HW, AUTO_Z0, AUTO_Z1, true],
  ["protect_P", "equip", "protect", "box", PROT_X0, PROT_X1, LANE_Y0, LANE_Y1, PROT_Z0, PROT_Z1, true],
  ["protect_N", "equip", "protect", "box", PROT_X0, PROT_X1, -(LANE_Y1), -(LANE_Y0), PROT_Z0, PROT_Z1, true],
  ["recorder", "equip", "recorder", "box", REC_X0, REC_X1, -REC_HW, REC_HW, REC_Z0, REC_Z1, true],
  ["guide_F_in_P", "bogie", "guide", "box", AXLE_IN-GUIDE_HL, AXLE_IN+GUIDE_HL, GUIDE_Y0, GUIDE_Y1, GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_F_in_N", "bogie", "guide", "box", AXLE_IN-GUIDE_HL, AXLE_IN+GUIDE_HL, -(GUIDE_Y1), -(GUIDE_Y0), GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_F_out_P", "bogie", "guide", "box", AXLE_OUT-GUIDE_HL, AXLE_OUT+GUIDE_HL, GUIDE_Y0, GUIDE_Y1, GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_F_out_N", "bogie", "guide", "box", AXLE_OUT-GUIDE_HL, AXLE_OUT+GUIDE_HL, -(GUIDE_Y1), -(GUIDE_Y0), GUIDE_Z0, AXLEBOX_Z0, false],
  ["sensor_F_P", "bogie", "sensor", "box", BOGIE_X-SENSOR_HL, BOGIE_X+SENSOR_HL, SFRAME_Y0+0.02, SFRAME_Y1-0.02, SFRAME_Z1, SFRAME_Z1+0.04, false],
  ["sensor_F_N", "bogie", "sensor", "box", BOGIE_X-SENSOR_HL, BOGIE_X+SENSOR_HL, -(SFRAME_Y1-0.02), -(SFRAME_Y0+0.02), SFRAME_Z1, SFRAME_Z1+0.04, false],
  ["guide_R_in_P", "bogie", "guide", "box", -(AXLE_IN+GUIDE_HL), -(AXLE_IN-GUIDE_HL), GUIDE_Y0, GUIDE_Y1, GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_R_in_N", "bogie", "guide", "box", -(AXLE_IN+GUIDE_HL), -(AXLE_IN-GUIDE_HL), -(GUIDE_Y1), -(GUIDE_Y0), GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_R_out_P", "bogie", "guide", "box", -(AXLE_OUT+GUIDE_HL), -(AXLE_OUT-GUIDE_HL), GUIDE_Y0, GUIDE_Y1, GUIDE_Z0, AXLEBOX_Z0, false],
  ["guide_R_out_N", "bogie", "guide", "box", -(AXLE_OUT+GUIDE_HL), -(AXLE_OUT-GUIDE_HL), -(GUIDE_Y1), -(GUIDE_Y0), GUIDE_Z0, AXLEBOX_Z0, false],
  ["sensor_R_P", "bogie", "sensor", "box", -(BOGIE_X+SENSOR_HL), -(BOGIE_X-SENSOR_HL), SFRAME_Y0+0.02, SFRAME_Y1-0.02, SFRAME_Z1, SFRAME_Z1+0.04, false],
  ["sensor_R_N", "bogie", "sensor", "box", -(BOGIE_X+SENSOR_HL), -(BOGIE_X-SENSOR_HL), -(SFRAME_Y1-0.02), -(SFRAME_Y0+0.02), SFRAME_Z1, SFRAME_Z1+0.04, false],
  ["skirt_P", "skirt", "skirt", "box", -GIRD_X, GIRD_X, SKIRT_Y0, SKIRT_Y1, SKIRT_Z0, KEEP_Z, false],
  ["skirt_N", "skirt", "skirt", "box", -GIRD_X, GIRD_X, -(SKIRT_Y1), -(SKIRT_Y0), SKIRT_Z0, KEEP_Z, false],
  ["shellenv", "shell", "shellenv", "box", -HALF_L, HALF_L, -HW_FULL, HW_FULL, KEEP_Z, ROOF_FULL_Z, false],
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
  ["wheel_F_in_P", "bogie", "wheel", "rev", [AXLE_IN, WHEEL_R, [[WHEEL_Y0, WHEEL_RIM_IN], [WHEEL_Y0, FLANGE_R-0.007], [WHEEL_Y0+0.006, FLANGE_R], [WHEEL_Y0+0.014, FLANGE_R], [WHEEL_Y0+0.0242, WHEEL_R+0.004], [WHEEL_Y0+0.0275, WHEEL_R+0.0012], [(WHEEL_Y0+FLANGE_T), WHEEL_R], [WHEEL_Y1-0.005, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [WHEEL_Y1, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [WHEEL_Y1, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2, WHEEL_HUB_R], [WHEEL_HUB_Y1, WHEEL_HUB_R], [WHEEL_HUB_Y1, AXLE_R], [WHEEL_HUB_Y0, AXLE_R], [WHEEL_HUB_Y0, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2, WHEEL_RIM_IN]]], ["wheel_F_in_P_tread", "wheel_F_in_P_flange"]],
  ["wheel_F_in_N", "bogie", "wheel", "rev", [AXLE_IN, WHEEL_R, [[-(WHEEL_Y0), WHEEL_RIM_IN], [-(WHEEL_Y0), FLANGE_R-0.007], [-(WHEEL_Y0+0.006), FLANGE_R], [-(WHEEL_Y0+0.014), FLANGE_R], [-(WHEEL_Y0+0.0242), WHEEL_R+0.004], [-(WHEEL_Y0+0.0275), WHEEL_R+0.0012], [-((WHEEL_Y0+FLANGE_T)), WHEEL_R], [-(WHEEL_Y1-0.005), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [-(WHEEL_Y1), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [-(WHEEL_Y1), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), AXLE_R], [-(WHEEL_HUB_Y0), AXLE_R], [-(WHEEL_HUB_Y0), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2), WHEEL_RIM_IN]]], ["wheel_F_in_N_tread", "wheel_F_in_N_flange"]],
  ["axle_F_in", "bogie", "axle", "rev", [AXLE_IN, WHEEL_R, [[-(AXLE_HALF), 0], [-(AXLE_HALF), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_BODY_R], [0, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_R], [DISC_Y1+0.020, AXLE_R], [DISC_Y1+0.020, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_R], [WHEEL_Y1, AXLE_R], [WHEEL_Y1, AXLE_JOURNAL_R], [AXLE_HALF, AXLE_JOURNAL_R], [AXLE_HALF, 0]]], ["axle_F_in"]],
  ["axlebox_F_in_P", "bogie", "axlebox", "polyy", [AXLEBOX_Y0, AXLEBOX_Y1-AXLEBOX_CAP_L, [[AXLE_IN-AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_IN+AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_IN+AXLEBOX_L/2, WHEEL_R+0.013], [AXLE_IN+AXLEBOX_L/2-0.040, AXLEBOX_Z0], [AXLE_IN-AXLEBOX_L/2+0.040, AXLEBOX_Z0], [AXLE_IN-AXLEBOX_L/2, WHEEL_R+0.013]]], ["axlebox_F_in_P"]],
  ["axlebox_F_in_N", "bogie", "axlebox", "polyy", [-(AXLEBOX_Y1-AXLEBOX_CAP_L), -(AXLEBOX_Y0), [[AXLE_IN-AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_IN+AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_IN+AXLEBOX_L/2, WHEEL_R+0.013], [AXLE_IN+AXLEBOX_L/2-0.040, AXLEBOX_Z0], [AXLE_IN-AXLEBOX_L/2+0.040, AXLEBOX_Z0], [AXLE_IN-AXLEBOX_L/2, WHEEL_R+0.013]]], ["axlebox_F_in_N"]],
  ["axlecap_F_in_P", "bogie", "axlebox", "cyl", [AXLE_IN, WHEEL_R, AXLEBOX_CAP_R, AXLEBOX_Y1-AXLEBOX_CAP_L, AXLEBOX_Y1], ["axlebox_F_in_P"]],
  ["axlecap_F_in_N", "bogie", "axlebox", "cyl", [AXLE_IN, WHEEL_R, AXLEBOX_CAP_R, -(AXLEBOX_Y1), -(AXLEBOX_Y1-AXLEBOX_CAP_L)], ["axlebox_F_in_N"]],
  ["pspring_F_in_P_1", "bogie", "spring", "coil", [AXLE_IN-PSPR_L/4, (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_in_P"]],
  ["pspring_F_in_N_1", "bogie", "spring", "coil", [AXLE_IN-PSPR_L/4, -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_in_N"]],
  ["pspring_F_in_P_2", "bogie", "spring", "coil", [AXLE_IN+PSPR_L/4, (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_in_P"]],
  ["pspring_F_in_N_2", "bogie", "spring", "coil", [AXLE_IN+PSPR_L/4, -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_in_N"]],
  ["pdamp_F_in_P", "bogie", "damper", "ecz", [AXLE_IN+PDAMP_X, PDAMP_Y, PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_F_in_P"]],
  ["pdamp_F_in_N", "bogie", "damper", "ecz", [AXLE_IN+PDAMP_X, -(PDAMP_Y), PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_F_in_N"]],
  ["pdamprod_F_in_P", "bogie", "damper", "ecz", [AXLE_IN+PDAMP_X, PDAMP_Y, PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_F_in_P"]],
  ["pdamprod_F_in_N", "bogie", "damper", "ecz", [AXLE_IN+PDAMP_X, -(PDAMP_Y), PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_F_in_N"]],
  ["fd_F_in", "bogie", "fd", "rev", [AXLE_IN, WHEEL_R, [[-FD_HW, FD_BORE_R], [-FD_HW, FD_END_R], [-FD_HW+0.080, FD_END_R], [-FD_HW+0.110, FD_HL], [FD_HW-0.110, FD_HL], [FD_HW-0.080, FD_END_R], [FD_HW, FD_END_R], [FD_HW, FD_BORE_R]]], ["fd_F_in"]],
  ["fdstub_F_in_a", "bogie", "fd", "ecx", [AXLE_IN-FD_HL, AXLE_IN-FD_HL+FD_STUB_L, 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_F_in"]],
  ["fdstub_F_in_b", "bogie", "fd", "ecx", [AXLE_IN+FD_HL-FD_STUB_L, AXLE_IN+FD_HL, 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_F_in"]],
  ["disc_F_in_P", "bogie", "disc", "rev", [AXLE_IN, WHEEL_R, [[DISC_Y0, AXLE_R], [DISC_Y1, AXLE_R], [DISC_Y1, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_RING_R], [DISC_Y1, DISC_RING_R], [DISC_Y1, DISC_R], [DISC_Y0, DISC_R], [DISC_Y0, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_HUB_R], [DISC_Y0, DISC_HUB_R]]], ["disc_F_in_P"]],
  ["disc_F_in_N", "bogie", "disc", "rev", [AXLE_IN, WHEEL_R, [[-(DISC_Y0), AXLE_R], [-(DISC_Y1), AXLE_R], [-(DISC_Y1), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_RING_R], [-(DISC_Y1), DISC_RING_R], [-(DISC_Y1), DISC_R], [-(DISC_Y0), DISC_R], [-(DISC_Y0), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_HUB_R], [-(DISC_Y0), DISC_HUB_R]]], ["disc_F_in_N"]],
  ["calliper_F_in_P", "bogie", "calliper", "polyx", [AXLE_IN-CAL_HL, AXLE_IN+CAL_HL, [[CAL_Y0, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z0], [CAL_Y1, CAL_Z0], [CAL_Y1, CAL_Z1], [CAL_Y0, CAL_Z1]]], ["calliper_F_in_P"]],
  ["calliper_F_in_N", "bogie", "calliper", "polyx", [AXLE_IN-CAL_HL, AXLE_IN+CAL_HL, [[-(CAL_Y0), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z0], [-(CAL_Y1), CAL_Z0], [-(CAL_Y1), CAL_Z1], [-(CAL_Y0), CAL_Z1]]], ["calliper_F_in_N"]],
  ["wheel_F_out_P", "bogie", "wheel", "rev", [AXLE_OUT, WHEEL_R, [[WHEEL_Y0, WHEEL_RIM_IN], [WHEEL_Y0, FLANGE_R-0.007], [WHEEL_Y0+0.006, FLANGE_R], [WHEEL_Y0+0.014, FLANGE_R], [WHEEL_Y0+0.0242, WHEEL_R+0.004], [WHEEL_Y0+0.0275, WHEEL_R+0.0012], [(WHEEL_Y0+FLANGE_T), WHEEL_R], [WHEEL_Y1-0.005, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [WHEEL_Y1, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [WHEEL_Y1, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2, WHEEL_HUB_R], [WHEEL_HUB_Y1, WHEEL_HUB_R], [WHEEL_HUB_Y1, AXLE_R], [WHEEL_HUB_Y0, AXLE_R], [WHEEL_HUB_Y0, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2, WHEEL_RIM_IN]]], ["wheel_F_out_P_tread", "wheel_F_out_P_flange"]],
  ["wheel_F_out_N", "bogie", "wheel", "rev", [AXLE_OUT, WHEEL_R, [[-(WHEEL_Y0), WHEEL_RIM_IN], [-(WHEEL_Y0), FLANGE_R-0.007], [-(WHEEL_Y0+0.006), FLANGE_R], [-(WHEEL_Y0+0.014), FLANGE_R], [-(WHEEL_Y0+0.0242), WHEEL_R+0.004], [-(WHEEL_Y0+0.0275), WHEEL_R+0.0012], [-((WHEEL_Y0+FLANGE_T)), WHEEL_R], [-(WHEEL_Y1-0.005), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [-(WHEEL_Y1), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [-(WHEEL_Y1), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), AXLE_R], [-(WHEEL_HUB_Y0), AXLE_R], [-(WHEEL_HUB_Y0), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2), WHEEL_RIM_IN]]], ["wheel_F_out_N_tread", "wheel_F_out_N_flange"]],
  ["axle_F_out", "bogie", "axle", "rev", [AXLE_OUT, WHEEL_R, [[-(AXLE_HALF), 0], [-(AXLE_HALF), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_BODY_R], [0, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_R], [DISC_Y1+0.020, AXLE_R], [DISC_Y1+0.020, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_R], [WHEEL_Y1, AXLE_R], [WHEEL_Y1, AXLE_JOURNAL_R], [AXLE_HALF, AXLE_JOURNAL_R], [AXLE_HALF, 0]]], ["axle_F_out"]],
  ["axlebox_F_out_P", "bogie", "axlebox", "polyy", [AXLEBOX_Y0, AXLEBOX_Y1-AXLEBOX_CAP_L, [[AXLE_OUT-AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_OUT+AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_OUT+AXLEBOX_L/2, WHEEL_R+0.013], [AXLE_OUT+AXLEBOX_L/2-0.040, AXLEBOX_Z0], [AXLE_OUT-AXLEBOX_L/2+0.040, AXLEBOX_Z0], [AXLE_OUT-AXLEBOX_L/2, WHEEL_R+0.013]]], ["axlebox_F_out_P"]],
  ["axlebox_F_out_N", "bogie", "axlebox", "polyy", [-(AXLEBOX_Y1-AXLEBOX_CAP_L), -(AXLEBOX_Y0), [[AXLE_OUT-AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_OUT+AXLEBOX_L/2, AXLEBOX_Z1], [AXLE_OUT+AXLEBOX_L/2, WHEEL_R+0.013], [AXLE_OUT+AXLEBOX_L/2-0.040, AXLEBOX_Z0], [AXLE_OUT-AXLEBOX_L/2+0.040, AXLEBOX_Z0], [AXLE_OUT-AXLEBOX_L/2, WHEEL_R+0.013]]], ["axlebox_F_out_N"]],
  ["axlecap_F_out_P", "bogie", "axlebox", "cyl", [AXLE_OUT, WHEEL_R, AXLEBOX_CAP_R, AXLEBOX_Y1-AXLEBOX_CAP_L, AXLEBOX_Y1], ["axlebox_F_out_P"]],
  ["axlecap_F_out_N", "bogie", "axlebox", "cyl", [AXLE_OUT, WHEEL_R, AXLEBOX_CAP_R, -(AXLEBOX_Y1), -(AXLEBOX_Y1-AXLEBOX_CAP_L)], ["axlebox_F_out_N"]],
  ["pspring_F_out_P_1", "bogie", "spring", "coil", [AXLE_OUT-PSPR_L/4, (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_out_P"]],
  ["pspring_F_out_N_1", "bogie", "spring", "coil", [AXLE_OUT-PSPR_L/4, -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_out_N"]],
  ["pspring_F_out_P_2", "bogie", "spring", "coil", [AXLE_OUT+PSPR_L/4, (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_out_P"]],
  ["pspring_F_out_N_2", "bogie", "spring", "coil", [AXLE_OUT+PSPR_L/4, -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_F_out_N"]],
  ["pdamp_F_out_P", "bogie", "damper", "ecz", [AXLE_OUT-PDAMP_X, PDAMP_Y, PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_F_out_P"]],
  ["pdamp_F_out_N", "bogie", "damper", "ecz", [AXLE_OUT-PDAMP_X, -(PDAMP_Y), PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_F_out_N"]],
  ["pdamprod_F_out_P", "bogie", "damper", "ecz", [AXLE_OUT-PDAMP_X, PDAMP_Y, PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_F_out_P"]],
  ["pdamprod_F_out_N", "bogie", "damper", "ecz", [AXLE_OUT-PDAMP_X, -(PDAMP_Y), PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_F_out_N"]],
  ["fd_F_out", "bogie", "fd", "rev", [AXLE_OUT, WHEEL_R, [[-FD_HW, FD_BORE_R], [-FD_HW, FD_END_R], [-FD_HW+0.080, FD_END_R], [-FD_HW+0.110, FD_HL], [FD_HW-0.110, FD_HL], [FD_HW-0.080, FD_END_R], [FD_HW, FD_END_R], [FD_HW, FD_BORE_R]]], ["fd_F_out"]],
  ["fdstub_F_out_a", "bogie", "fd", "ecx", [AXLE_OUT-FD_HL, AXLE_OUT-FD_HL+FD_STUB_L, 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_F_out"]],
  ["disc_F_out_P", "bogie", "disc", "rev", [AXLE_OUT, WHEEL_R, [[DISC_Y0, AXLE_R], [DISC_Y1, AXLE_R], [DISC_Y1, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_RING_R], [DISC_Y1, DISC_RING_R], [DISC_Y1, DISC_R], [DISC_Y0, DISC_R], [DISC_Y0, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_HUB_R], [DISC_Y0, DISC_HUB_R]]], ["disc_F_out_P"]],
  ["disc_F_out_N", "bogie", "disc", "rev", [AXLE_OUT, WHEEL_R, [[-(DISC_Y0), AXLE_R], [-(DISC_Y1), AXLE_R], [-(DISC_Y1), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_RING_R], [-(DISC_Y1), DISC_RING_R], [-(DISC_Y1), DISC_R], [-(DISC_Y0), DISC_R], [-(DISC_Y0), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_HUB_R], [-(DISC_Y0), DISC_HUB_R]]], ["disc_F_out_N"]],
  ["calliper_F_out_P", "bogie", "calliper", "polyx", [AXLE_OUT-CAL_HL, AXLE_OUT+CAL_HL, [[CAL_Y0, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z0], [CAL_Y1, CAL_Z0], [CAL_Y1, CAL_Z1], [CAL_Y0, CAL_Z1]]], ["calliper_F_out_P"]],
  ["calliper_F_out_N", "bogie", "calliper", "polyx", [AXLE_OUT-CAL_HL, AXLE_OUT+CAL_HL, [[-(CAL_Y0), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z0], [-(CAL_Y1), CAL_Z0], [-(CAL_Y1), CAL_Z1], [-(CAL_Y0), CAL_Z1]]], ["calliper_F_out_N"]],
  ["sframe_F_P", "bogie", "frame", "polyy", [SFRAME_Y0, SFRAME_Y1, [[BOGIE_X-SFRAME_HL, SFRAME_Z0], [BOGIE_X+SFRAME_HL, SFRAME_Z0], [BOGIE_X+SFRAME_HL, SFRAME_Z0+0.060], [BOGIE_X+1.250, SFRAME_Z0+0.100], [BOGIE_X+0.750, SFRAME_Z0+0.100], [BOGIE_X+0.450, SFRAME_Z1], [BOGIE_X-0.450, SFRAME_Z1], [BOGIE_X-0.750, SFRAME_Z0+0.100], [BOGIE_X-1.250, SFRAME_Z0+0.100], [BOGIE_X-SFRAME_HL, SFRAME_Z0+0.060]]], ["sframe_F_P"]],
  ["sframe_F_N", "bogie", "frame", "polyy", [-(SFRAME_Y1), -(SFRAME_Y0), [[BOGIE_X-SFRAME_HL, SFRAME_Z0], [BOGIE_X+SFRAME_HL, SFRAME_Z0], [BOGIE_X+SFRAME_HL, SFRAME_Z0+0.060], [BOGIE_X+1.250, SFRAME_Z0+0.100], [BOGIE_X+0.750, SFRAME_Z0+0.100], [BOGIE_X+0.450, SFRAME_Z1], [BOGIE_X-0.450, SFRAME_Z1], [BOGIE_X-0.750, SFRAME_Z0+0.100], [BOGIE_X-1.250, SFRAME_Z0+0.100], [BOGIE_X-SFRAME_HL, SFRAME_Z0+0.060]]], ["sframe_F_N"]],
  ["bolster_F", "bogie", "frame", "polyy", [-BOLSTER_Y, BOLSTER_Y, [[BOGIE_X-BOLSTER_HL+BOLSTER_CH, BOLSTER_Z0], [BOGIE_X+BOLSTER_HL-BOLSTER_CH, BOLSTER_Z0], [BOGIE_X+BOLSTER_HL, BOLSTER_Z0+BOLSTER_CH], [BOGIE_X+BOLSTER_HL, BOLSTER_Z1-BOLSTER_CH], [BOGIE_X+BOLSTER_HL-BOLSTER_CH, BOLSTER_Z1], [BOGIE_X-BOLSTER_HL+BOLSTER_CH, BOLSTER_Z1], [BOGIE_X-BOLSTER_HL, BOLSTER_Z1-BOLSTER_CH], [BOGIE_X-BOLSTER_HL, BOLSTER_Z0+BOLSTER_CH]]], ["bolster_F"]],
  ["sec_F_1_P", "bogie", "spring", "coil", [BOGIE_X+SSPR_DX, (SSPR_Y0+SSPR_Y1)/2, (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_F_1_P"]],
  ["sec_F_1_N", "bogie", "spring", "coil", [BOGIE_X+SSPR_DX, -((SSPR_Y0+SSPR_Y1)/2), (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_F_1_N"]],
  ["sec_F_2_P", "bogie", "spring", "coil", [BOGIE_X-SSPR_DX, (SSPR_Y0+SSPR_Y1)/2, (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_F_2_P"]],
  ["sec_F_2_N", "bogie", "spring", "coil", [BOGIE_X-SSPR_DX, -((SSPR_Y0+SSPR_Y1)/2), (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_F_2_N"]],
  ["yawdamp_F_P", "bogie", "yawdamp", "ecx", [BOGIE_X-YDAMP_COVER_L, BOGIE_X-YDAMP_EYE_R, YDAMP_Y, YDAMP_Z, YDAMP_R, YDAMP_R], ["yawdamp_F_P"]],
  ["yawdamp_F_N", "bogie", "yawdamp", "ecx", [BOGIE_X-YDAMP_COVER_L, BOGIE_X-YDAMP_EYE_R, -(YDAMP_Y), YDAMP_Z, YDAMP_R, YDAMP_R], ["yawdamp_F_N"]],
  ["yawrod_F_P", "bogie", "yawdamp", "ecx", [BOGIE_X-YDAMP_EYE+YDAMP_EYE_R, BOGIE_X-YDAMP_COVER_L, YDAMP_Y, YDAMP_Z, YDAMP_ROD_R, YDAMP_ROD_R], ["yawdamp_F_P"]],
  ["yawrod_F_N", "bogie", "yawdamp", "ecx", [BOGIE_X-YDAMP_EYE+YDAMP_EYE_R, BOGIE_X-YDAMP_COVER_L, -(YDAMP_Y), YDAMP_Z, YDAMP_ROD_R, YDAMP_ROD_R], ["yawdamp_F_N"]],
  ["yaweye_F_near_P", "bogie", "yawdamp", "cyl", [BOGIE_X, YDAMP_Z, YDAMP_EYE_R, YDAMP_Y-YDAMP_EYE_HW, YDAMP_Y+YDAMP_EYE_HW], ["yawdamp_F_P"]],
  ["yaweye_F_near_N", "bogie", "yawdamp", "cyl", [BOGIE_X, YDAMP_Z, YDAMP_EYE_R, -(YDAMP_Y+YDAMP_EYE_HW), -(YDAMP_Y-YDAMP_EYE_HW)], ["yawdamp_F_N"]],
  ["yaweye_F_far_P", "bogie", "yawdamp", "cyl", [BOGIE_X-YDAMP_EYE, YDAMP_Z, YDAMP_EYE_R, YDAMP_Y-YDAMP_EYE_HW, YDAMP_Y+YDAMP_EYE_HW], ["yawdamp_F_P"]],
  ["yaweye_F_far_N", "bogie", "yawdamp", "cyl", [BOGIE_X-YDAMP_EYE, YDAMP_Z, YDAMP_EYE_R, -(YDAMP_Y+YDAMP_EYE_HW), -(YDAMP_Y-YDAMP_EYE_HW)], ["yawdamp_F_N"]],
  ["wheel_R_in_P", "bogie", "wheel", "rev", [-(AXLE_IN), WHEEL_R, [[WHEEL_Y0, WHEEL_RIM_IN], [WHEEL_Y0, FLANGE_R-0.007], [WHEEL_Y0+0.006, FLANGE_R], [WHEEL_Y0+0.014, FLANGE_R], [WHEEL_Y0+0.0242, WHEEL_R+0.004], [WHEEL_Y0+0.0275, WHEEL_R+0.0012], [(WHEEL_Y0+FLANGE_T), WHEEL_R], [WHEEL_Y1-0.005, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [WHEEL_Y1, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [WHEEL_Y1, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2, WHEEL_HUB_R], [WHEEL_HUB_Y1, WHEEL_HUB_R], [WHEEL_HUB_Y1, AXLE_R], [WHEEL_HUB_Y0, AXLE_R], [WHEEL_HUB_Y0, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2, WHEEL_RIM_IN]]], ["wheel_R_in_P_tread", "wheel_R_in_P_flange"]],
  ["wheel_R_in_N", "bogie", "wheel", "rev", [-(AXLE_IN), WHEEL_R, [[-(WHEEL_Y0), WHEEL_RIM_IN], [-(WHEEL_Y0), FLANGE_R-0.007], [-(WHEEL_Y0+0.006), FLANGE_R], [-(WHEEL_Y0+0.014), FLANGE_R], [-(WHEEL_Y0+0.0242), WHEEL_R+0.004], [-(WHEEL_Y0+0.0275), WHEEL_R+0.0012], [-((WHEEL_Y0+FLANGE_T)), WHEEL_R], [-(WHEEL_Y1-0.005), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [-(WHEEL_Y1), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [-(WHEEL_Y1), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), AXLE_R], [-(WHEEL_HUB_Y0), AXLE_R], [-(WHEEL_HUB_Y0), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2), WHEEL_RIM_IN]]], ["wheel_R_in_N_tread", "wheel_R_in_N_flange"]],
  ["axle_R_in", "bogie", "axle", "rev", [-(AXLE_IN), WHEEL_R, [[-(AXLE_HALF), 0], [-(AXLE_HALF), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_BODY_R], [0, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_R], [DISC_Y1+0.020, AXLE_R], [DISC_Y1+0.020, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_R], [WHEEL_Y1, AXLE_R], [WHEEL_Y1, AXLE_JOURNAL_R], [AXLE_HALF, AXLE_JOURNAL_R], [AXLE_HALF, 0]]], ["axle_R_in"]],
  ["axlebox_R_in_P", "bogie", "axlebox", "polyy", [AXLEBOX_Y0, AXLEBOX_Y1-AXLEBOX_CAP_L, [[-(AXLE_IN-AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_IN+AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_IN+AXLEBOX_L/2), WHEEL_R+0.013], [-(AXLE_IN+AXLEBOX_L/2-0.040), AXLEBOX_Z0], [-(AXLE_IN-AXLEBOX_L/2+0.040), AXLEBOX_Z0], [-(AXLE_IN-AXLEBOX_L/2), WHEEL_R+0.013]]], ["axlebox_R_in_P"]],
  ["axlebox_R_in_N", "bogie", "axlebox", "polyy", [-(AXLEBOX_Y1-AXLEBOX_CAP_L), -(AXLEBOX_Y0), [[-(AXLE_IN-AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_IN+AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_IN+AXLEBOX_L/2), WHEEL_R+0.013], [-(AXLE_IN+AXLEBOX_L/2-0.040), AXLEBOX_Z0], [-(AXLE_IN-AXLEBOX_L/2+0.040), AXLEBOX_Z0], [-(AXLE_IN-AXLEBOX_L/2), WHEEL_R+0.013]]], ["axlebox_R_in_N"]],
  ["axlecap_R_in_P", "bogie", "axlebox", "cyl", [-(AXLE_IN), WHEEL_R, AXLEBOX_CAP_R, AXLEBOX_Y1-AXLEBOX_CAP_L, AXLEBOX_Y1], ["axlebox_R_in_P"]],
  ["axlecap_R_in_N", "bogie", "axlebox", "cyl", [-(AXLE_IN), WHEEL_R, AXLEBOX_CAP_R, -(AXLEBOX_Y1), -(AXLEBOX_Y1-AXLEBOX_CAP_L)], ["axlebox_R_in_N"]],
  ["pspring_R_in_P_1", "bogie", "spring", "coil", [-(AXLE_IN-PSPR_L/4), (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_in_P"]],
  ["pspring_R_in_N_1", "bogie", "spring", "coil", [-(AXLE_IN-PSPR_L/4), -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_in_N"]],
  ["pspring_R_in_P_2", "bogie", "spring", "coil", [-(AXLE_IN+PSPR_L/4), (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_in_P"]],
  ["pspring_R_in_N_2", "bogie", "spring", "coil", [-(AXLE_IN+PSPR_L/4), -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_in_N"]],
  ["pdamp_R_in_P", "bogie", "damper", "ecz", [-(AXLE_IN+PDAMP_X), PDAMP_Y, PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_R_in_P"]],
  ["pdamp_R_in_N", "bogie", "damper", "ecz", [-(AXLE_IN+PDAMP_X), -(PDAMP_Y), PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_R_in_N"]],
  ["pdamprod_R_in_P", "bogie", "damper", "ecz", [-(AXLE_IN+PDAMP_X), PDAMP_Y, PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_R_in_P"]],
  ["pdamprod_R_in_N", "bogie", "damper", "ecz", [-(AXLE_IN+PDAMP_X), -(PDAMP_Y), PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_R_in_N"]],
  ["fd_R_in", "bogie", "fd", "rev", [-(AXLE_IN), WHEEL_R, [[-FD_HW, FD_BORE_R], [-FD_HW, FD_END_R], [-FD_HW+0.080, FD_END_R], [-FD_HW+0.110, FD_HL], [FD_HW-0.110, FD_HL], [FD_HW-0.080, FD_END_R], [FD_HW, FD_END_R], [FD_HW, FD_BORE_R]]], ["fd_R_in"]],
  ["fdstub_R_in_a", "bogie", "fd", "ecx", [-(AXLE_IN-FD_HL+FD_STUB_L), -(AXLE_IN-FD_HL), 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_R_in"]],
  ["fdstub_R_in_b", "bogie", "fd", "ecx", [-(AXLE_IN+FD_HL), -(AXLE_IN+FD_HL-FD_STUB_L), 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_R_in"]],
  ["disc_R_in_P", "bogie", "disc", "rev", [-(AXLE_IN), WHEEL_R, [[DISC_Y0, AXLE_R], [DISC_Y1, AXLE_R], [DISC_Y1, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_RING_R], [DISC_Y1, DISC_RING_R], [DISC_Y1, DISC_R], [DISC_Y0, DISC_R], [DISC_Y0, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_HUB_R], [DISC_Y0, DISC_HUB_R]]], ["disc_R_in_P"]],
  ["disc_R_in_N", "bogie", "disc", "rev", [-(AXLE_IN), WHEEL_R, [[-(DISC_Y0), AXLE_R], [-(DISC_Y1), AXLE_R], [-(DISC_Y1), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_RING_R], [-(DISC_Y1), DISC_RING_R], [-(DISC_Y1), DISC_R], [-(DISC_Y0), DISC_R], [-(DISC_Y0), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_HUB_R], [-(DISC_Y0), DISC_HUB_R]]], ["disc_R_in_N"]],
  ["calliper_R_in_P", "bogie", "calliper", "polyx", [-(AXLE_IN+CAL_HL), -(AXLE_IN-CAL_HL), [[CAL_Y0, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z0], [CAL_Y1, CAL_Z0], [CAL_Y1, CAL_Z1], [CAL_Y0, CAL_Z1]]], ["calliper_R_in_P"]],
  ["calliper_R_in_N", "bogie", "calliper", "polyx", [-(AXLE_IN+CAL_HL), -(AXLE_IN-CAL_HL), [[-(CAL_Y0), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z0], [-(CAL_Y1), CAL_Z0], [-(CAL_Y1), CAL_Z1], [-(CAL_Y0), CAL_Z1]]], ["calliper_R_in_N"]],
  ["wheel_R_out_P", "bogie", "wheel", "rev", [-(AXLE_OUT), WHEEL_R, [[WHEEL_Y0, WHEEL_RIM_IN], [WHEEL_Y0, FLANGE_R-0.007], [WHEEL_Y0+0.006, FLANGE_R], [WHEEL_Y0+0.014, FLANGE_R], [WHEEL_Y0+0.0242, WHEEL_R+0.004], [WHEEL_Y0+0.0275, WHEEL_R+0.0012], [(WHEEL_Y0+FLANGE_T), WHEEL_R], [WHEEL_Y1-0.005, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [WHEEL_Y1, WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [WHEEL_Y1, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2, WHEEL_RIM_IN], [(WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2, WHEEL_HUB_R], [WHEEL_HUB_Y1, WHEEL_HUB_R], [WHEEL_HUB_Y1, AXLE_R], [WHEEL_HUB_Y0, AXLE_R], [WHEEL_HUB_Y0, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2, WHEEL_HUB_R], [(WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2, WHEEL_RIM_IN]]], ["wheel_R_out_P_tread", "wheel_R_out_P_flange"]],
  ["wheel_R_out_N", "bogie", "wheel", "rev", [-(AXLE_OUT), WHEEL_R, [[-(WHEEL_Y0), WHEEL_RIM_IN], [-(WHEEL_Y0), FLANGE_R-0.007], [-(WHEEL_Y0+0.006), FLANGE_R], [-(WHEEL_Y0+0.014), FLANGE_R], [-(WHEEL_Y0+0.0242), WHEEL_R+0.004], [-(WHEEL_Y0+0.0275), WHEEL_R+0.0012], [-((WHEEL_Y0+FLANGE_T)), WHEEL_R], [-(WHEEL_Y1-0.005), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-0.005-(WHEEL_Y0+FLANGE_T))], [-(WHEEL_Y1), WHEEL_R-TREAD_TAPER*(WHEEL_Y1-(WHEEL_Y0+FLANGE_T))-0.005], [-(WHEEL_Y1), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_T/2), WHEEL_RIM_IN], [-((WHEEL_Y0+WHEEL_Y1)/2+WHEEL_WEB_TH/2), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), WHEEL_HUB_R], [-(WHEEL_HUB_Y1), AXLE_R], [-(WHEEL_HUB_Y0), AXLE_R], [-(WHEEL_HUB_Y0), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_TH/2), WHEEL_HUB_R], [-((WHEEL_Y0+WHEEL_Y1)/2-WHEEL_WEB_T/2), WHEEL_RIM_IN]]], ["wheel_R_out_N_tread", "wheel_R_out_N_flange"]],
  ["axle_R_out", "bogie", "axle", "rev", [-(AXLE_OUT), WHEEL_R, [[-(AXLE_HALF), 0], [-(AXLE_HALF), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_JOURNAL_R], [-(WHEEL_Y1), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_R], [-(WHEEL_Y0-0.040), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_BODY_R], [-(DISC_Y1+0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_R], [-(DISC_Y0-0.020), AXLE_BODY_R], [0, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_BODY_R], [DISC_Y0-0.020, AXLE_R], [DISC_Y1+0.020, AXLE_R], [DISC_Y1+0.020, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_BODY_R], [WHEEL_Y0-0.040, AXLE_R], [WHEEL_Y1, AXLE_R], [WHEEL_Y1, AXLE_JOURNAL_R], [AXLE_HALF, AXLE_JOURNAL_R], [AXLE_HALF, 0]]], ["axle_R_out"]],
  ["axlebox_R_out_P", "bogie", "axlebox", "polyy", [AXLEBOX_Y0, AXLEBOX_Y1-AXLEBOX_CAP_L, [[-(AXLE_OUT-AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_OUT+AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_OUT+AXLEBOX_L/2), WHEEL_R+0.013], [-(AXLE_OUT+AXLEBOX_L/2-0.040), AXLEBOX_Z0], [-(AXLE_OUT-AXLEBOX_L/2+0.040), AXLEBOX_Z0], [-(AXLE_OUT-AXLEBOX_L/2), WHEEL_R+0.013]]], ["axlebox_R_out_P"]],
  ["axlebox_R_out_N", "bogie", "axlebox", "polyy", [-(AXLEBOX_Y1-AXLEBOX_CAP_L), -(AXLEBOX_Y0), [[-(AXLE_OUT-AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_OUT+AXLEBOX_L/2), AXLEBOX_Z1], [-(AXLE_OUT+AXLEBOX_L/2), WHEEL_R+0.013], [-(AXLE_OUT+AXLEBOX_L/2-0.040), AXLEBOX_Z0], [-(AXLE_OUT-AXLEBOX_L/2+0.040), AXLEBOX_Z0], [-(AXLE_OUT-AXLEBOX_L/2), WHEEL_R+0.013]]], ["axlebox_R_out_N"]],
  ["axlecap_R_out_P", "bogie", "axlebox", "cyl", [-(AXLE_OUT), WHEEL_R, AXLEBOX_CAP_R, AXLEBOX_Y1-AXLEBOX_CAP_L, AXLEBOX_Y1], ["axlebox_R_out_P"]],
  ["axlecap_R_out_N", "bogie", "axlebox", "cyl", [-(AXLE_OUT), WHEEL_R, AXLEBOX_CAP_R, -(AXLEBOX_Y1), -(AXLEBOX_Y1-AXLEBOX_CAP_L)], ["axlebox_R_out_N"]],
  ["pspring_R_out_P_1", "bogie", "spring", "coil", [-(AXLE_OUT-PSPR_L/4), (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_out_P"]],
  ["pspring_R_out_N_1", "bogie", "spring", "coil", [-(AXLE_OUT-PSPR_L/4), -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_out_N"]],
  ["pspring_R_out_P_2", "bogie", "spring", "coil", [-(AXLE_OUT+PSPR_L/4), (PSPR_Y0+PSPR_Y1)/2, (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_out_P"]],
  ["pspring_R_out_N_2", "bogie", "spring", "coil", [-(AXLE_OUT+PSPR_L/4), -((PSPR_Y0+PSPR_Y1)/2), (PSPR_Y1-PSPR_Y0)/2-PSPR_RW, PSPR_RW, AXLEBOX_Z1, PSPR_Z1, PSPR_TURNS], ["pspring_R_out_N"]],
  ["pdamp_R_out_P", "bogie", "damper", "ecz", [-(AXLE_OUT-PDAMP_X), PDAMP_Y, PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_R_out_P"]],
  ["pdamp_R_out_N", "bogie", "damper", "ecz", [-(AXLE_OUT-PDAMP_X), -(PDAMP_Y), PDAMP_R, PDAMP_Z0, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0)], ["pdamp_R_out_N"]],
  ["pdamprod_R_out_P", "bogie", "damper", "ecz", [-(AXLE_OUT-PDAMP_X), PDAMP_Y, PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_R_out_P"]],
  ["pdamprod_R_out_N", "bogie", "damper", "ecz", [-(AXLE_OUT-PDAMP_X), -(PDAMP_Y), PDAMP_ROD_R, PDAMP_Z0+0.6*(PSPR_Z1-PDAMP_Z0), PSPR_Z1], ["pdamp_R_out_N"]],
  ["fd_R_out", "bogie", "fd", "rev", [-(AXLE_OUT), WHEEL_R, [[-FD_HW, FD_BORE_R], [-FD_HW, FD_END_R], [-FD_HW+0.080, FD_END_R], [-FD_HW+0.110, FD_HL], [FD_HW-0.110, FD_HL], [FD_HW-0.080, FD_END_R], [FD_HW, FD_END_R], [FD_HW, FD_BORE_R]]], ["fd_R_out"]],
  ["fdstub_R_out_a", "bogie", "fd", "ecx", [-(AXLE_OUT-FD_HL+FD_STUB_L), -(AXLE_OUT-FD_HL), 0, WHEEL_R, FD_STUB_R, FD_STUB_R], ["fd_R_out"]],
  ["disc_R_out_P", "bogie", "disc", "rev", [-(AXLE_OUT), WHEEL_R, [[DISC_Y0, AXLE_R], [DISC_Y1, AXLE_R], [DISC_Y1, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_HUB_R], [DISC_Y1-DISC_WEB, DISC_RING_R], [DISC_Y1, DISC_RING_R], [DISC_Y1, DISC_R], [DISC_Y0, DISC_R], [DISC_Y0, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_RING_R], [DISC_Y0+DISC_WEB, DISC_HUB_R], [DISC_Y0, DISC_HUB_R]]], ["disc_R_out_P"]],
  ["disc_R_out_N", "bogie", "disc", "rev", [-(AXLE_OUT), WHEEL_R, [[-(DISC_Y0), AXLE_R], [-(DISC_Y1), AXLE_R], [-(DISC_Y1), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_HUB_R], [-(DISC_Y1-DISC_WEB), DISC_RING_R], [-(DISC_Y1), DISC_RING_R], [-(DISC_Y1), DISC_R], [-(DISC_Y0), DISC_R], [-(DISC_Y0), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_RING_R], [-(DISC_Y0+DISC_WEB), DISC_HUB_R], [-(DISC_Y0), DISC_HUB_R]]], ["disc_R_out_N"]],
  ["calliper_R_out_P", "bogie", "calliper", "polyx", [-(AXLE_OUT+CAL_HL), -(AXLE_OUT-CAL_HL), [[CAL_Y0, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z0], [DISC_Y0-CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z1-0.020], [DISC_Y1+CAL_SLOT, CAL_Z0], [CAL_Y1, CAL_Z0], [CAL_Y1, CAL_Z1], [CAL_Y0, CAL_Z1]]], ["calliper_R_out_P"]],
  ["calliper_R_out_N", "bogie", "calliper", "polyx", [-(AXLE_OUT+CAL_HL), -(AXLE_OUT-CAL_HL), [[-(CAL_Y0), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z0], [-(DISC_Y0-CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z1-0.020], [-(DISC_Y1+CAL_SLOT), CAL_Z0], [-(CAL_Y1), CAL_Z0], [-(CAL_Y1), CAL_Z1], [-(CAL_Y0), CAL_Z1]]], ["calliper_R_out_N"]],
  ["sframe_R_P", "bogie", "frame", "polyy", [SFRAME_Y0, SFRAME_Y1, [[-(BOGIE_X-SFRAME_HL), SFRAME_Z0], [-(BOGIE_X+SFRAME_HL), SFRAME_Z0], [-(BOGIE_X+SFRAME_HL), SFRAME_Z0+0.060], [-(BOGIE_X+1.250), SFRAME_Z0+0.100], [-(BOGIE_X+0.750), SFRAME_Z0+0.100], [-(BOGIE_X+0.450), SFRAME_Z1], [-(BOGIE_X-0.450), SFRAME_Z1], [-(BOGIE_X-0.750), SFRAME_Z0+0.100], [-(BOGIE_X-1.250), SFRAME_Z0+0.100], [-(BOGIE_X-SFRAME_HL), SFRAME_Z0+0.060]]], ["sframe_R_P"]],
  ["sframe_R_N", "bogie", "frame", "polyy", [-(SFRAME_Y1), -(SFRAME_Y0), [[-(BOGIE_X-SFRAME_HL), SFRAME_Z0], [-(BOGIE_X+SFRAME_HL), SFRAME_Z0], [-(BOGIE_X+SFRAME_HL), SFRAME_Z0+0.060], [-(BOGIE_X+1.250), SFRAME_Z0+0.100], [-(BOGIE_X+0.750), SFRAME_Z0+0.100], [-(BOGIE_X+0.450), SFRAME_Z1], [-(BOGIE_X-0.450), SFRAME_Z1], [-(BOGIE_X-0.750), SFRAME_Z0+0.100], [-(BOGIE_X-1.250), SFRAME_Z0+0.100], [-(BOGIE_X-SFRAME_HL), SFRAME_Z0+0.060]]], ["sframe_R_N"]],
  ["bolster_R", "bogie", "frame", "polyy", [-BOLSTER_Y, BOLSTER_Y, [[-(BOGIE_X-BOLSTER_HL+BOLSTER_CH), BOLSTER_Z0], [-(BOGIE_X+BOLSTER_HL-BOLSTER_CH), BOLSTER_Z0], [-(BOGIE_X+BOLSTER_HL), BOLSTER_Z0+BOLSTER_CH], [-(BOGIE_X+BOLSTER_HL), BOLSTER_Z1-BOLSTER_CH], [-(BOGIE_X+BOLSTER_HL-BOLSTER_CH), BOLSTER_Z1], [-(BOGIE_X-BOLSTER_HL+BOLSTER_CH), BOLSTER_Z1], [-(BOGIE_X-BOLSTER_HL), BOLSTER_Z1-BOLSTER_CH], [-(BOGIE_X-BOLSTER_HL), BOLSTER_Z0+BOLSTER_CH]]], ["bolster_R"]],
  ["sec_R_1_P", "bogie", "spring", "coil", [-(BOGIE_X+SSPR_DX), (SSPR_Y0+SSPR_Y1)/2, (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_R_1_P"]],
  ["sec_R_1_N", "bogie", "spring", "coil", [-(BOGIE_X+SSPR_DX), -((SSPR_Y0+SSPR_Y1)/2), (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_R_1_N"]],
  ["sec_R_2_P", "bogie", "spring", "coil", [-(BOGIE_X-SSPR_DX), (SSPR_Y0+SSPR_Y1)/2, (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_R_2_P"]],
  ["sec_R_2_N", "bogie", "spring", "coil", [-(BOGIE_X-SSPR_DX), -((SSPR_Y0+SSPR_Y1)/2), (SSPR_Y1-SSPR_Y0)/2-SSPR_RW, SSPR_RW, SSPR_Z0, SSPR_Z1, SSPR_TURNS], ["sec_R_2_N"]],
  ["yawdamp_R_P", "bogie", "yawdamp", "ecx", [-(BOGIE_X-YDAMP_EYE_R), -(BOGIE_X-YDAMP_COVER_L), YDAMP_Y, YDAMP_Z, YDAMP_R, YDAMP_R], ["yawdamp_R_P"]],
  ["yawdamp_R_N", "bogie", "yawdamp", "ecx", [-(BOGIE_X-YDAMP_EYE_R), -(BOGIE_X-YDAMP_COVER_L), -(YDAMP_Y), YDAMP_Z, YDAMP_R, YDAMP_R], ["yawdamp_R_N"]],
  ["yawrod_R_P", "bogie", "yawdamp", "ecx", [-(BOGIE_X-YDAMP_COVER_L), -(BOGIE_X-YDAMP_EYE+YDAMP_EYE_R), YDAMP_Y, YDAMP_Z, YDAMP_ROD_R, YDAMP_ROD_R], ["yawdamp_R_P"]],
  ["yawrod_R_N", "bogie", "yawdamp", "ecx", [-(BOGIE_X-YDAMP_COVER_L), -(BOGIE_X-YDAMP_EYE+YDAMP_EYE_R), -(YDAMP_Y), YDAMP_Z, YDAMP_ROD_R, YDAMP_ROD_R], ["yawdamp_R_N"]],
  ["yaweye_R_near_P", "bogie", "yawdamp", "cyl", [-(BOGIE_X), YDAMP_Z, YDAMP_EYE_R, YDAMP_Y-YDAMP_EYE_HW, YDAMP_Y+YDAMP_EYE_HW], ["yawdamp_R_P"]],
  ["yaweye_R_near_N", "bogie", "yawdamp", "cyl", [-(BOGIE_X), YDAMP_Z, YDAMP_EYE_R, -(YDAMP_Y+YDAMP_EYE_HW), -(YDAMP_Y-YDAMP_EYE_HW)], ["yawdamp_R_N"]],
  ["yaweye_R_far_P", "bogie", "yawdamp", "cyl", [-(BOGIE_X-YDAMP_EYE), YDAMP_Z, YDAMP_EYE_R, YDAMP_Y-YDAMP_EYE_HW, YDAMP_Y+YDAMP_EYE_HW], ["yawdamp_R_P"]],
  ["yaweye_R_far_N", "bogie", "yawdamp", "cyl", [-(BOGIE_X-YDAMP_EYE), YDAMP_Z, YDAMP_EYE_R, -(YDAMP_Y+YDAMP_EYE_HW), -(YDAMP_Y-YDAMP_EYE_HW)], ["yawdamp_R_N"]],
  ["shaft_F1", "driveline", "shaft", "ecx", [GBOX_CX+GBOX_L/2, AXLE_IN-FD_HL, 0, WHEEL_R, SHAFT_R, SHAFT_R], ["shaft_F1"]],
  ["shaft_R1", "driveline", "shaft", "ecx", [-(AXLE_IN-FD_HL), GBOX_CX-GBOX_L/2, 0, WHEEL_R, SHAFT_R, SHAFT_R], ["shaft_R1"]],
  ["shaft_F2", "driveline", "shaft", "ecx", [AXLE_IN+FD_HL, AXLE_OUT-FD_HL, 0, WHEEL_R, SHAFT_R, SHAFT_R], ["shaft_F2"]],
  ["shaft_R2", "driveline", "shaft", "ecx", [-(AXLE_OUT-FD_HL), -(AXLE_IN+FD_HL), 0, WHEEL_R, SHAFT_R, SHAFT_R], ["shaft_R2"]],
  ["buf_F_P_casing", "buffers", "buf", "ecx", [HALF_L, HALF_L+BUF_CASING_L, BUF_Y, BUF_Z, BUF_CASING_HW, BUF_CASING_HZ], ["buf_F_P_casing"]],
  ["buf_F_P_ram", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L, HALF_L+BUF_CASING_L+BUF_RAM_L, BUF_Y, BUF_Z, BUF_RAM_HW, BUF_RAM_HZ], ["buf_F_P_ram"]],
  ["buf_F_P_head", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L+BUF_RAM_L, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE, BUF_Y, BUF_Z, BUF_HEAD_HW, BUF_HEAD_HZ], ["buf_F_P_head"]],
  ["buf_F_P_face", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L, BUF_Y, BUF_Z, BUF_HEAD_HW*BUF_FACE_K, BUF_HEAD_HZ*BUF_FACE_K], ["buf_F_P_head"]],
  ["buf_F_N_casing", "buffers", "buf", "ecx", [HALF_L, HALF_L+BUF_CASING_L, -BUF_Y, BUF_Z, BUF_CASING_HW, BUF_CASING_HZ], ["buf_F_N_casing"]],
  ["buf_F_N_ram", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L, HALF_L+BUF_CASING_L+BUF_RAM_L, -BUF_Y, BUF_Z, BUF_RAM_HW, BUF_RAM_HZ], ["buf_F_N_ram"]],
  ["buf_F_N_head", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L+BUF_RAM_L, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE, -BUF_Y, BUF_Z, BUF_HEAD_HW, BUF_HEAD_HZ], ["buf_F_N_head"]],
  ["buf_F_N_face", "buffers", "buf", "ecx", [HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE, HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L, -BUF_Y, BUF_Z, BUF_HEAD_HW*BUF_FACE_K, BUF_HEAD_HZ*BUF_FACE_K], ["buf_F_N_head"]],
  ["coupler_F", "buffers", "coupler", "polyy", [-(COUPLER_HW-0.020), COUPLER_HW-0.020, [[HALF_L+0, COUPLER_ZC+(-0.030)], [HALF_L+0.280, COUPLER_ZC+(-0.030)], [HALF_L+0.300, COUPLER_ZC+(-0.060)], [HALF_L+COUPLER_L, COUPLER_ZC+(-0.060)], [HALF_L+COUPLER_L, COUPLER_ZC+(0.060)], [HALF_L+COUPLER_L-0.040, COUPLER_ZC+(0.060)], [HALF_L+COUPLER_L-0.040, COUPLER_ZC+(0.000)], [HALF_L+COUPLER_L-0.090, COUPLER_ZC+(0.000)], [HALF_L+COUPLER_L-0.090, COUPLER_ZC+(0.030)], [HALF_L+0, COUPLER_ZC+(0.030)]]], ["coupler_F"]],
  ["buf_R_P_casing", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L), -(HALF_L), BUF_Y, BUF_Z, BUF_CASING_HW, BUF_CASING_HZ], ["buf_R_P_casing"]],
  ["buf_R_P_ram", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L), -(HALF_L+BUF_CASING_L), BUF_Y, BUF_Z, BUF_RAM_HW, BUF_RAM_HZ], ["buf_R_P_ram"]],
  ["buf_R_P_head", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE), -(HALF_L+BUF_CASING_L+BUF_RAM_L), BUF_Y, BUF_Z, BUF_HEAD_HW, BUF_HEAD_HZ], ["buf_R_P_head"]],
  ["buf_R_P_face", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L), -(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE), BUF_Y, BUF_Z, BUF_HEAD_HW*BUF_FACE_K, BUF_HEAD_HZ*BUF_FACE_K], ["buf_R_P_head"]],
  ["buf_R_N_casing", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L), -(HALF_L), -BUF_Y, BUF_Z, BUF_CASING_HW, BUF_CASING_HZ], ["buf_R_N_casing"]],
  ["buf_R_N_ram", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L), -(HALF_L+BUF_CASING_L), -BUF_Y, BUF_Z, BUF_RAM_HW, BUF_RAM_HZ], ["buf_R_N_ram"]],
  ["buf_R_N_head", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE), -(HALF_L+BUF_CASING_L+BUF_RAM_L), -BUF_Y, BUF_Z, BUF_HEAD_HW, BUF_HEAD_HZ], ["buf_R_N_head"]],
  ["buf_R_N_face", "buffers", "buf", "ecx", [-(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_L), -(HALF_L+BUF_CASING_L+BUF_RAM_L+BUF_HEAD_PLATE), -BUF_Y, BUF_Z, BUF_HEAD_HW*BUF_FACE_K, BUF_HEAD_HZ*BUF_FACE_K], ["buf_R_N_head"]],
  ["coupler_R", "buffers", "coupler", "polyy", [-(COUPLER_HW-0.020), COUPLER_HW-0.020, [[-(HALF_L+0), COUPLER_ZC+(-0.030)], [-(HALF_L+0.280), COUPLER_ZC+(-0.030)], [-(HALF_L+0.300), COUPLER_ZC+(-0.060)], [-(HALF_L+COUPLER_L), COUPLER_ZC+(-0.060)], [-(HALF_L+COUPLER_L), COUPLER_ZC+(0.060)], [-(HALF_L+COUPLER_L-0.040), COUPLER_ZC+(0.060)], [-(HALF_L+COUPLER_L-0.040), COUPLER_ZC+(0.000)], [-(HALF_L+COUPLER_L-0.090), COUPLER_ZC+(0.000)], [-(HALF_L+COUPLER_L-0.090), COUPLER_ZC+(0.030)], [-(HALF_L+0), COUPLER_ZC+(0.030)]]], ["coupler_R"]],
  ["deck_F", "chassis", "deck", "polyz", [KEEP_Z, DECK_Z1, [[DECK_X0, min(DECK_HW,half_w(DECK_X0)-DECK_EDGE)], [X_NOSE_TAPER, min(DECK_HW,half_w(X_NOSE_TAPER)-DECK_EDGE)], [X_NOSE_CH, min(DECK_HW,half_w(X_NOSE_CH)-DECK_EDGE)], [HALF_L-HS_T, min(DECK_HW,half_w(HALF_L-HS_T)-DECK_EDGE)], [HALF_L-HS_T, -(min(DECK_HW,half_w(HALF_L-HS_T)-DECK_EDGE))], [X_NOSE_CH, -(min(DECK_HW,half_w(X_NOSE_CH)-DECK_EDGE))], [X_NOSE_TAPER, -(min(DECK_HW,half_w(X_NOSE_TAPER)-DECK_EDGE))], [DECK_X0, -(min(DECK_HW,half_w(DECK_X0)-DECK_EDGE))]]], ["deck_F"]],
  ["deck_R", "chassis", "deck", "polyz", [KEEP_Z, DECK_Z1, [[-(HALF_L-HS_T), min(DECK_HW,half_w(-(HALF_L-HS_T))-DECK_EDGE)], [X_TAIL_CH, min(DECK_HW,half_w(X_TAIL_CH)-DECK_EDGE)], [X_TAIL_TAPER, min(DECK_HW,half_w(X_TAIL_TAPER)-DECK_EDGE)], [-(DECK_X0), min(DECK_HW,half_w(-(DECK_X0))-DECK_EDGE)], [-(DECK_X0), -(min(DECK_HW,half_w(-(DECK_X0))-DECK_EDGE))], [X_TAIL_TAPER, -(min(DECK_HW,half_w(X_TAIL_TAPER)-DECK_EDGE))], [X_TAIL_CH, -(min(DECK_HW,half_w(X_TAIL_CH)-DECK_EDGE))], [-(HALF_L-HS_T), -(min(DECK_HW,half_w(-(HALF_L-HS_T))-DECK_EDGE))]]], ["deck_R"]],
  ["casing_floor_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, CLR/2, BOIL_W/2, BOIL_CZ-BOIL_H/2, BOIL_CZ-BOIL_H/2+BOIL_INS], ["boiler_P"]],
  ["casing_floor_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, -(BOIL_W/2), -(CLR/2), BOIL_CZ-BOIL_H/2, BOIL_CZ-BOIL_H/2+BOIL_INS], ["boiler_N"]],
  ["casing_roof_mid_in_P", "equip", "casing", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, CLR/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_mid_in_N", "equip", "casing", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["casing_roof_mid_out_P", "equip", "casing", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_mid_out_N", "equip", "casing", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX+OUTLET_L/2, -(BOIL_W/2), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["casing_side_in_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, CLR/2, CLR/2+BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["casing_side_in_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, -(CLR/2+BOIL_INS), -(CLR/2), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_side_out_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, BOIL_W/2-BOIL_INS, BOIL_W/2, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["casing_side_out_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX+BOIL_L/2, -(BOIL_W/2), -(BOIL_W/2-BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_end_R_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX-BOIL_L/2+BOIL_INS, CLR/2+BOIL_INS, BOIL_W/2-BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["casing_end_R_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2, BOIL_CX-BOIL_L/2+BOIL_INS, -(BOIL_W/2-BOIL_INS), -(CLR/2+BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_end_F_P", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-BOIL_INS, BOIL_CX+BOIL_L/2, CLR/2+BOIL_INS, BOIL_W/2-BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["casing_end_F_N", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-BOIL_INS, BOIL_CX+BOIL_L/2, -(BOIL_W/2-BOIL_INS), -(CLR/2+BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["burner_R_end_P", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_R_end_N", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["burner_R_floor_P", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D], ["boiler_P"]],
  ["burner_R_floor_N", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D], ["boiler_N"]],
  ["burner_R_in_P", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+BOIL_INS, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_R_in_N", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), -(CLR/2+BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_roof_R_edge_in_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_R_edge_in_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["burner_R_out_P", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_W/2-BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_R_out_N", "equip", "burner", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(BOIL_W/2-BOIL_INS), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_roof_R_edge_out_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_R_edge_out_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(BOIL_W/2), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["relpanel_R_P", "equip", "relpanel", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["relpanel_R_N", "equip", "relpanel", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["relhatch_R_P", "equip", "relhatch", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, ROOF_FULL_Z-SHELL_T, ROOF_FULL_Z], ["relief_R_P"]],
  ["relhatch_R_N", "equip", "relhatch", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), ROOF_FULL_Z-SHELL_T, ROOF_FULL_Z], ["relief_R_N"]],
  ["casing_roof_R_cap_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(0), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), CLR/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_R_cap_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(0), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D), -(BOIL_W/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["casing_roof_R_bank_P", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), BOIL_CX-BOIL_L/2+(BOIL_L/2-OUTLET_L/2), CLR/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_R_bank_N", "equip", "casing", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), BOIL_CX-BOIL_L/2+(BOIL_L/2-OUTLET_L/2), -(BOIL_W/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["coilev_front_R_P", "equip", "coilev", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilev_front_R_N", "equip", "coilev", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coilsh_R_P", "equip", "coilsh", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilsh_R_N", "equip", "coilsh", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coilev_R_P", "equip", "coilev", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilev_R_N", "equip", "coilev", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coileco_R_P", "equip", "coileco", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25+BANK_L-0.362), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coileco_R_N", "equip", "coileco", "box", [BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), BOIL_CX-BOIL_L/2+(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25+BANK_L-0.362), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["burner_F_end_P", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), BOIL_CX+BOIL_L/2-(BOIL_INS), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_F_end_N", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), BOIL_CX+BOIL_L/2-(BOIL_INS), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["burner_F_floor_P", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D], ["boiler_P"]],
  ["burner_F_floor_N", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D], ["boiler_N"]],
  ["burner_F_in_P", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+BOIL_INS, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_F_in_N", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), -(CLR/2+BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_roof_F_edge_in_P", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_F_edge_in_N", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["burner_F_out_P", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_W/2-BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["burner_F_out_N", "equip", "burner", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(BOIL_W/2-BOIL_INS), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), BOIL_CZ-BOIL_H/2+BOIL_INS+BURN_D, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["casing_roof_F_edge_out_P", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_F_edge_out_N", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(BOIL_W/2), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["relpanel_F_P", "equip", "relpanel", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["relpanel_F_N", "equip", "relpanel", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["relhatch_F_P", "equip", "relhatch", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, ROOF_FULL_Z-SHELL_T, ROOF_FULL_Z], ["relief_F_P"]],
  ["relhatch_F_N", "equip", "relhatch", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), ROOF_FULL_Z-SHELL_T, ROOF_FULL_Z], ["relief_F_N"]],
  ["casing_roof_F_cap_P", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), BOIL_CX+BOIL_L/2-(0), CLR/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_F_cap_N", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D), BOIL_CX+BOIL_L/2-(0), -(BOIL_W/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["casing_roof_F_bank_P", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_L/2-OUTLET_L/2), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), CLR/2, BOIL_W/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["casing_roof_F_bank_N", "equip", "casing", "box", [BOIL_CX+BOIL_L/2-(BOIL_L/2-OUTLET_L/2), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), -(BOIL_W/2), -(CLR/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["coilev_front_F_P", "equip", "coilev", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilev_front_F_N", "equip", "coilev", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coilsh_F_P", "equip", "coilsh", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilsh_F_N", "equip", "coilsh", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coilev_F_P", "equip", "coilev", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coilev_F_N", "equip", "coilev", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["coileco_F_P", "equip", "coileco", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25+BANK_L-0.362), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_P"]],
  ["coileco_F_N", "equip", "coileco", "box", [BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25+BANK_L-0.362), BOIL_CX+BOIL_L/2-(BOIL_INS+BURN_D+FLAME_L+0.032+0.08+0.25), -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ-FACE_H/2, BOIL_CZ+FACE_H/2], ["boiler_N"]],
  ["divider_P", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, CLR/2+BOIL_INS, BOIL_W/2-BOIL_INS, BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_P"]],
  ["divider_N", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, -(BOIL_W/2-BOIL_INS), -(CLR/2+BOIL_INS), BOIL_CZ-BOIL_H/2+BOIL_INS, BOIL_CZ+BOIL_H/2-BOIL_INS], ["boiler_N"]],
  ["divider_top_P", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_P"]],
  ["divider_top_N", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2-BOIL_INS, BOIL_CZ+BOIL_H/2], ["boiler_N"]],
  ["divider_flue_P", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_P"]],
  ["divider_flue_N", "equip", "divider", "box", [BOIL_CX-DIV_T/2, BOIL_CX+DIV_T/2, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_N"]],
  ["flue_aft_P", "equip", "flue", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX-DIV_T/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_P"]],
  ["flue_aft_N", "equip", "flue", "box", [BOIL_CX-OUTLET_L/2, BOIL_CX-DIV_T/2, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_N"]],
  ["flue_fore_P", "equip", "flue", "box", [BOIL_CX+DIV_T/2, BOIL_CX+OUTLET_L/2, CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2, CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2, BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_P"]],
  ["flue_fore_N", "equip", "flue", "box", [BOIL_CX+DIV_T/2, BOIL_CX+OUTLET_L/2, -(CLR/2+(BOIL_W/2-CLR/2+FACE_W)/2), -(CLR/2+(BOIL_W/2-CLR/2-FACE_W)/2), BOIL_CZ+BOIL_H/2, ROOF_FULL_Z], ["flue_N"]],
  ["fan_P", "equip", "fan", "cyl", [(FAN_X0+FAN_X1)/2, (FAN_Z0+FAN_Z1)/2, (FAN_Z1-FAN_Z0)/2, FAN_Y0, FAN_Y1], ["fan_P"]],
  ["fan_N", "equip", "fan", "cyl", [(FAN_X0+FAN_X1)/2, (FAN_Z0+FAN_Z1)/2, (FAN_Z1-FAN_Z0)/2, -(FAN_Y1), -(FAN_Y0)], ["fan_N"]],
  ["hoop_bar_a_P", "equip", "hoop", "polyy", [HOOP_Y0, HOOP_Y1, [[HOOP_X0+HOOP_T, 1.99], [HALO_X1, 1.99], [HALO_X1, 2.05], [2.62, 2.05], [HOOP_X0+HOOP_T, 2.04]]], ["hoop_halo_a_P"]],
  ["hoop_bar_a_N", "equip", "hoop", "polyy", [-(HOOP_Y1), -(HOOP_Y0), [[HOOP_X0+HOOP_T, 1.99], [HALO_X1, 1.99], [HALO_X1, 2.05], [2.62, 2.05], [HOOP_X0+HOOP_T, 2.04]]], ["hoop_halo_a_N"]],
  ["hoop_barmid_a", "equip", "hoop", "polyy", [-HALO_HW, HALO_HW, [[HOOP_X0+HOOP_T, 1.99], [HALO_X1, 1.99], [HALO_X1, 2.05], [2.62, 2.05], [HOOP_X0+HOOP_T, 2.04]]], ["hoop_halomid_a"]],
  ["hoop_bar_b_P", "equip", "hoop", "polyy", [HOOP_Y0, HOOP_Y1, [[HALO_X1, 1.99], [HALO_X2, 1.79], [HALO_X2, 1.85], [HALO_X1, 2.05]]], ["hoop_halo_b_P"]],
  ["hoop_bar_b_N", "equip", "hoop", "polyy", [-(HOOP_Y1), -(HOOP_Y0), [[HALO_X1, 1.99], [HALO_X2, 1.79], [HALO_X2, 1.85], [HALO_X1, 2.05]]], ["hoop_halo_b_N"]],
  ["hoop_barmid_b", "equip", "hoop", "polyy", [-HALO_HW, HALO_HW, [[HALO_X1, 1.99], [HALO_X2, 1.79], [HALO_X2, 1.85], [HALO_X1, 2.05]]], ["hoop_halomid_b"]],
  ["hoop_bar_c_P", "equip", "hoop", "polyy", [HOOP_Y0, HOOP_Y1, [[HALO_X2, 1.79], [HOOPF_X0, 1.61], [HOOPF_X0, 1.67], [HALO_X2, 1.85]]], ["hoop_halo_c_P"]],
  ["hoop_bar_c_N", "equip", "hoop", "polyy", [-(HOOP_Y1), -(HOOP_Y0), [[HALO_X2, 1.79], [HOOPF_X0, 1.61], [HOOPF_X0, 1.67], [HALO_X2, 1.85]]], ["hoop_halo_c_N"]],
  ["hoop_barmid_c", "equip", "hoop", "polyy", [-HALO_HW, HALO_HW, [[HALO_X2, 1.79], [HOOPF_X0, 1.61], [HOOPF_X0, 1.67], [HALO_X2, 1.85]]], ["hoop_halomid_c"]],
  ["turbine_case", "equip", "turbine", "ecx", [TURB_CX-0.30, TURB_CX+0.30, 0, TURB_CZ, 0.22, 0.22], ["turbine"]],
  ["burst_ring", "equip", "burst", "ecx", [TURB_CX-0.09, TURB_CX+0.09, 0, TURB_CZ, TURB_H/2, TURB_H/2], ["turbine"]],
  ["shaft_turbine", "equip", "tshaft", "ecx", [TURB_CX-TURB_L/2, TURB_CX+TURB_L/2, 0, TURB_CZ, 0.05, 0.05], ["turbine"]],
  ["tank_main_P", "equip", "tank", "box", [TANK_X0+TANK_RELIEF_D, TANK_X1, TUNNEL_W/2, TUNNEL_W/2+TANK_UNIT_W, TANK_Z0, TANK_Z1], ["tank_P"]],
  ["tank_main_N", "equip", "tank", "box", [TANK_X0+TANK_RELIEF_D, TANK_X1, -(TUNNEL_W/2+TANK_UNIT_W), -(TUNNEL_W/2), TANK_Z0, TANK_Z1], ["tank_N"]],
  ["tank_face_in_P", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, TUNNEL_W/2, (WHEEL_Y0-CLR), TANK_Z0, TANK_Z1], ["tank_P"]],
  ["tank_face_in_N", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, -((WHEEL_Y0-CLR)), -(TUNNEL_W/2), TANK_Z0, TANK_Z1], ["tank_N"]],
  ["tank_face_out_P", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, (WHEEL_Y0+FLANGE_T+CLR), TUNNEL_W/2+TANK_UNIT_W, TANK_Z0, TANK_Z1], ["tank_P"]],
  ["tank_face_out_N", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, -(TUNNEL_W/2+TANK_UNIT_W), -((WHEEL_Y0+FLANGE_T+CLR)), TANK_Z0, TANK_Z1], ["tank_N"]],
  ["tank_face_top_P", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, (WHEEL_Y0-CLR), (WHEEL_Y0+FLANGE_T+CLR), TANK_RELIEF_Z1, TANK_Z1], ["tank_P"]],
  ["tank_face_top_N", "equip", "tank", "box", [TANK_X0, TANK_X0+TANK_RELIEF_D, -((WHEEL_Y0+FLANGE_T+CLR)), -((WHEEL_Y0-CLR)), TANK_RELIEF_Z1, TANK_Z1], ["tank_N"]],
];
REPLACED = ["wheel_F_in_P_tread", "wheel_F_in_P_flange", "wheel_F_in_N_tread", "wheel_F_in_N_flange", "axle_F_in", "axlebox_F_in_P", "axlebox_F_in_N", "pspring_F_in_P", "pspring_F_in_N", "pdamp_F_in_P", "pdamp_F_in_N", "fd_F_in", "disc_F_in_P", "disc_F_in_N", "calliper_F_in_P", "calliper_F_in_N", "wheel_F_out_P_tread", "wheel_F_out_P_flange", "wheel_F_out_N_tread", "wheel_F_out_N_flange", "axle_F_out", "axlebox_F_out_P", "axlebox_F_out_N", "pspring_F_out_P", "pspring_F_out_N", "pdamp_F_out_P", "pdamp_F_out_N", "fd_F_out", "disc_F_out_P", "disc_F_out_N", "calliper_F_out_P", "calliper_F_out_N", "sframe_F_P", "sframe_F_N", "bolster_F", "sec_F_1_P", "sec_F_1_N", "sec_F_2_P", "sec_F_2_N", "yawdamp_F_P", "yawdamp_F_N", "wheel_R_in_P_tread", "wheel_R_in_P_flange", "wheel_R_in_N_tread", "wheel_R_in_N_flange", "axle_R_in", "axlebox_R_in_P", "axlebox_R_in_N", "pspring_R_in_P", "pspring_R_in_N", "pdamp_R_in_P", "pdamp_R_in_N", "fd_R_in", "disc_R_in_P", "disc_R_in_N", "calliper_R_in_P", "calliper_R_in_N", "wheel_R_out_P_tread", "wheel_R_out_P_flange", "wheel_R_out_N_tread", "wheel_R_out_N_flange", "axle_R_out", "axlebox_R_out_P", "axlebox_R_out_N", "pspring_R_out_P", "pspring_R_out_N", "pdamp_R_out_P", "pdamp_R_out_N", "fd_R_out", "disc_R_out_P", "disc_R_out_N", "calliper_R_out_P", "calliper_R_out_N", "sframe_R_P", "sframe_R_N", "bolster_R", "sec_R_1_P", "sec_R_1_N", "sec_R_2_P", "sec_R_2_N", "yawdamp_R_P", "yawdamp_R_N", "shaft_F1", "shaft_R1", "shaft_F2", "shaft_R2", "buf_F_P_casing", "buf_F_P_ram", "buf_F_P_head", "buf_F_N_casing", "buf_F_N_ram", "buf_F_N_head", "coupler_F", "buf_R_P_casing", "buf_R_P_ram", "buf_R_P_head", "buf_R_N_casing", "buf_R_N_ram", "buf_R_N_head", "coupler_R", "deck_F", "deck_R", "boiler_P", "boiler_N", "relief_R_P", "relief_R_N", "relief_F_P", "relief_F_N", "flue_P", "flue_N", "fan_P", "fan_N", "hoop_halo_a_P", "hoop_halo_a_N", "hoop_halomid_a", "hoop_halo_b_P", "hoop_halo_b_N", "hoop_halomid_b", "hoop_halo_c_P", "hoop_halo_c_N", "hoop_halomid_c", "turbine", "tank_P", "tank_N"];

GROUP_COLORS  = [["chassis", [0.35, 0.35, 0.4]], ["buffers", [0.75, 0.75, 0.78]], ["bogie", [0.15, 0.15, 0.17]], ["driveline", [0.6, 0.45, 0.15]], ["equip", [0.8, 0.35, 0.1]], ["skirt", [0.55, 0.6, 0.65]], ["shell", [0.85, 0.87, 0.9]], ["ref", [0.45, 0.45, 0.45]]];
EQUIP_COLORS  = [["boiler", [0.85, 0.25, 0.1]], ["tank", [0.2, 0.45, 0.85]], ["ballast", [0.3, 0.3, 0.34]], ["turbine", [0.9, 0.7, 0.15]], ["gearbox", [0.55, 0.55, 0.2]], ["clutch", [0.55, 0.55, 0.2]], ["lpg", [0.25, 0.65, 0.25]], ["cab", [0.6, 0.8, 0.9]], ["crew", [0.95, 0.8, 0.65]], ["crush", [0.95, 0.75, 0.05]], ["bulkhead", [0.55, 0.12, 0.1]], ["firesys", [0.85, 0.1, 0.1]], ["chute", [0.95, 0.45, 0.05]], ["vent", [0.45, 0.45, 0.48]], ["fan", [0.1, 0.55, 0.6]], ["airduct", [0.55, 0.75, 0.85]], ["flue", [0.4, 0.32, 0.3]], ["vaporiser", [0.45, 0.75, 0.3]], ["relief", [0.95, 0.5, 0.05]], ["gasvalves", [0.95, 0.85, 0.1]], ["gasline", [0.95, 0.85, 0.1]], ["gasstub", [0.95, 0.85, 0.1]], ["duct", [0.7, 0.72, 0.76]], ["oilcooler", [0.62, 0.3, 0.7]], ["oilpump", [0.45, 0.2, 0.55]], ["plantfan", [0.3, 0.8, 0.75]], ["cabfan", [0.3, 0.8, 0.75]], ["battfan", [0.3, 0.8, 0.75]], ["hoop", [0.82, 0.18, 0.18]], ["headrest", [0.82, 0.18, 0.18]], ["breathair", [0.85, 0.1, 0.1]], ["autostop", [0.2, 0.65, 0.35]], ["protect", [0.4, 0.5, 0.65]], ["recorder", [0.95, 0.45, 0.05]], ["guide", [0.82, 0.18, 0.18]], ["sensor", [0.2, 0.65, 0.35]]];
DETAIL_COLORS = [["tank", [0.2, 0.45, 0.85]], ["wheel", [0.3, 0.3, 0.32]], ["axle", [0.55, 0.55, 0.58]], ["axlebox", [0.22, 0.22, 0.25]], ["spring", [0.85, 0.3, 0.08]], ["damper", [0.85, 0.7, 0.1]], ["fd", [0.45, 0.45, 0.2]], ["yawdamp", [0.6, 0.2, 0.75]], ["disc", [0.6, 0.6, 0.62]], ["calliper", [0.75, 0.12, 0.12]], ["frame", [0.15, 0.15, 0.17]], ["buf", [0.75, 0.75, 0.78]], ["coupler", [0.3, 0.3, 0.33]], ["shaft", [0.6, 0.45, 0.15]], ["deck", [0.35, 0.35, 0.4]], ["casing", [0.62, 0.42, 0.34]], ["burner", [0.15, 0.4, 0.95]], ["coilsh", [0.85, 0.12, 0.08]], ["coilev", [0.95, 0.45, 0.08]], ["coileco", [0.95, 0.78, 0.15]], ["fan", [0.1, 0.55, 0.6]], ["divider", [0.45, 0.08, 0.08]], ["flue", [0.4, 0.32, 0.3]], ["relpanel", [0.95, 0.5, 0.05]], ["relhatch", [0.95, 0.5, 0.05]], ["hoop", [0.82, 0.18, 0.18]], ["turbine", [0.9, 0.7, 0.15]], ["burst", [0.55, 0.12, 0.1]], ["tshaft", [0.6, 0.45, 0.15]]];

SELF_EXEMPT  = ["chassis", "buffers", "bogie", "driveline", "shell", "ref"];
RELIEF_TAGS  = [["tank", "flange"]];
GROUP_EXEMPT = [["chassis", "buffers"], ["chassis", "skirt"], ["shell", "*"], ["ref", "*"]];
BONDED_TAGS  = [["sec", "deck"], ["shaft", "fd"], ["shaft", "gearbox"], ["headstock", "buf"], ["headstock", "coupler"], ["crew", "cab"], ["crew", "crew"], ["instr", "cab"], ["boiler", "flue"], ["boiler", "relief"], ["airduct", "fan"], ["gasline", "gasstub"], ["cabfan", "cab"], ["hoop", "hoop"], ["hoop", "cab"], ["headrest", "cab"], ["breathair", "cab"], ["crush", "crush"], ["yawbrk", "yawdamp"]];
NOT_BODY_MOUNTED = ["bogie", "driveline", "ref"];
KEEPOUT_BY_DESIGN = ["yawbrk"];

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
