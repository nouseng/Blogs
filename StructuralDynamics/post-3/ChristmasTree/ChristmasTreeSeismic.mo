within ChristmasTree;
model ChristmasTreeSeismic
  "Twelve-tier tapered Christmas tree shear frames on uplift-limited rocking stands under earthquake shaking, with and without full-height ornament TMDs"
  extends Modelica.Icons.Example;
  import Modelica.Units.SI;

  // Nested reusable subcomponents (keep top-level diagram tidy without modifying StructuralDynamics)
  partial model BaseChristmasTree
    "Shared 12-tier tapered ShearFrame Christmas tree on an uplift-limited rocking plaza stand"
    import Modelica.Units.SI;

    //Parameters
    parameter Integer nStoreys = 12 "Number of lumped tree tiers"
      annotation(Dialog(group = "Tree structure"), Evaluate = true);
    parameter SI.Length treeHeight = 18.0 "Total structural height of the Christmas tree"
      annotation(Dialog(group = "Tree structure"));
    parameter SI.Mass totalMass = 7500.0 "Total mass of trunk, frame, foliage, and lights"
      annotation(Dialog(group = "Tree structure"));
    parameter SI.Force baseShearRigidity = 2.687877e6
      "Effective shear rigidity GA0 at the base, calibrated for T1 = 0.825 s fixed base"
      annotation(Dialog(group = "Tree structure"));
    parameter SI.DimensionlessRatio diameterTaper = 0.25
      "Ratio of tip diameter to base diameter along the tapered trunk"
      annotation(Dialog(group = "Tree structure"));
    parameter Real stiffnessExponent = 2.0
      "Taper exponent p in GA(z) = GA0*(1 - (1 - alpha)*z/H)^p"
      annotation(Dialog(group = "Tree structure"));
    parameter SI.DimensionlessRatio tipMassRatio = 0.08
      "Relative linear mass density factor at the tip of the conical foliage profile"
      annotation(Dialog(group = "Tree structure"));
    parameter SI.DimensionlessRatio modalDampingRatio = 0.02
      "Fixed-base structural modal damping ratio"
      annotation(Dialog(group = "Tree structure"));

    parameter SI.RotationalSpringConstant standRotationalStiffness = 4.2e7
      "Initial rotational stiffness of the plaza stand before uplift"
      annotation(Dialog(group = "Rocking stand"));
    parameter SI.RotationalDampingConstant standRotationalDamping = 4.2e5
      "Rotational viscous damping of the plaza stand while seated"
      annotation(Dialog(group = "Rocking stand"));
    parameter SI.Torque standTippingMoment = 185.0e3
      "Uplift/slip moment capacity of the ballasted plaza stand"
      annotation(Dialog(group = "Rocking stand"));
    parameter SI.Angle standCriticalAngle = 0.015
      "Post-uplift rocking angle beyond which the stand loses restoring capacity"
      annotation(Dialog(group = "Rocking stand"));
    parameter SI.Angle groundStopAngle = 1.40
      "Ground contact angle (~80 deg) where a fallen tree comes to rest on the plaza"
      annotation(Dialog(group = "Rocking stand"));

    final parameter SI.Length tierHeight = treeHeight/nStoreys
      "Uniform height of each discretized tier";
    final parameter SI.Length storeyHeight[nStoreys] = fill(tierHeight, nStoreys)
      "Height array passed to the ShearFrame";
    final parameter SI.DimensionlessRatio tierMidRatio[nStoreys] =
      {(i - 0.5)/nStoreys for i in 1:nStoreys}
      "Normalized midpoint elevation z/H of each tier";
    final parameter Real massWeight[nStoreys] =
      {(1 - (1 - tipMassRatio)*tierMidRatio[i])^2 for i in 1:nStoreys}
      "Conical slice weight for lumped tier masses";
    final parameter SI.Mass floorMass[nStoreys] = totalMass*massWeight/sum(massWeight)
      "Tapered tier masses from base to tip";
    final parameter SI.TranslationalSpringConstant storeyStiffness[nStoreys] =
      {(baseShearRigidity/tierHeight)*(1 - (1 - diameterTaper)*tierMidRatio[i])^stiffnessExponent
        for i in 1:nStoreys}
      "Height-varying lateral storey stiffnesses derived from continuous GA(z)/dh";

    //Variables with Binding Equations
    output SI.Length topSwayX = frame.frame_floor[nStoreys].r_0[1] - frame_ground.r_0[1]
      "Total horizontal treetop displacement relative to the ground (rocking plus shear)";
    output SI.Angle baseRotation = standJoint.phi
      "Base rocking angle of the plaza stand";
    output SI.Torque overturningMoment = -standTorque.tau
      "Base overturning moment reacted by the plaza stand";
    output SI.Acceleration topAccX = frame.floorAccelerationX[nStoreys]
      "Absolute horizontal treetop acceleration";
    output SI.Force baseShearX = frame.baseShearX
      "Base shear force at the trunk base";
    output SI.Period fixedBasePeriod = 2*Modelica.Constants.pi/frame.fixedBaseFrequency[1]
      "Fixed-base fundamental sway period of the tree trunk alone";

    //Components
    outer StructuralDynamics.StructuralWorld world "Shared gravity field and animation settings";

    Modelica.Mechanics.MultiBody.Joints.Revolute standJoint(
      n = {0, 1, 0},
      useAxisFlange = true,
      animation = false,
      phi(start = 0, fixed = true),
      w(start = 0, fixed = true))
      "Rocking joint of the plaza stand about the y axis"
      annotation(Placement(transformation(origin = {0, -40}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));

    Modelica.Mechanics.Rotational.Sources.Torque standTorque(useSupport = true)
      "Nonlinear rocking, uplift, and ground-stop moment of the plaza stand"
      annotation(Placement(transformation(extent = {{-44, -50}, {-24, -30}})));

    StructuralDynamics.Structures.ShearFrame frame(
      nStoreys = nStoreys,
      floorMass = floorMass,
      storeyStiffness = storeyStiffness,
      dampingModel = StructuralDynamics.Utilities.Types.DampingModel.Modal,
      modalDampingRatio = modalDampingRatio,
      storeyHeight = storeyHeight,
      floorLength = 4.0,
      floorWidth = 4.0,
      floorThickness = 0.2,
      columnWidth = 0.25,
      columnDepth = 0.25,
      animation = false)
      "Twelve-tier tapered ShearFrame trunk and foliage structure"
      annotation(Placement(transformation(extent = {{-20, -10}, {20, 30}})));

    //Physical connector
    Modelica.Mechanics.MultiBody.Interfaces.Frame_a frame_ground
      "Ground connection at the base of the rocking stand"
      annotation(Placement(
        transformation(origin = {0, -80}, extent = {{-10, -10}, {10, 10}}),
        iconTransformation(origin = {0, -100}, extent = {{-16, -16}, {16, 16}}, rotation = 90)));

  protected
    final parameter SI.Angle standUpliftAngle = standTippingMoment/standRotationalStiffness
      "Base rotation angle at which the stand reaches standTippingMoment and lifts off";
    final parameter SI.RotationalSpringConstant groundStopStiffness = 8.4e6
      "Contact stiffness of the plaza pavement when the tree falls to groundStopAngle";
    final parameter SI.RotationalDampingConstant groundStopDamping = 2.1e6
      "Contact damping of the plaza pavement when the tree falls to groundStopAngle";
    SI.DimensionlessRatio restoreFactor
      "Remaining restoring fraction of the stand (1 seated, 0 past standCriticalAngle)";
    SI.Torque groundStopTorque
      "Pavement stop torque arresting the tree at groundStopAngle";

    final parameter SI.Length tierDiameter[nStoreys] =
      {7.8 - 6.6*(i - 1)/max(1, nStoreys - 1) for i in 1:nStoreys}
      "Base diameter of each green foliage cone tier";
    final parameter SI.Length tierConeHeight[nStoreys] =
      {if i < nStoreys then 1.55*tierHeight else 1.7*tierHeight for i in 1:nStoreys}
      "Overlapping height of each foliage cone tier";
    final parameter SI.DimensionlessRatio tierTopRatio[nStoreys] =
      {if i < nStoreys then 0.28 - 0.16*(i - 1)/max(1, nStoreys - 1) else 0.0 for i in 1:nStoreys}
      "Top-to-bottom diameter ratio of each foliage cone";
    final parameter Integer tierColors[nStoreys, 3] =
      {if mod(i, 2) == 1 then {20, 96, 48} else {30, 124, 64} for i in 1:nStoreys}
      "Alternating evergreen RGB colors for foliage tiers";
    final parameter SI.Length baubleDiameter = 0.46
      "Diameter of visible Christmas ornament spheres on all 12 tiers";

    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape pad(
      shapeType = "cylinder",
      lengthDirection = {0, 0, 1},
      widthDirection = {1, 0, 0},
      r_shape = {0, 0, -0.35},
      length = 0.35,
      width = 6.4,
      height = 6.4,
      r = frame.frame_ground.r_0,
      R = frame.frame_ground.R,
      color = {232, 240, 248},
      specularCoefficient = 0.2) if world.enableAnimation
      "Ballasted base stand tilting with the tree";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape trunk(
      shapeType = "cylinder",
      lengthDirection = {0, 0, 1},
      widthDirection = {1, 0, 0},
      r_shape = {0, 0, 0},
      length = 1.6,
      width = 1.25,
      height = 1.25,
      r = frame.frame_ground.r_0,
      R = frame.frame_ground.R,
      color = {101, 67, 33},
      specularCoefficient = 0.2) if world.enableAnimation
      "Brown tree trunk";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape foliage[nStoreys](
      each shapeType = "cone",
      each lengthDirection = {0, 0, 1},
      each widthDirection = {1, 0, 0},
      each r_shape = {0, 0, -0.45*tierHeight},
      length = tierConeHeight,
      width = tierDiameter,
      height = tierDiameter,
      extra = tierTopRatio,
      r = {frame.frame_floor[i].r_0 for i in 1:nStoreys},
      each R = frame.frame_ground.R,
      color = tierColors,
      each specularCoefficient = 0.25) if world.enableAnimation
      "Tapered green foliage cones";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape starCore(
      shapeType = "sphere",
      lengthDirection = {1, 0, 0},
      widthDirection = {0, 1, 0},
      r_shape = {-0.28, 0, 1.35*tierHeight},
      length = 0.56,
      width = 0.56,
      height = 0.56,
      r = frame.frame_floor[nStoreys].r_0,
      R = frame.frame_ground.R,
      color = {255, 215, 45},
      specularCoefficient = 0.85) if world.enableAnimation
      "Gold star core on top of the tree";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape starRayX(
      shapeType = "box",
      lengthDirection = {1, 0, 0},
      widthDirection = {0, 1, 0},
      r_shape = {-0.8, 0, 1.35*tierHeight},
      length = 1.6,
      width = 0.18,
      height = 0.18,
      r = frame.frame_floor[nStoreys].r_0,
      R = frame.frame_ground.R,
      color = {255, 215, 45},
      specularCoefficient = 0.85) if world.enableAnimation
      "Horizontal ray of the gold star";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape starRayZ(
      shapeType = "box",
      lengthDirection = {0, 0, 1},
      widthDirection = {1, 0, 0},
      r_shape = {0, 0, 1.35*tierHeight - 0.8},
      length = 1.6,
      width = 0.18,
      height = 0.18,
      r = frame.frame_floor[nStoreys].r_0,
      R = frame.frame_ground.R,
      color = {255, 215, 45},
      specularCoefficient = 0.85) if world.enableAnimation
      "Vertical ray of the gold star";

  equation
    restoreFactor = max(0.0, 1.0 - max(0.0, abs(standJoint.phi) - standUpliftAngle)/
      (standCriticalAngle - standUpliftAngle));
    groundStopTorque = if standJoint.phi > groundStopAngle then
      groundStopStiffness*(standJoint.phi - groundStopAngle) + groundStopDamping*standJoint.w
      elseif standJoint.phi < -groundStopAngle then
      groundStopStiffness*(standJoint.phi + groundStopAngle) + groundStopDamping*standJoint.w
      else 0.0;
    standTorque.tau = -(if abs(standJoint.phi) <= standUpliftAngle then
      standRotationalStiffness*standJoint.phi + standRotationalDamping*standJoint.w
      else (sign(standJoint.phi)*standTippingMoment + standRotationalDamping*standJoint.w)*
        restoreFactor) - groundStopTorque;

    connect(frame_ground, standJoint.frame_a)
      annotation(Line(points = {{0, -80}, {0, -50}}, color = {95, 95, 95}, thickness = 0.5));
    connect(standJoint.frame_b, frame.frame_ground)
      annotation(Line(points = {{0, -30}, {0, -10}}, color = {95, 95, 95}, thickness = 0.5));
    connect(standTorque.flange, standJoint.axis)
      annotation(Line(points = {{-24, -40}, {-10, -40}}, color = {0, 0, 0}, thickness = 0.5));
    connect(standTorque.support, standJoint.support)
      annotation(Line(points = {{-34, -50}, {-34, -56}, {-16, -56}, {-16, -46}, {-10, -46}}, color = {0, 0, 0}, thickness = 0.5));

    annotation(
      Diagram(coordinateSystem(preserveAspectRatio = false, extent = {{-60, -90}, {80, 50}}, grid = {10, 10})),
      Icon(coordinateSystem(extent = {{-100, -100}, {100, 100}}), graphics = {
        Rectangle(extent = {{-14, -92}, {14, -64}}, lineColor = {101, 67, 33}, fillColor = {101, 67, 33}, fillPattern = FillPattern.Solid),
        Polygon(points = {{-72, -64}, {72, -64}, {0, 4}, {-72, -64}}, lineColor = {20, 96, 48}, fillColor = {24, 110, 56}, fillPattern = FillPattern.Solid),
        Polygon(points = {{-56, -24}, {56, -24}, {0, 42}, {-56, -24}}, lineColor = {20, 96, 48}, fillColor = {30, 124, 64}, fillPattern = FillPattern.Solid),
        Polygon(points = {{-38, 16}, {38, 16}, {0, 78}, {-38, 16}}, lineColor = {20, 96, 48}, fillColor = {36, 138, 72}, fillPattern = FillPattern.Solid),
        Ellipse(extent = {{-10, 74}, {10, 94}}, lineColor = {215, 165, 20}, fillColor = {255, 215, 45}, fillPattern = FillPattern.Solid),
        Text(extent = {{-150, 135}, {150, 105}}, textColor = {64, 64, 64}, textString = "%name")}));
  end BaseChristmasTree;

  model BareChristmasTree
    "Twelve-tier bare Christmas tree on a rocking stand without ornament TMDs"
    extends BaseChristmasTree;
  end BareChristmasTree;

  model OrnamentMTMDChristmasTree
    "Twelve-tier Christmas tree on a rocking stand with 192 weighted ornament TMDs across all tiers"
    extends BaseChristmasTree;

    //Parameters
    parameter Integer totalOrnaments = 192
      "Total number of weighted baubles distributed by branch circumference (more near base)"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.Mass singleOrnamentMass = 0.75
      "Mass of one water-ballasted outdoor bauble (192 x 0.75 kg = 144.0 kg total)"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.Mass firstModeModalMass = 1501.3
      "Coupled rocking-shear first-mode generalized mass normalized at the treetop"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.Frequency coupledFirstFrequency = 0.9946
      "Coupled rocking-shear fundamental frequency on the compliant stand (T1 = 1.01 s)"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.DimensionlessRatio minTuningRatio = 0.86
      "Lowest frequency tuning ratio in the staggered ornament MTMD band"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.DimensionlessRatio maxTuningRatio = 1.04
      "Highest frequency tuning ratio in the staggered ornament MTMD band"
      annotation(Dialog(group = "Ornament MTMD"));
    parameter SI.DimensionlessRatio ornamentDampingRatio = 0.06
      "Viscous damping ratio of each ornament hanger"
      annotation(Dialog(group = "Ornament MTMD"));

    final parameter SI.Mass tierOrnamentMass[nStoreys] =
      (totalOrnaments*singleOrnamentMass)*tierDiameter/sum(tierDiameter)
      "Lumped ornament ring mass per tier, proportional to branch circumference (heavier near base)";
    final parameter SI.DimensionlessRatio ornamentTuningRatios[nStoreys] =
      {minTuningRatio + (maxTuningRatio - minTuningRatio)*(i - 1)/max(1, nStoreys - 1)
        for i in 1:nStoreys}
      "Linearly staggered frequency tuning ratios across all 12 tiers";

    //Variables with Binding Equations
    output SI.Length maxOrnamentStroke = max(abs(ornamentTMD.relativeDisplacement))
      "Instantaneous maximum relative displacement across all 12 ornament TMD tiers";

    //Components
    StructuralDynamics.Devices.TunedMassDamper ornamentTMD[nStoreys](
      mass = tierOrnamentMass,
      each modalMass = firstModeModalMass,
      each targetFrequency = coupledFirstFrequency,
      each useDenHartogOptimum = false,
      tuningRatio = ornamentTuningRatios,
      each dampingRatio = ornamentDampingRatio,
      each animationDiameter = 0.01,
      each slider(animation = false),
      each body(animation = false))
      "Twelve lumped ornament TMD rings tapered by branch circumference (192 x 0.75 kg total)"
      annotation(Placement(transformation(extent = {{42, 0}, {62, 20}})));

  protected
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape baublePosX[nStoreys](
      each shapeType = "sphere",
      each lengthDirection = {1, 0, 0},
      each widthDirection = {0, 1, 0},
      r_shape = {{0.50*tierDiameter[i] + 0.10 - 0.5*baubleDiameter, 0, -0.55*tierHeight} for i in 1:nStoreys},
      each length = baubleDiameter,
      each width = baubleDiameter,
      each height = baubleDiameter,
      r = {ornamentTMD[i].body.frame_a.r_0 for i in 1:nStoreys},
      each R = frame.frame_ground.R,
      each color = {215, 42, 52},
      each specularCoefficient = 0.85) if world.enableAnimation
      "Active red MTMD ornaments on the +x branch tips";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape baubleNegX[nStoreys](
      each shapeType = "sphere",
      each lengthDirection = {1, 0, 0},
      each widthDirection = {0, 1, 0},
      r_shape = {{-0.50*tierDiameter[i] - 0.10 - 0.5*baubleDiameter, 0, -0.55*tierHeight} for i in 1:nStoreys},
      each length = baubleDiameter,
      each width = baubleDiameter,
      each height = baubleDiameter,
      r = {ornamentTMD[i].body.frame_a.r_0 for i in 1:nStoreys},
      each R = frame.frame_ground.R,
      each color = {255, 205, 40},
      each specularCoefficient = 0.85) if world.enableAnimation
      "Active gold MTMD ornaments on the -x branch tips";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape baublePosY[nStoreys](
      each shapeType = "sphere",
      each lengthDirection = {1, 0, 0},
      each widthDirection = {0, 1, 0},
      r_shape = {{-0.5*baubleDiameter, 0.50*tierDiameter[i] + 0.10, -0.55*tierHeight} for i in 1:nStoreys},
      each length = baubleDiameter,
      each width = baubleDiameter,
      each height = baubleDiameter,
      r = {ornamentTMD[i].body.frame_a.r_0 for i in 1:nStoreys},
      each R = frame.frame_ground.R,
      each color = {255, 205, 40},
      each specularCoefficient = 0.85) if world.enableAnimation
      "Active gold MTMD ornaments on the +y branch tips";
    Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape baubleNegY[nStoreys](
      each shapeType = "sphere",
      each lengthDirection = {1, 0, 0},
      each widthDirection = {0, 1, 0},
      r_shape = {{-0.5*baubleDiameter, -0.50*tierDiameter[i] - 0.10, -0.55*tierHeight} for i in 1:nStoreys},
      each length = baubleDiameter,
      each width = baubleDiameter,
      each height = baubleDiameter,
      r = {ornamentTMD[i].body.frame_a.r_0 for i in 1:nStoreys},
      each R = frame.frame_ground.R,
      each color = {215, 42, 52},
      each specularCoefficient = 0.85) if world.enableAnimation
      "Active red MTMD ornaments on the -y branch tips";

  equation
    for i in 1:nStoreys loop
      connect(frame.frame_floor[i], ornamentTMD[i].frame_a)
        annotation(Line(points = {{20, 10}, {42, 10}}, color = {95, 95, 95}, thickness = 0.5));
    end for;

    annotation(Icon(graphics = {
      Ellipse(extent = {{-66, -68}, {-52, -54}}, lineColor = {180, 30, 40}, fillColor = {215, 42, 52}, fillPattern = FillPattern.Solid),
      Ellipse(extent = {{52, -68}, {66, -54}}, lineColor = {215, 165, 20}, fillColor = {255, 205, 40}, fillPattern = FillPattern.Solid),
      Ellipse(extent = {{-50, -28}, {-36, -14}}, lineColor = {215, 165, 20}, fillColor = {255, 205, 40}, fillPattern = FillPattern.Solid),
      Ellipse(extent = {{36, -28}, {50, -14}}, lineColor = {180, 30, 40}, fillColor = {215, 42, 52}, fillPattern = FillPattern.Solid),
      Ellipse(extent = {{-32, 12}, {-18, 26}}, lineColor = {180, 30, 40}, fillColor = {215, 42, 52}, fillPattern = FillPattern.Solid),
      Ellipse(extent = {{18, 12}, {32, 26}}, lineColor = {215, 165, 20}, fillColor = {255, 205, 40}, fillPattern = FillPattern.Solid)}));
  end OrnamentMTMDChristmasTree;

  //Parameters
  parameter StructuralDynamics.Loads.GroundMotions.Types.RecordName earthquake =
    StructuralDynamics.Loads.GroundMotions.Types.RecordName.ElCentro1940
    "Recorded earthquake ground motion driving both shake tables"
    annotation(Dialog(group = "Seismic excitation"));
  parameter SI.Length treeSpacing = 26.0
    "Horizontal spacing between the bare tree and the MTMD tree in 3D view (clears 18 m fall)"
    annotation(Dialog(tab = "Animation"));

  //Variables with Binding Equations
  output SI.Length topSwayWithoutTMD = treeWithoutTMD.topSwayX
    "Total horizontal treetop displacement relative to the ground without MTMD";
  output SI.Length topSwayWithTMD = treeWithTMD.topSwayX
    "Total horizontal treetop displacement relative to the ground with ornament MTMD";
  output SI.Angle baseRotationWithoutTMD = treeWithoutTMD.baseRotation
    "Base rocking angle of the bare tree stand";
  output SI.Angle baseRotationWithTMD = treeWithTMD.baseRotation
    "Base rocking angle of the ornament-MTMD tree stand";
  output SI.Torque overturningMomentWithoutTMD = treeWithoutTMD.overturningMoment
    "Base overturning moment reacted by the bare tree stand";
  output SI.Torque overturningMomentWithTMD = treeWithTMD.overturningMoment
    "Base overturning moment reacted by the ornament-MTMD tree stand";
  output SI.Acceleration topAccWithoutTMD = treeWithoutTMD.topAccX
    "Absolute horizontal treetop acceleration without ornament TMDs";
  output SI.Acceleration topAccWithTMD = treeWithTMD.topAccX
    "Absolute horizontal treetop acceleration with ornament TMDs";
  output SI.Length maxOrnamentStroke = treeWithTMD.maxOrnamentStroke
    "Instantaneous maximum relative displacement across all 12 ornament TMD tiers";
  output SI.Force baseShearWithoutTMD = treeWithoutTMD.baseShearX
    "Base shear force of the bare tree";
  output SI.Force baseShearWithTMD = treeWithTMD.baseShearX
    "Base shear force of the ornament-MTMD tree";
  output SI.Acceleration groundAcceleration = groundMotion.acceleration
    "Baseline-corrected horizontal ground acceleration";
  output SI.Period fixedBasePeriod = treeWithoutTMD.fixedBasePeriod
    "Fixed-base fundamental sway period of the tree trunk alone";
  output SI.Period fundamentalPeriod = 1/treeWithTMD.coupledFirstFrequency
    "Coupled rocking-shear fundamental period on the compliant plaza stand";

  //Components
  inner StructuralDynamics.StructuralWorld world(
    enableAnimation = true,
    animateWorld = false,
    animateGravity = false,
    displacementScale = 1.0,
    deviceColor = {255, 210, 40})
    "Shared gravity field and true-scale 3D animation"
    annotation(Placement(transformation(extent = {{-100, 56}, {-80, 76}})));

  StructuralDynamics.Loads.GroundMotions.Record groundMotion(
    recordName = earthquake)
    "Recorded earthquake ground motion (El Centro 1940 by default)"
    annotation(Placement(transformation(extent = {{-100, -28}, {-76, -4}})));

  Modelica.Blocks.Sources.Constant zeroMotion(k = 0)
    "Zero transverse and vertical ground displacement"
    annotation(Placement(transformation(extent = {{-100, -64}, {-80, -44}})));

  StructuralDynamics.Supports.ShakeTable groundWithoutTMD(
    origin = {-0.5*treeSpacing, 0, 0})
    "Shake table carrying the bare Christmas tree"
    annotation(Placement(transformation(extent = {{-30, -56}, {-10, -36}})));

  StructuralDynamics.Supports.ShakeTable groundWithTMD(
    origin = {0.5*treeSpacing, 0, 0})
    "Shake table carrying the ornament-MTMD Christmas tree"
    annotation(Placement(transformation(extent = {{40, -56}, {60, -36}})));

  BareChristmasTree treeWithoutTMD
    "Twelve-tier Christmas tree on a rocking stand without ornament TMDs"
    annotation(Placement(transformation(extent = {{-40, -12}, {0, 28}})));

  OrnamentMTMDChristmasTree treeWithTMD
    "Matching 12-tier Christmas tree with 192 weighted ornament TMDs across all tiers"
    annotation(Placement(transformation(extent = {{30, -12}, {70, 28}})));

equation
  // Ground motion inputs to both shake tables (clean orthogonal routing)
  connect(groundMotion.displacement, groundWithoutTMD.displacement[1])
    annotation(Line(points = {{-74.8, -23.2}, {-62, -23.2}, {-62, -46}, {-32, -46}}, color = {0, 0, 127}, thickness = 0.5));
  connect(zeroMotion.y, groundWithoutTMD.displacement[2])
    annotation(Line(points = {{-79, -54}, {-56, -54}, {-56, -46}, {-32, -46}}, color = {0, 0, 127}, thickness = 0.5));
  connect(zeroMotion.y, groundWithoutTMD.displacement[3])
    annotation(Line(points = {{-79, -54}, {-56, -54}, {-56, -46}, {-32, -46}}, color = {0, 0, 127}, thickness = 0.5));

  connect(groundMotion.displacement, groundWithTMD.displacement[1])
    annotation(Line(points = {{-74.8, -23.2}, {-62, -23.2}, {-62, -68}, {32, -68}, {32, -46}, {38, -46}}, color = {0, 0, 127}, thickness = 0.5));
  connect(zeroMotion.y, groundWithTMD.displacement[2])
    annotation(Line(points = {{-79, -54}, {-56, -54}, {-56, -72}, {34, -72}, {34, -46}, {38, -46}}, color = {0, 0, 127}, thickness = 0.5));
  connect(zeroMotion.y, groundWithTMD.displacement[3])
    annotation(Line(points = {{-79, -54}, {-56, -54}, {-56, -72}, {34, -72}, {34, -46}, {38, -46}}, color = {0, 0, 127}, thickness = 0.5));

  // Direct vertical ground-to-tree connections
  connect(groundWithoutTMD.frame_b, treeWithoutTMD.frame_ground)
    annotation(Line(points = {{-20, -36}, {-20, -12}}, color = {95, 95, 95}, thickness = 0.5));
  connect(groundWithTMD.frame_b, treeWithTMD.frame_ground)
    annotation(Line(points = {{50, -36}, {50, -12}}, color = {95, 95, 95}, thickness = 0.5));

  annotation(
    experiment(StopTime = 20, Interval = 0.02, Tolerance = 1e-6),
    Diagram(
      coordinateSystem(preserveAspectRatio = false, extent = {{-110, -82}, {90, 86}}, grid = {10, 10}),
      graphics = {
        Text(
          extent = {{-70, 60}, {80, 76}},
          textColor = {28, 101, 52},
          fontSize = 12,
          textString = "Seismic Christmas Tree  |  Rocking Stand + Full-Height Ornament MTMD")}),
    Documentation(
      figures = {
        Figure(title = "Base tilt angle: bare tree overturning vs ornament-MTMD survival", preferred = true,
          plots = {
            Plot(x = Axis(unit = "s"), y = Axis(unit = "rad"), curves = {
              Curve(y = baseRotationWithoutTMD, legend = "Without ornament MTMD"),
              Curve(y = baseRotationWithTMD, legend = "With 192 ornament TMDs")})}),
        Figure(title = "Overturning moment and peak ornament TMD stroke",
          plots = {
            Plot(title = "Base overturning moment with MTMD", x = Axis(unit = "s"), y = Axis(unit = "N.m"), curves = {
              Curve(y = overturningMomentWithTMD, legend = "With 192 ornament TMDs")}),
            Plot(title = "Maximum ornament TMD relative stroke", x = Axis(unit = "s"), y = Axis(unit = "m"), curves = {
              Curve(y = maxOrnamentStroke, legend = "Peak ornament stroke")})})},
      info = "<html>
<h4>Seismic Christmas tree with full-height ornament TMDs on a rocking stand</h4>
<p>Compares two matching 12-tier tapered <code>ShearFrame</code> Christmas trees (18 m tall, 7.5 t total mass, 1.01 s coupled rocking-shear period) encapsulated in nested <code>BareChristmasTree</code> and <code>OrnamentMTMDChristmasTree</code> subcomponents on uplift-limited plaza stands (185 kN&middot;m uplift capacity) under <code>ElCentro1940</code>.</p>
<p>The right tree carries 192 weighted 0.75 kg baubles lumped into 12 tuned ornament rings across all 12 tiers (20.8 kg at the base down to 3.2 kg at the tip, tuning ratios 0.86 to 1.04, 6% damping). The bare tree exceeds 185 kN&middot;m and overturns to 83&deg;, while the ornament-damped tree stays upright.</p>
</html>"));
end ChristmasTreeSeismic;
