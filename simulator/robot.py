"""Turns robot.json into a physics model. x = forward, y = left, z = up."""
import json, math, os
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
GCM = 9.80665e-5          # 1 g.cm in N.m
SUB = 5                   # physics steps per control step
DT_PHYS = 0.001
DT = SUB * DT_PHYS        # 5 ms: the controller runs at 200 Hz, as on the ESP32


def load(path=None, bumpers=None, casters=False):
    """bumpers: True or False overrides robot.json's "fitted". casters: the two ball casters for car mode, which sit in the bumpers."""
    with open(path or os.path.join(HERE, "robot.json"), encoding="utf-8") as f: c = json.load(f)
    on = c["bumpers"]["fitted"] if bumpers is None else bumpers
    c["body"] = c["body"] if on else c["body_without_bumpers"]
    if not on: c["bumpers"] = None; c["look"] = [x for x in c["look"] if x[0] != "bumpers.stl"]
    if not casters: c["casters"] = None; c["look"] = [x for x in c["look"] if x[0] != "casters.stl"]
    return c


# midphase is MuJoCo's quick test for parts that might touch. It goes wrong when sim.py moves the balance point, and then misses contacts with the floor
def xml(cfg, sliders=None, plain=True):
    r = cfg["wheel_diameter"] / 2000
    b, m = cfg.get("bumpers"), cfg["motor"]
    if b: a, tr, reach = math.radians(b["touch_angle_deg"]), b["tip_radius"] / 1000, b["reach"] / 1000
    # height of the bumper tip, from the axle, so that it meets the floor at touch_angle
    if b: tip_z = (tr - r + reach * math.sin(a)) / math.cos(a)
    w = cfg["body"]; cx, cy, cz = (v / 1000 for v in w["balance_point_mm"]); ixx, iyy, izz = (v * 1e-9 for v in w["inertia_g_mm2"])
    geoms = f'<inertial pos="{cx} {cy} {cz-r}" mass="{w["mass_g"]/1000}" diaginertia="{ixx} {iyy} {izz}"/>\n'
    rgba = lambda h: " ".join(f"{int(h[i:i+2], 16)/255:.3f}" for i in (1, 3, 5)) + " 1"
    assets = "" if plain else '<mesh name="wheel" file="wheel.stl" scale=".001 .001 .001" inertia="shell"/>'
    if not plain:
        for f, col in cfg["look"]:
            assets += f'<mesh name="{f[:-4]}" file="{f}" scale=".001 .001 .001" inertia="shell"/>'
            geoms += f'<geom type="mesh" mesh="{f[:-4]}" pos="0 0 {-r}" mass="0" contype="0" conaffinity="0" rgba="{rgba(col)}"/>\n'
    top = cfg["body_top_mm"] / 1000 - r
    ix, iy, iz = (v / 1000 for v in cfg["imu_mm"])
    if b: hw = b["half_width"] / 1000
    stall = m["stall_torque_gcm"] * GCM
    w0 = m["no_load_rpm"] * 2 * math.pi / 60
    back_emf = stall / w0
    armature = back_emf * m["rotor_time_constant_ms"] / 1000
    play = math.radians(m["gear_play_deg"]) / 2
    ww, wx, wm = cfg["wheel_width"] / 2000, cfg["wheel_centre_x"] / 1000, cfg["wheel_mass"] / 1000
    wheels = ""
    for side, s in (("left", 1), ("right", -1)):
        wheels += f'''
      <body name="shaft_{side}" pos="0 {s*wx} 0">
        <joint name="shaft_{side}" axis="0 1 0" armature="{armature}" frictionloss="{m["friction_gcm"]*GCM}"/>
        <geom type="cylinder" zaxis="0 1 0" size=".0015 .005" mass=".001" contype="0" conaffinity="0"/>
        <body name="wheel_{side}">
          <joint name="play_{side}" axis="0 1 0" range="{-play} {play}" limited="true" damping="2e-5" armature="2e-6" solreflimit=".004 1"/>
          <geom name="wheel_{side}" type="cylinder" zaxis="0 1 0" size="{r} {ww}" mass="{wm}" friction=".9 .003 .0001" rgba=".1 .1 .11 {1 if plain else 0}"/>
          {"" if plain else f'<geom type="mesh" mesh="wheel" mass="0" contype="0" conaffinity="0" rgba=".16 .16 .17 1"/><geom type="cylinder" zaxis="0 1 0" pos="0 {s*(ww-.0012)} 0" size=".0125 .0015" mass="0" contype="0" conaffinity="0" rgba=".95 .95 .93 1"/><geom type="box" pos="0 {s*(ww+.0004)} 0" size=".011 .0004 .0012" mass="0" contype="0" conaffinity="0" rgba=".95 .72 .15 1"/>'}
        </body>
      </body>'''
    tips = "" if not b else "".join(
        f'<geom name="bumper_{n}" type="capsule" zaxis="0 1 0" pos="{s*reach} 0 {tip_z}" size="{tr} {hw-tr}" mass="0" friction=".35 .003 .0001" rgba=".12 .48 .55 {1 if plain else 0}"/>'
        for n, s in (("front", 1), ("back", -1)))
    if cfg.get("casters"):      # smooth balls that slide: priority makes their own low friction count, not the floor's. They are hard, so they don't sink in
        k = cfg["casters"]; kr = k["ball_radius"] / 1000
        tips += "".join(f'<geom name="caster_{n}" type="sphere" pos="{s*k["reach"]/1000} 0 {k["gap"]/1000 + kr - r}" size="{kr}" mass="{k["mass_g"]/1000}" priority="1" solref=".004 1" friction="{k["friction"]} .003 .0001" rgba=".8 .8 .8 {1 if plain else 0}"/>' for n, s in (("front", 1), ("back", -1)))
    extra = "" if not sliders else "".join(
        f'<general name="{n}" joint="shaft_left" ctrlrange="{lo} {hi}" gainprm="0"/>' for n, (lo, hi) in sliders.items())
    # The motor turns voltage into torque and loses torque with speed, as a real DC motor does
    motors = "".join(
        f'<general name="motor_{s}" joint="shaft_{s}" ctrlrange="-12 12" gainprm="{stall/m["rated_volts"]}" biastype="affine" biasprm="0 0 {-back_emf}"/>'
        for s in ("left", "right"))
    return f'''<mujoco model="balance bot">
  <compiler meshdir="{HERE}/meshes"/>
  <option timestep="{DT_PHYS}" integrator="implicitfast" cone="elliptic" impratio="5"><flag midphase="disable"/></option>
  <visual><global offwidth="1280" offheight="720" azimuth="125" elevation="-15"/><map znear=".01"/></visual>
  <statistic extent=".25" center="0 0 .05"/>
  <asset>
    <texture name="sky" type="skybox" builtin="gradient" rgb1=".80 .86 .92" rgb2=".95 .96 .97" width="256" height="256"/>
    <texture name="tiles" type="2d" builtin="checker" rgb1=".78 .74 .68" rgb2=".72 .68 .62" width="256" height="256"/>
    {assets}
    <material name="floor" texture="tiles" texrepeat="10 10" texuniform="true"/>
  </asset>
  <worldbody>
    <light pos="0 0 2" directional="true" dir=".3 .4 -1" castshadow="true"/>
    <geom name="floor" type="plane" size="20 20 .1" material="floor" friction=".9 .003 .0001"/>
    <body name="body" pos="0 0 {r}">
      <freejoint name="base"/>
      {geoms}
      {tips}
      <geom name="top_hit" type="box" pos="0 0 {top-.004}" size=".02 .046 .004" mass="0" rgba="0 0 0 0" friction=".35 .003 .0001"/>
      <geom name="mid_hit" type="box" pos="0 0 {top*.55}" size=".03 .036 {top*.35}" mass="0" rgba="0 0 0 0" friction=".35 .003 .0001"/>
      <site name="imu" pos="{ix} {iy} {iz-r}"/>
      {wheels}
    </body>
    {cfg.get("scenery", "")}
  </worldbody>
  <actuator>{motors}{extra}</actuator>
  <sensor>
    <gyro name="gyro" site="imu"/><accelerometer name="accel" site="imu"/>
    <framequat name="quat" objtype="body" objname="body"/>
    <jointpos name="enc_l" joint="shaft_left"/><jointpos name="enc_r" joint="shaft_right"/>
    <velocimeter name="vel" site="imu"/>
  </sensor>
</mujoco>'''


def build(cfg=None, sliders=None, plain=True):
    """plain leaves out the detailed shapes, which training doesn't need."""
    return mujoco.MjModel.from_xml_string(xml(cfg or load(), sliders, plain))
