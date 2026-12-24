within ;
package Steam170BoilerMSL "Steam 170-PWR (Power-to-Weight Ratio): the same boiler as boiler_model.mo, with its water-and-steam tube taken from the Modelica Standard Library's pipe"
  // Preliminary open-source concept study.  Not a certified design.  boiler_cross_check.py fills in the numbers and runs it.
  // A second opinion on the feed-water-stops runs (BOILER_SIM.md, "Checked with a second tube model").
  //
  // It keeps boiler_model.mo's gas side, metal wall, flame and steam-outlet law (package Steam170Boiler, built on ThermoPower
  // 4.0.0) as they are, and swaps only the water tube for Modelica.Fluid.Pipes.DynamicPipe: the standard library's own cell
  // model, its own momentum and pressure handling (one pressure for every cell, no momentum term) and its own friction.
  // The standard library has no boiling heat-transfer law, so the law boiler_model.mo uses (ThermoPower's
  // FlowDependentHeatTransferCoefficient2ph, with the same numbers and the same exponent) is written out again here as BoilingWall.
  // The water tables are boiler_model.mo's too (Modelica.Media.Water.StandardWater), so this checks the tube model and not the
  // tables.  Needs the Modelica Standard Library 4.1.0 and ThermoPower 4.0.0, with boiler_model.mo loaded first.

  package Water = Steam170Boiler.Water;

  model ScaledPipeFlow "The standard library's DetailedPipeFlow with the wall friction Kfc times larger (boiler_model.mo takes Kfc = 1.2)"
    parameter Real Kfc = 1.2 "The wall friction is made this many times larger, as if the pipe were this many times as long";
    extends Modelica.Fluid.Pipes.BaseClasses.FlowModels.DetailedPipeFlow(pathLengths_internal = Kfc*pathLengths);
  end ScaledPipeFlow;

  model BoilingWall "boiler_model.mo's heat transfer to the water, joined between the metal wall (ThermoPower) and the pipe's heat ports"
    // Each cell takes heat from the wall at gamma*(Tw - T), gamma = gammaNominal*(w/wnom)^alpha, w the flow entering the tube, with
    // the flow ratio never counted below beta = 0.1.  The share of the cell in water, boiling mixture and steam is worked out from
    // the enthalpies at its two ends.  alpha = 0: the coefficient does not fall as the flow slows.
    parameter Integer Nw = 10 "Cells";
    parameter Modelica.Units.SI.Area cellArea = 0.1 "Inside surface of one cell";
    parameter Real gammaLiq = 5000 "W/m2K at full flow, water";
    parameter Real gammaBoil = 10000 "W/m2K at full flow, boiling mixture";
    parameter Real gammaVap = 5000 "W/m2K at full flow, steam";
    parameter Modelica.Units.SI.MassFlowRate wnom = 0.425 "Full flow";
    parameter Real alpha = 0.8 "The coefficient follows the flow ratio to this power";
    parameter Real beta = 0.1 "The flow ratio is never counted below this";
    parameter Modelica.Units.SI.SpecificEnthalpy hEps = 5e3 "Narrowest enthalpy span a cell is taken to cover";
    input Modelica.Units.SI.Pressure pCell[Nw] "Pressure in each cell";
    input Modelica.Units.SI.SpecificEnthalpy hCell[Nw] "Enthalpy leaving each cell";
    input Modelica.Units.SI.Temperature TCell[Nw] "Temperature leaving each cell";
    input Modelica.Units.SI.SpecificEnthalpy hIn "Enthalpy of the water entering the tube";
    input Modelica.Units.SI.Temperature TIn "Temperature of the water entering the tube";
    input Modelica.Units.SI.MassFlowRate wIn "Flow entering the tube";
    ThermoPower.Thermal.DHTVolumes wall(final N = Nw);
    Modelica.Thermal.HeatTransfer.Interfaces.HeatPort_b port[Nw];
    Modelica.Units.SI.Power Q[Nw] "Heat from the wall into the water, each cell";
    Real wReg "Flow ratio the law uses";
    Real gL "W/m2K now, water";
    Real gB "W/m2K now, boiling mixture";
    Real gV "W/m2K now, steam";
    Water.SaturationProperties sat[Nw];
    Modelica.Units.SI.Temperature Ts[Nw] "Boiling temperature";
    Modelica.Units.SI.SpecificEnthalpy hl[Nw] "Water on the point of boiling";
    Modelica.Units.SI.SpecificEnthalpy hv[Nw] "Dry steam";
    Modelica.Units.SI.SpecificEnthalpy ha[Nw] "Enthalpy at the cell's upstream end";
    Modelica.Units.SI.Temperature Ta[Nw] "Temperature at the cell's upstream end";
    Modelica.Units.SI.SpecificEnthalpy lo[Nw] "Lower end of the enthalpy span the cell covers";
    Modelica.Units.SI.SpecificEnthalpy up[Nw] "Upper end of it";
    Real fl[Nw] "Share of the cell that is water";
    Real fv[Nw] "Share of the cell that is steam";
    Modelica.Units.SI.Temperature Tlo[Nw];
    Modelica.Units.SI.Temperature Thi[Nw];
    Modelica.Units.SI.Temperature Tl[Nw] "Mean temperature of the water part";
    Modelica.Units.SI.Temperature Tv[Nw] "Mean temperature of the steam part";
  equation
    wReg = ThermoPower.Functions.smoothSat(abs(wIn)/wnom, beta, 1e9, beta/2);
    gL = homotopy(gammaLiq*wReg^alpha, gammaLiq);
    gB = homotopy(gammaBoil*wReg^alpha, gammaBoil);
    gV = homotopy(gammaVap*wReg^alpha, gammaVap);
    ha[1] = hIn;
    ha[2:Nw] = hCell[1:Nw - 1];
    Ta[1] = TIn;
    Ta[2:Nw] = TCell[1:Nw - 1];
    for i in 1:Nw loop
      sat[i] = Water.setSat_p(pCell[i]);
      Ts[i] = sat[i].Tsat;
      hl[i] = Water.bubbleEnthalpy(sat[i]);
      hv[i] = Water.dewEnthalpy(sat[i]);
      // the span of enthalpy the cell covers, at least hEps wide, and how much of it lies below hl and above hv
      lo[i] = 0.5*(ha[i] + hCell[i]) - 0.5*noEvent(max(abs(hCell[i] - ha[i]), hEps));
      up[i] = 0.5*(ha[i] + hCell[i]) + 0.5*noEvent(max(abs(hCell[i] - ha[i]), hEps));
      fl[i] = (noEvent(min(max(hl[i], lo[i]), up[i])) - lo[i])/(up[i] - lo[i]);
      fv[i] = (up[i] - noEvent(min(max(hv[i], lo[i]), up[i])))/(up[i] - lo[i]);
      Tlo[i] = noEvent(min(Ta[i], TCell[i]));
      Thi[i] = noEvent(max(Ta[i], TCell[i]));
      Tl[i] = 0.5*(Tlo[i] + noEvent(min(Thi[i], Ts[i])));
      Tv[i] = 0.5*(noEvent(max(Tlo[i], Ts[i])) + Thi[i]);
      Q[i] = cellArea*(fl[i]*gL*(wall.T[i] - Tl[i]) + (1 - fl[i] - fv[i])*gB*(wall.T[i] - Ts[i]) + fv[i]*gV*(wall.T[i] - Tv[i]));
      wall.Q[i] = Q[i];
      port[i].Q_flow = -Q[i];
    end for;
  end BoilingWall;

  model WaterTube "The standard library's pipe with boiler_model.mo's heat-transfer law, reporting under the names boiler_model.mo's results use"
    constant Real pi = Modelica.Constants.pi;
    parameter Integer N = 11 "Nodes along the tube as boiler_model.mo counts them (N - 1 cells here)";
    parameter Modelica.Units.SI.Length tubeLength = 10;
    parameter Modelica.Units.SI.Diameter di = 0.0202 "Tube inside diameter";
    parameter Modelica.Units.SI.MassFlowRate wWaterFull = 0.425;
    parameter Modelica.Units.SI.SpecificEnthalpy hStartIn = 1e6;
    parameter Modelica.Units.SI.SpecificEnthalpy hStartOut = 1e6;
    parameter Modelica.Units.SI.Pressure pStart = 75e5 "At the outlet";
    parameter Modelica.Units.SI.PressureDifference dpFull = 3e5 "Expected drop at full flow";
    parameter Real frictionFactor = 1.2 "boiler_model.mo's Kfc: smooth-tube friction plus 20 %";
    parameter Real hLiquid = 5000 "W/m2K inside the tube, water, at full flow";
    parameter Real hBoiling = 10000 "W/m2K inside the tube, boiling, at full flow";
    parameter Real hSteam = 5000 "W/m2K inside the tube, steam, at full flow";
    final parameter Integer cells = N - 1;
    parameter Modelica.Units.SI.SpecificEnthalpy hCellStart[cells] = {hStartIn + (hStartOut - hStartIn)*i/cells for i in 1:cells};

    // the standard library's pipe wants its own system record, of its own type; the gas and wall parts, outside, use ThermoPower's
    inner Modelica.Fluid.System system(
      allowFlowReversal = true,
      energyDynamics = Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
      massDynamics = Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
      momentumDynamics = Modelica.Fluid.Types.Dynamics.SteadyState);
    Modelica.Fluid.Interfaces.FluidPort_a waterIn(redeclare package Medium = Water);
    Modelica.Fluid.Interfaces.FluidPort_b waterOut(redeclare package Medium = Water);
    ThermoPower.Thermal.DHTVolumes wall(final N = cells);
    Modelica.Fluid.Pipes.DynamicPipe pipe(
      redeclare package Medium = Water,
      nNodes = cells,
      length = tubeLength,
      diameter = di,
      roughness = 0,
      modelStructure = Modelica.Fluid.Types.ModelStructure.a_v_b,
      redeclare model FlowModel = ScaledPipeFlow(Kfc = frictionFactor),
      use_HeatTransfer = true,
      p_a_start = pStart + dpFull,
      p_b_start = pStart,
      use_T_start = false,
      h_start = 0.5*(hStartIn + hStartOut),
      m_flow_start = wWaterFull,
      mediums(h(start = hCellStart)));
    BoilingWall heatTransfer(Nw = cells, cellArea = pi*di*tubeLength/cells, gammaLiq = hLiquid, gammaBoil = hBoiling,
      gammaVap = hSteam, wnom = wWaterFull);

    // the names boiler_model.mo's results use, so that boiler_sim.py's working-out can read both
    Modelica.Units.SI.Temperature T[N] "At the nodes: node 1 is the water coming in, node k the water leaving cell k - 1";
    Real x[N] "Steam fraction at the nodes";
    Modelica.Units.SI.MassFlowRate wbar[cells] "Mean flow through each cell";
    Modelica.Units.SI.Pressure p "Pressure at the outlet";
    Modelica.Units.SI.Mass M "Water and steam held in the tube";
    Modelica.Units.SI.SpecificEnthalpy hNode[N];
    Modelica.Units.SI.Pressure pNode[N];
    Water.SaturationProperties satNode[N];
  equation
    connect(waterIn, pipe.port_a);
    connect(pipe.port_b, waterOut);
    connect(wall, heatTransfer.wall);
    connect(heatTransfer.port, pipe.heatPorts);
    heatTransfer.pCell = pipe.mediums.p;
    heatTransfer.hCell = pipe.mediums.h;
    heatTransfer.TCell = pipe.mediums.T;
    heatTransfer.hIn = Water.specificEnthalpy(pipe.state_a);
    heatTransfer.TIn = Water.temperature(pipe.state_a);
    heatTransfer.wIn = waterIn.m_flow;

    hNode[1] = Water.specificEnthalpy(pipe.state_a);
    hNode[2:N] = pipe.mediums.h;
    pNode[1] = waterIn.p;
    pNode[2:N] = pipe.mediums.p;
    T[1] = Water.temperature(pipe.state_a);
    T[2:N] = pipe.mediums.T;
    for k in 1:N loop
      satNode[k] = Water.setSat_p(pNode[k]);
      x[k] = noEvent(if hNode[k] <= Water.bubbleEnthalpy(satNode[k]) then 0 else if hNode[k] >= Water.dewEnthalpy(satNode[k]) then 1
        else (hNode[k] - Water.bubbleEnthalpy(satNode[k]))/(Water.dewEnthalpy(satNode[k]) - Water.bubbleEnthalpy(satNode[k])));
    end for;
    for j in 1:cells loop
      wbar[j] = 0.5*(pipe.m_flows[j] + pipe.m_flows[j + 1]);
    end for;
    p = waterOut.p;
    M = sum(pipe.ms);
  end WaterTube;

  partial model TubeBase "A length of the boiler tube: the water inside it (the standard library's pipe) and the metal of its wall (as in boiler_model.mo)"
    constant Real pi = Modelica.Constants.pi;
    parameter Integer N = 11 "Nodes along the tube";
    parameter Modelica.Units.SI.Length tubeLength = 10;
    parameter Modelica.Units.SI.Diameter od = 0.0254 "Tube outside diameter";
    parameter Modelica.Units.SI.Diameter di = 0.0202 "Tube inside diameter";
    parameter Real massFactor = 1 "Metal mass with fins over that of the bare tube";
    parameter Real hLiquid = 5000 "W/m2K inside the tube, liquid, at full flow";
    parameter Real hBoiling = 10000 "W/m2K inside the tube, boiling, at full flow";
    parameter Real hSteam = 5000 "W/m2K inside the tube, steam, at full flow";
    parameter Modelica.Units.SI.MassFlowRate wWaterFull = 0.425 "Water flow at full load";
    parameter Modelica.Units.SI.SpecificEnthalpy hStartIn = 1e6;
    parameter Modelica.Units.SI.SpecificEnthalpy hStartOut = 1e6;
    parameter Modelica.Units.SI.Temperature wallStart = 600;
    parameter Modelica.Units.SI.Pressure pStart = 75e5;
    parameter Modelica.Units.SI.PressureDifference dpFull = 3e5 "Expected water-side drop at full flow";

    Modelica.Fluid.Interfaces.FluidPort_a waterIn(redeclare package Medium = Water);
    Modelica.Fluid.Interfaces.FluidPort_b waterOut(redeclare package Medium = Water);
    WaterTube water(N = N, tubeLength = tubeLength, di = di, wWaterFull = wWaterFull, hStartIn = hStartIn,
      hStartOut = hStartOut, pStart = pStart, dpFull = dpFull, hLiquid = hLiquid, hBoiling = hBoiling, hSteam = hSteam);
    ThermoPower.Thermal.MetalTubeFV tube(
      Nw = N - 1,
      L = tubeLength,
      rint = di/2,
      rext = od/2,
      rhomcm = 7900*500*massFactor,
      lambda = 19,
      Tstartbar = wallStart,
      initOpt = ThermoPower.Choices.Init.Options.steadyState);
  equation
    connect(waterIn, water.waterIn);
    connect(water.waterOut, waterOut);
    connect(water.wall, tube.int);
  end TubeBase;

  model Bank "A tube bank the gas passes through (gas side exactly as in boiler_model.mo)"
    extends TubeBase;
    parameter Boolean counterFlow = true "true: the water enters at the end of the bank where the gas leaves";
    parameter Real hGas = 150 "W/m2K gas side at full flow, on the outside area of the bare tube";
    parameter Real gasExponent = 0.55 "How that falls with gas flow";
    parameter Modelica.Units.SI.MassFlowRate wGasFull = 0.66 "Gas flow at full load";
    parameter Modelica.Units.SI.Area gasArea = 0.087 "Free area the gas flows through";
    parameter Modelica.Units.SI.Length depth = 0.1 "Depth of the bank along the gas";
    parameter Modelica.Units.SI.Temperature gasStartIn = 1500;
    parameter Modelica.Units.SI.Temperature gasStartOut = 1000;

    ThermoPower.IdealGas.FlangeA gasIn(redeclare package Medium = Steam170Boiler.Gas);
    ThermoPower.IdealGas.FlangeB gasOut(redeclare package Medium = Steam170Boiler.Gas);
    ThermoPower.IdealGas.Flow1DFV gas(
      redeclare package Medium = Steam170Boiler.Gas,
      N = N,
      L = depth,
      A = gasArea,
      omega = pi*od*tubeLength/depth,
      Dhyd = od,
      wnom = wGasFull,
      QuasiStatic = true "the gas holds almost nothing, so its storage is left out",
      Tstartin = gasStartIn,
      Tstartout = gasStartOut,
      pstart = 101325,
      Xstart = Steam170Boiler.flueX,
      redeclare model HeatTransfer = ThermoPower.Thermal.HeatTransferFV.FlowDependentHeatTransferCoefficient(
        gamma_nom = hGas, alpha = gasExponent));
    ThermoPower.Thermal.CounterCurrentFV swap(Nw = N - 1) if counterFlow;
  equation
    connect(gasIn, gas.infl);
    connect(gas.outfl, gasOut);
    if counterFlow then
      connect(tube.ext, swap.side1);
      connect(swap.side2, gas.wall);
    else
      connect(tube.ext, gas.wall);
    end if;
  end Bank;

  model LitRow "The row facing the flame (gas side exactly as in boiler_model.mo)"
    extends TubeBase;
    parameter Real hGas = 170 "W/m2K gas side at full flow, on the bare outside area";
    parameter Real gasExponent = 0.55;
    parameter Modelica.Units.SI.MassFlowRate wGasFull = 0.66 "Gas flow at full load";
    input Modelica.Units.SI.MassFlowRate wGas "Gas flow now";
    input Modelica.Units.SI.Temperature gasInlet "Gas temperature now";
    input Modelica.Units.SI.Power radiation "Flame radiation landing on the row now";
    Real G0 = hGas*(wGas/wGasFull)^gasExponent*pi*od*tubeLength;
    Real C = wGas*1000*(1 + 2.4e-4*gasInlet) "W/K, heat capacity flow of the gas";

    ThermoPower.IdealGas.FlangeA gasIn(redeclare package Medium = Steam170Boiler.Gas);
    ThermoPower.IdealGas.FlangeB gasOut(redeclare package Medium = Steam170Boiler.Gas);
    Steam170Boiler.GasAcrossRow across(Nw = N - 1, G = G0/(1 + 0.5*G0/C) "allows for the gas cooling as it crosses",
      Tgas = gasInlet, radiation = radiation);
    Steam170Boiler.GasCooler cooler(Q = across.Qgas);
  equation
    connect(across.wall, tube.ext);
    connect(gasIn, cooler.infl);
    connect(cooler.outfl, gasOut);
  end LitRow;

  model Feed "Feed water at a set flow and enthalpy"
    Modelica.Fluid.Interfaces.FluidPort_b port(redeclare package Medium = Water);
    input Modelica.Units.SI.MassFlowRate w "Flow now";
    parameter Modelica.Units.SI.SpecificEnthalpy h = 91e3;
    Modelica.Units.SI.Pressure P "Whatever the tube needs at its inlet to pass that flow";
  equation
    port.m_flow = -w;
    port.h_outflow = h;
    P = port.p;
  end Feed;

  model SteamOutlet "Where the steam goes: boiler_model.mo's law"
    Modelica.Fluid.Interfaces.FluidPort_a flange(redeclare package Medium = Water);
    parameter Real held = 1 "1: the other three boilers hold the steam pressure.  0: every boiler loses its water at once, "
      + "and the turbine takes steam in proportion to the pressure that is left";
    parameter Modelica.Units.SI.Pressure pFull = 68.95e5 "Outlet pressure at full flow";
    parameter Modelica.Units.SI.MassFlowRate wFull = 0.425;
    parameter Real R = 2e4 "Pa per kg/s between the outlet and the steam main";
    parameter Modelica.Units.SI.Time stiffUntil = 0 "Not in boiler_model.mo.  For the start-up of the all-four case (held = 0): "
      + "until this time the outlet takes the stiff form (held = 1).  At the settled state both forms give the same flow at the "
      + "same pressure (wFull at pFull), so nothing moves while it is in force, and the case's own form (held) applies from this "
      + "time on.  0, the default, changes nothing.";
    Real heldNow "The form of the law in force";
    Modelica.Units.SI.Pressure P;
    Modelica.Units.SI.MassFlowRate Q "Steam leaving the boiler";
  equation
    P = flange.p;
    Q = flange.m_flow;
    flange.h_outflow = 2.8e6 "would be used only if steam came back, which it does not here";
    heldNow = if time < stiffUntil then 1.0 else held;
    Q = heldNow*(P - (pFull - R*wFull))/R + (1 - heldNow)*wFull*P/pFull;
  end SteamOutlet;

  partial model BoilerBase "What every layout has: feed, burner, evaporator, economiser, stack, steam outlet"
    inner ThermoPower.System system(allowFlowReversal = true);
    parameter Modelica.Units.SI.MassFlowRate wWater = 0.425 "Water flow at this operating point";
    parameter Modelica.Units.SI.MassFlowRate wGas = 0.66 "Gas flow at this operating point";
    parameter Modelica.Units.SI.Temperature gasInlet = 2081 "Flame gas after the radiation it gives the first row";
    parameter Modelica.Units.SI.Power radiation = 55e3 "Flame radiation on the first row";
    parameter Modelica.Units.SI.MassFlowRate wWaterStart = 0.425;
    parameter Modelica.Units.SI.MassFlowRate wGasStart = 0.62;
    parameter Modelica.Units.SI.Temperature gasInletStart = 2081;
    parameter Modelica.Units.SI.Power radiationStart = 55e3;
    parameter Modelica.Units.SI.Time rampTime = 100;
    Real turn = min(time/rampTime, 1.0);
    Modelica.Units.SI.MassFlowRate waterNow = wWaterStart + (wWater - wWaterStart)*turn;
    Modelica.Units.SI.MassFlowRate gasNow = wGasStart + (wGas - wGasStart)*turn;
    Modelica.Units.SI.Temperature gasTempNow = gasInletStart + (gasInlet - gasInletStart)*turn;
    Modelica.Units.SI.Power radiationNow = radiationStart + (radiation - radiationStart)*turn;
    parameter Modelica.Units.SI.SpecificEnthalpy feedEnthalpy = 91e3;
    parameter Modelica.Units.SI.Pressure steamPressure = 68.95e5;
    parameter Modelica.Units.SI.Time failTime = 1e9 "When the feed stops (never, in the steady runs)";
    parameter Modelica.Units.SI.Time failRamp = 0.2 "How long the feed flow takes to die";
    parameter Real steamHeld = 1 "See SteamOutlet.held";

    Bank ev;
    Bank eco;
    // the feed dies over the same 0.2 s, on the same straight line, as in boiler_model.mo
    Feed feed(h = feedEnthalpy, w = waterNow*(if time < failTime then 1.0 else max(1.0 - (time - failTime)/failRamp, 0.0)));
    SteamOutlet steam(held = steamHeld, pFull = steamPressure);
    ThermoPower.IdealGas.SourceMassFlow burner(redeclare package Medium = Steam170Boiler.Gas, Xnom = Steam170Boiler.flueX,
      use_in_w0 = true, use_in_T = true);
    Modelica.Blocks.Sources.RealExpression burnerFlow(y = gasNow);
    Modelica.Blocks.Sources.RealExpression burnerTemperature(y = gasTempNow);
    ThermoPower.IdealGas.SinkPressure stack(redeclare package Medium = Steam170Boiler.Gas, p0 = 101325, T = 600,
      Xnom = Steam170Boiler.flueX);
  equation
    connect(burnerFlow.y, burner.in_w0);
    connect(burnerTemperature.y, burner.in_T);
    connect(feed.port, eco.waterIn);
    connect(ev.gasOut, eco.gasIn);
    connect(eco.gasOut, stack.flange);
  end BoilerBase;

  model ScreenRow "One row of boiling-water tube faces the flame; the superheater, turned round, is behind it"
    extends BoilerBase;
    LitRow lit(wGas = gasNow, gasInlet = gasTempNow, radiation = radiationNow);
    Bank sh(counterFlow = false);
  equation
    connect(burner.flange, lit.gasIn);
    connect(lit.gasOut, sh.gasIn);
    connect(sh.gasOut, ev.gasIn);
    connect(eco.waterOut, lit.waterIn);
    connect(lit.waterOut, ev.waterIn);
    connect(ev.waterOut, sh.waterIn);
    connect(sh.waterOut, steam.flange);
  end ScreenRow;
end Steam170BoilerMSL;
