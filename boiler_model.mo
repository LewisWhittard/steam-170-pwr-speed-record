within ;
package Steam170Boiler "Steam 170-PWR (Power-to-Weight Ratio): one of the four once-through boilers, built from ThermoPower parts"
  // Preliminary open-source concept study.  Not a certified design.  boiler_sim.py fills in the numbers (taken from
  // boiler_sizing.py) and runs it.  Needs the Modelica Standard Library 4.1.0 and ThermoPower 4.0.0.

  package Water = Modelica.Media.Water.StandardWater;
  package Gas = ThermoPower.Media.FlueGas;
  constant Real flueX[5] = {0.0288, 0.0, 0.0864, 0.1584, 0.7264} "Flue gas by mass: O2, Ar, H2O, CO2, N2";

  partial model TubeBase "A length of the boiler tube: the water inside it and the metal of its wall"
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

    ThermoPower.FluidPh.FlangeA waterIn(redeclare package Medium = Water);
    ThermoPower.FluidPh.FlangeB waterOut(redeclare package Medium = Water);
    ThermoPower.FluidPh.Flow1DFV2ph water(
      redeclare package Medium = Water,
      N = N,
      L = tubeLength,
      A = pi*di^2/4,
      omega = pi*di,
      Dhyd = di,
      wnom = wWaterFull,
      dpnom = dpFull "used to ease the start-up calculation",
      fixedMassFlowSimplified = true,
      Kfc = 1.2 "smooth-tube friction plus 20 % for bends and roughness, as the sizing takes it",
      redeclare model Friction = ThermoPower.Friction.Friction1DFV2ph.Colebrook_ph(e = 0),
      redeclare model HeatTransfer = ThermoPower.Thermal.HeatTransferFV.FlowDependentHeatTransferCoefficient2ph(
        gamma_nom_liq = hLiquid, gamma_nom_2ph = hBoiling, gamma_nom_vap = hSteam),
      hstartin = hStartIn,
      hstartout = hStartOut,
      pstart = pStart,
      initOpt = ThermoPower.Choices.Init.Options.steadyState);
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
    connect(waterIn, water.infl);
    connect(water.outfl, waterOut);
    connect(water.wall, tube.int);
  end TubeBase;

  model Bank "A tube bank the gas passes through: gas and water run along it together or against each other"
    extends TubeBase;
    parameter Boolean counterFlow = true "true: the water enters at the end of the bank where the gas leaves";
    parameter Real hGas = 150 "W/m2K gas side at full flow, on the outside area of the bare tube";
    parameter Real gasExponent = 0.55 "How that falls with gas flow";
    parameter Modelica.Units.SI.MassFlowRate wGasFull = 0.66 "Gas flow at full load";
    parameter Modelica.Units.SI.Area gasArea = 0.087 "Free area the gas flows through";
    parameter Modelica.Units.SI.Length depth = 0.1 "Depth of the bank along the gas";
    parameter Modelica.Units.SI.Temperature gasStartIn = 1500;
    parameter Modelica.Units.SI.Temperature gasStartOut = 1000;

    ThermoPower.IdealGas.FlangeA gasIn(redeclare package Medium = Gas);
    ThermoPower.IdealGas.FlangeB gasOut(redeclare package Medium = Gas);
    ThermoPower.IdealGas.Flow1DFV gas(
      redeclare package Medium = Gas,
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
      Xstart = flueX,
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

  model GasAcrossRow "Heat to the row facing the flame: gas crossing it, and the flame shining on it"
    parameter Integer Nw = 10;
    input Real G "W/K from the gas to the whole row";
    input Modelica.Units.SI.Temperature Tgas;
    input Modelica.Units.SI.Power radiation;
    ThermoPower.Thermal.DHTVolumes wall(final N = Nw);
    Modelica.Units.SI.Power Qgas "heat taken out of the gas stream";
  equation
    for i in 1:Nw loop
      wall.Q[i] = -(G*(Tgas - wall.T[i]) + radiation)/Nw;
    end for;
    Qgas = sum(G*(Tgas - wall.T[i]) for i in 1:Nw)/Nw;
  end GasAcrossRow;

  model GasCooler "Takes a given amount of heat out of the gas stream"
    ThermoPower.IdealGas.FlangeA infl(redeclare package Medium = Gas);
    ThermoPower.IdealGas.FlangeB outfl(redeclare package Medium = Gas);
    input Modelica.Units.SI.Power Q;
  equation
    infl.m_flow + outfl.m_flow = 0;
    infl.p = outfl.p;
    outfl.h_outflow = inStream(infl.h_outflow) - Q/infl.m_flow;
    infl.h_outflow = inStream(outfl.h_outflow);
    outfl.Xi_outflow = inStream(infl.Xi_outflow);
    infl.Xi_outflow = inStream(outfl.Xi_outflow);
  end GasCooler;

  model LitRow "The row facing the flame: every piece of it meets the gas at its entering temperature"
    extends TubeBase;
    parameter Real hGas = 170 "W/m2K gas side at full flow, on the bare outside area";
    parameter Real gasExponent = 0.55;
    parameter Modelica.Units.SI.MassFlowRate wGasFull = 0.66 "Gas flow at full load";
    input Modelica.Units.SI.MassFlowRate wGas "Gas flow now";
    input Modelica.Units.SI.Temperature gasInlet "Gas temperature now";
    input Modelica.Units.SI.Power radiation "Flame radiation landing on the row now";
    Real G0 = hGas*(wGas/wGasFull)^gasExponent*pi*od*tubeLength;
    Real C = wGas*1000*(1 + 2.4e-4*gasInlet) "W/K, heat capacity flow of the gas";

    ThermoPower.IdealGas.FlangeA gasIn(redeclare package Medium = Gas);
    ThermoPower.IdealGas.FlangeB gasOut(redeclare package Medium = Gas);
    GasAcrossRow across(Nw = N - 1, G = G0/(1 + 0.5*G0/C) "allows for the gas cooling as it crosses",
      Tgas = gasInlet, radiation = radiation);
    GasCooler cooler(Q = across.Qgas);
  equation
    connect(across.wall, tube.ext);
    connect(gasIn, cooler.infl);
    connect(cooler.outfl, gasOut);
  end LitRow;

  model SteamOutlet "Where the steam goes"
    ThermoPower.FluidPh.FlangeA flange(redeclare package Medium = Water);
    parameter Real held = 1 "1: the other three boilers hold the steam pressure.  0: every boiler loses its water at once, "
      + "and the turbine takes steam in proportion to the pressure that is left";
    parameter Modelica.Units.SI.Pressure pFull = 68.95e5 "Outlet pressure at full flow";
    parameter Modelica.Units.SI.MassFlowRate wFull = 0.425;
    parameter Real R = 2e4 "Pa per kg/s between the outlet and the steam main";
  equation
    flange.m_flow = held*(flange.p - (pFull - R*wFull))/R + (1 - held)*wFull*flange.p/pFull;
    flange.h_outflow = 2.8e6 "would be used only if steam came back, which it does not here";
  end SteamOutlet;

  partial model BoilerBase "What every layout has: feed, burner, evaporator, economiser, stack, steam outlet"
    inner ThermoPower.System system(allowFlowReversal = false);
    parameter Modelica.Units.SI.MassFlowRate wWater = 0.425 "Water flow at this operating point";
    parameter Modelica.Units.SI.MassFlowRate wGas = 0.66 "Gas flow at this operating point";
    parameter Modelica.Units.SI.Temperature gasInlet = 2081 "Flame gas after the radiation it gives the first row";
    parameter Modelica.Units.SI.Power radiation = 55e3 "Flame radiation on the first row";
    // the run starts settled at these and is turned to the operating point over rampTime, as a boiler would be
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
    // for the run in which the water stops while the burner stays lit
    parameter Modelica.Units.SI.Time failTime = 1e9 "When the feed stops (never, in the steady runs)";
    parameter Modelica.Units.SI.Time failRamp = 0.2 "How long the feed flow takes to die";
    parameter Real steamHeld = 1 "See SteamOutlet.held";

    Bank ev;
    Bank eco;
    ThermoPower.FluidPh.SourceMassFlow feed(redeclare package Medium = Water, h = feedEnthalpy, p0 = 80e5,
      use_in_w0 = true);
    SteamOutlet steam(held = steamHeld, pFull = steamPressure);
    ThermoPower.IdealGas.SourceMassFlow burner(redeclare package Medium = Gas, Xnom = flueX,
      use_in_w0 = true, use_in_T = true);
    Modelica.Blocks.Sources.RealExpression feedFlow(
      y = waterNow*(if time < failTime then 1.0 else max(1.0 - (time - failTime)/failRamp, 0.0)));
    Modelica.Blocks.Sources.RealExpression burnerFlow(y = gasNow);
    Modelica.Blocks.Sources.RealExpression burnerTemperature(y = gasTempNow);
    ThermoPower.IdealGas.SinkPressure stack(redeclare package Medium = Gas, p0 = 101325, T = 600, Xnom = flueX);
  equation
    connect(feedFlow.y, feed.in_w0);
    connect(burnerFlow.y, burner.in_w0);
    connect(burnerTemperature.y, burner.in_T);
    connect(feed.flange, eco.waterIn);
    connect(ev.gasOut, eco.gasIn);
    connect(eco.gasOut, stack.flange);
  end BoilerBase;

  partial model SuperheaterInFront "Gas path: flame, superheater (its lit row, then the rest), evaporator, economiser"
    extends BoilerBase;
    LitRow lit(wGas = gasNow, gasInlet = gasTempNow, radiation = radiationNow);
    Bank sh;
  equation
    connect(burner.flange, lit.gasIn);
    connect(lit.gasOut, sh.gasIn);
    connect(sh.gasOut, ev.gasIn);
    connect(eco.waterOut, ev.waterIn);
  end SuperheaterInFront;

  model AsDrawn "Steam leaves the boiler from the row facing the flame"
    extends SuperheaterInFront(sh(counterFlow = true));
  equation
    connect(ev.waterOut, sh.waterIn);
    connect(sh.waterOut, lit.waterIn);
    connect(lit.waterOut, steam.flange);
  end AsDrawn;

  model TurnedRound "Steam enters the superheater on the flame side and leaves from behind"
    extends SuperheaterInFront(sh(counterFlow = false));
  equation
    connect(ev.waterOut, lit.waterIn);
    connect(lit.waterOut, sh.waterIn);
    connect(sh.waterOut, steam.flange);
  end TurnedRound;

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
end Steam170Boiler;
