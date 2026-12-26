"""Episode 1 shot builders. Usage:
python3 shots.py --shot S05 [--frames 1 12] [--res 480x270] [--samples 10] [--outdir out]
"""
import bpy, math, random, sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from characters import *
import env as E

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 12
PI = math.pi


def begin(res, samples, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    setup_render(res, samples, exposure)
    return sc


def face_xy(root, frm, to):
    dx = to[0] - frm[0]; dy = to[1] - frm[1]
    root.rotation_euler = (0, 0, math.atan2(-dx, dy))


def fade_scale(ob, frames_vals):
    for f, v in frames_vals:
        ob.scale = v if isinstance(v, (tuple, list)) else (v, v, v)
        ob.keyframe_insert("scale", frame=f)


def burst_light(name, loc, energy, col, frames_energy):
    pl = point_light(loc, 0.0, col, 0.3, name)
    for f, e in frames_energy:
        pl.data.energy = e
        pl.data.keyframe_insert("energy", frame=f)
    return pl


# =====================================================================  S01
def shot_S01(res, samples, outdir):
    sc = begin(res, samples, -0.2)
    E.env_street()
    ren = build_person("ren", "ren", hair="short", bag=True)
    ren["root"].rotation_euler = (0, 0, -PI / 2)
    walk(ren, 1, 96, freq=0.085, leg_amp=0.55, arm_amp=0.40)
    for f in range(1, 97, 2):
        t = (f - 1) / 95.0
        x = -9.0 + 6.8 * t
        ren["root"].location = (x, 4.35, 0.14 + 0.025 * abs(math.sin(f * 0.085 * 2 * PI)))
        ren["root"].keyframe_insert("location", frame=f)
    cam = make_cam(34)
    cam_move(cam, 1, 96, lambda t: (-9.0 + 6.8 * t + 2.6, 1.2 + 0.5 * t, 1.55), lambda t: (-9.0 + 6.8 * t + 0.4, 4.6, 1.15))
    return "S01", 96


# =====================================================================  S02
def shot_S02(res, samples, outdir):
    sc = begin(res, samples, 0.35)
    E.env_street()
    area_light((4.2, 8.0, 3.4), (4.2, 7.0, 0.8), 420, (1.0, 0.80, 0.52), 2.2, "ShopLight")
    ren = build_person("ren", "ren", hair="short", bag=True)
    ren["root"].location = (4.15, 5.15, 0.14)
    pose_arm(ren, "R", 1, deg_x=-62, deg_z=-12)
    pose_arm(ren, "L", 1, deg_x=-20, deg_z=8)
    bread = sphere("held_bread", (0.06, 0.30, 1.22), (0.11, 0.09, 0.07), mat("M_bread", (0.80, 0.52, 0.22), 0.7, 0.3), ren["root"], seg=14, ring=8)
    # small nod of gratitude
    for f, a in ((1, 0.0), (34, 0.0), (42, 0.14), (52, 0.14), (62, 0.0)):
        ren["torso"].rotation_euler = (a, 0, 0)
        ren["torso"].keyframe_insert("rotation_euler", frame=f)
    keeper = build_person("keeper", "keeper", hair="short")
    keeper["root"].location = (4.2, 7.35, 0.2)
    keeper["root"].rotation_euler = (0, 0, PI)
    keeper["root"].scale = (0.95, 0.95, 0.95)
    # apron
    box("apron", (0, 0.13, 0.10), (0.26, 0.03, 0.40), mat("M_apron", (0.95, 0.94, 0.90), 0.8, 0.25), keeper["torso"])
    for f in range(1, 73, 2):
        keeper["armR"].rotation_euler = (-2.2, 0, 0.45 + 0.35 * math.sin(f * 0.30))
        keeper["armR"].keyframe_insert("rotation_euler", frame=f)
        keeper["head_root"].rotation_euler = (0.05 * math.sin(f * 0.15), 0, 0.06 * math.sin(f * 0.11))
        keeper["head_root"].keyframe_insert("rotation_euler", frame=f)
    cam = make_cam(32)
    cam_move(cam, 1, 72, lambda t: (2.5 + 0.7 * t, 2.4 + 0.8 * t, 1.5), lambda t: (4.1, 6.2, 1.38))
    return "S02", 72


# =====================================================================  S03
def shot_S03(res, samples, outdir):
    sc = begin(res, samples, 0.15)
    E.env_street()
    ren = build_person("ren", "ren", hair="short", bag=True)
    ren["root"].rotation_euler = (0, 0, 0)
    walk(ren, 1, 44, freq=0.10, leg_amp=0.5, arm_amp=0.35)
    for f in range(1, 49, 2):
        t = min(1.0, (f - 1) / 36.0)
        ren["root"].location = (13.2, -2.7 + 2.9 * t, 0.03)
        ren["root"].keyframe_insert("location", frame=f)
    tr = build_truck()
    hl = point_light((4.0, 0.0, 0.9), 500, (1.0, 0.93, 0.78), 0.5, "TruckBeam")
    for f in range(1, 49):
        x = -9.0 + 0.50 * f
        if x > 13.4:
            x = 13.4
        tr["root"].location = (x, 0.0, 0.0)
        tr["root"].keyframe_insert("location", frame=f)
        hl.location = (x + 4.2, 0.0, 0.95)
        hl.keyframe_insert("location", frame=f)
    cam = make_cam(30)
    cam_move(cam, 1, 48, lambda t: (19.2 - 0.6 * t, -2.6, 1.62), lambda t: (13.0, 0.2, 1.10))
    return "S03", 48


# =====================================================================  S04
def shot_S04(res, samples, outdir):
    sc = begin(res, samples, 0.1)
    w = world_color((0.05, 0.06, 0.10), 0.4)
    bg = w.node_tree.nodes["Background"]
    plane("road", (0, 0, 0), (30, 30, 1), mat("M_asphalt", (0.11, 0.11, 0.13), 0.85, 0.06))
    ren = build_person("ren", "ren", hair="short", bag=True)
    ren["root"].location = (13.2, 0.2, 0.02)
    ren["root"].rotation_euler = (0, 0, 0)
    # headlight glare sweeping in on the face
    key = area_light((11.6, 0.3, 1.5), (13.2, 0.2, 1.6), 60, (1.0, 0.90, 0.72), 1.2, "HeadGlare")
    for f in range(1, 25):
        t = (f - 1) / 23.0
        key.data.energy = 60 + 1800 * ease(t)
        key.data.keyframe_insert("energy", frame=f)
        bg.inputs["Strength"].default_value = 0.4 + 900 * ease(max(0.0, (t - 0.30) / 0.45))
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    cam = make_cam(58)
    cam_move(cam, 1, 24, lambda t: (13.12 + 0.10 * t, 0.92 - 0.06 * t, 1.64), lambda t: (13.2, 0.2, 1.60))
    return "S04", 24


# =====================================================================  S05, S06, S07 void
def _elaria_setup():
    E.env_void()
    el = build_person("elaria", "elaria", hair="flow", robe=True, halo=True)
    el["root"].location = (0, 0, 0.15)
    area_light((-0.3, -2.4, 2.8), (0, 0, 1.5), 380, (1.0, 0.84, 0.52), 2.2, "BackGlow")
    area_light((1.7, 3.4, 2.6), (0, 0, 1.4), 110, (1.0, 0.94, 0.86), 2.6, "Key")
    point_light((0, 0.5, 1.5), 30, (1.0, 0.86, 0.55), 0.3, "ChestGlow")
    return el


def _motes(n=34, seed=4, radius=(0.9, 2.8), zr=(0.2, 3.4), dur=72, rise=0.9, size=0.035):
    rng = random.Random(seed)
    m = emit_mat("M_mote", (1.0, 0.86, 0.5), 9.0)
    for i in range(n):
        a = rng.uniform(0, 6.28); r = rng.uniform(*radius)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.7
        z0 = rng.uniform(*zr); s = size * rng.uniform(0.6, 1.5)
        o = sphere("mote%d" % i, (x, y, z0), (s, s, s), m, seg=8, ring=5)
        ph = rng.uniform(0, 6.28)
        for f in range(1, dur + 1, 3):
            t = (f - 1) / (dur - 1)
            o.location = (x + 0.15 * math.sin(ph + t * 4), y, z0 + rise * t)
            o.keyframe_insert("location", frame=f)
            sc_ = 0.75 + 0.35 * math.sin(ph + f * 0.3)
            o.scale = (s * sc_, s * sc_, s * sc_)
            o.keyframe_insert("scale", frame=f)


def shot_S05(res, samples, outdir):
    sc = begin(res, samples, -0.35)
    el = _elaria_setup()
    for f in range(1, 73, 3):
        t = (f - 1) / 71.0
        el["root"].location = (0, 0, 0.15 + 0.35 * ease(t))
        el["root"].keyframe_insert("location", frame=f)
    _motes(dur=72)
    cam = make_cam(32)
    cam_move(cam, 1, 72, lambda t: (0.0 + 0.4 * math.sin(t * 1.2), 7.6 - 3.8 * ease(t), 2.1 - 0.45 * ease(t)), lambda t: (0, 0, 1.25 + 0.1 * t))
    return "S05", 72


def shot_S06(res, samples, outdir):
    sc = begin(res, samples, -0.35)
    el = _elaria_setup()
    for f in range(1, 73, 3):
        t = (f - 1) / 71.0
        el["root"].location = (0, 0, 0.42)
        el["root"].keyframe_insert("location", frame=f)
        el["head_root"].rotation_euler = (0.03 * math.sin(f * 0.10), 0, 0.06 * math.sin(f * 0.07))
        el["head_root"].keyframe_insert("rotation_euler", frame=f)
    _motes(n=26, seed=7, radius=(0.8, 2.2), zr=(0.4, 3.0), dur=72, rise=0.6, size=0.028)
    cam = make_cam(44)
    def loc(t):
        a = -0.42 + 0.42 * t
        r = 3.3 - 0.3 * t
        return (r * math.sin(a), r * math.cos(a), 1.75 + 0.1 * t)
    cam_move(cam, 1, 72, loc, lambda t: (0, 0, 1.80))
    return "S06", 72


def shot_S07(res, samples, outdir):
    sc = begin(res, samples, 0.2)
    E.env_void()
    ren = build_person("ren", "ren_world", hair="short")
    ren["root"].location = (0, 0, 0.15)
    area_light((-1.4, 2.0, 2.6), (0, 0, 1.8), 320, (1.0, 0.80, 0.42), 1.8, "GoldKey")
    area_light((1.4, -1.2, 2.6), (0, 0, 1.8), 260, (1.0, 0.90, 0.70), 1.6, "Rim")
    for f, a in ((1, -0.18), (20, -0.18), (34, -0.02), (72, 0.0)):
        ren["head_root"].rotation_euler = (a, 0, 0.10)
        ren["head_root"].keyframe_insert("rotation_euler", frame=f)
    veil = sphere("veil", (0, 0.0, 1.6), (0.02, 0.02, 0.02), emit_mat("M_veil", (1.0, 0.9, 0.68), 30.0), seg=20, ring=12)
    for f in range(1, 73, 2):
        t = (f - 1) / 71.0
        s = 0.02 + 4.2 * max(0.0, (t - 0.60) / 0.40) ** 2.2
        veil.scale = (s, s, s)
        veil.location = (0, 0.9 + 0.6 * t, 1.55)
        veil.keyframe_insert("scale", frame=f)
        veil.keyframe_insert("location", frame=f)
    cam = make_cam(52)
    cam_move(cam, 1, 72, lambda t: (0.30, 1.32 + 0.10 * t, 1.98), lambda t: (0.0, 0.02, 1.85))
    return "S07", 72


# =====================================================================  S08
def shot_S08(res, samples, outdir):
    sc = begin(res, samples, 0.2)
    ev = E.env_forest(stream=True)
    zf = ev["zf"]
    ren = build_person("ren", "ren_world", hair="short")
    root = ren["root"]
    z0 = zf(0, -1.2)
    for f in range(1, 97, 2):
        t = (f - 1) / 95.0
        if f < 34:
            root.location = (0, -1.2, z0 + 0.18)
            root.rotation_euler = (math.radians(-82), 0, 0)
        elif f < 70:
            tt = ease((f - 34) / 36.0)
            root.location = (0, -1.2, z0 + 0.18 * (1 - tt) + 0.02)
            root.rotation_euler = (math.radians(-82 + 82 * tt), 0, 0)
        else:
            root.location = (0, -1.2, z0 + 0.02)
            root.rotation_euler = (0, 0, 0)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    cam = make_cam(26)
    cam_move(cam, 1, 96, lambda t: (4.2 - 1.0 * t, 2.8 - 2.8 * ease(t), 4.9 - 3.3 * ease(t)),
             lambda t: (0.0, 4.2 - 4.6 * ease(t), 0.35 + 0.55 * ease(t)))
    return "S08", 96


# =====================================================================  S09
def shot_S09(res, samples, outdir):
    sc = begin(res, samples, 0.25)
    ev = E.env_forest(stream=True)
    zf = ev["zf"]
    ren = build_person("ren", "ren_world", hair="short")
    root = ren["root"]
    root.location = (0.6, 3.0, zf(0.6, 3.0) - 0.28)
    root.rotation_euler = (0, 0, 0.15)
    # hanging glowing fruit on a low branch
    cyl("fruit_branch", (1.15, 3.55, zf(1.15, 3.55) + 1.25), 0.025, 0.9, mat("M_fr_branch", (0.25, 0.16, 0.10), 0.85, 0.08), rot=(0.9, 0.2, 0))
    fruit = sphere("fruit", (1.15, 3.5, zf(1.15, 3.5) + 0.92), (0.10, 0.10, 0.11), emit_mat("M_fruit", (1.0, 0.52, 0.20), 1.6), seg=14, ring=8)
    point_light((1.15, 3.45, zf(1.15, 3.5) + 0.95), 14, (1.0, 0.55, 0.25), 0.1, "FruitGlow")
    # acting: drink, taste fruit, hear the growl
    for f, la, ra, hx, hz in ((1, 0, 0, 0, 0.0), (14, -78, -78, 0.30, 0.0), (26, -78, -78, 0.30, 0.0), (34, -10, -10, 0.0, 0.0),
                              (44, -15, -72, -0.05, -0.35), (56, -20, -112, -0.05, -0.35), (64, -15, -30, 0.0, 0.0),
                              (72, -10, -15, 0.0, 0.55)):
        for tag, deg in (("L", la), ("R", ra)):
            ren["arm" + tag].rotation_euler = (math.radians(deg), 0, 0.10 if tag == "L" else -0.10)
            ren["arm" + tag].keyframe_insert("rotation_euler", frame=f)
        ren["head_root"].rotation_euler = (hx, 0, hz)
        ren["head_root"].keyframe_insert("rotation_euler", frame=f)
    cam = make_cam(40)
    cam_move(cam, 1, 72, lambda t: (2.85 - 0.35 * t, 1.75 + 0.25 * t, zf(2.8, 1.8) + 0.95), lambda t: (0.75, 3.35, zf(0.7, 3.3) + 0.78))
    return "S09", 72


# =====================================================================  S10
def shot_S10(res, samples, outdir):
    sc = begin(res, samples, 0.2)
    ev = E.env_forest(stream=False)
    zf = ev["zf"]
    beast = build_beast()
    br = beast["root"]
    br.rotation_euler = (0, 0, PI)
    for f in range(1, 73, 2):
        t = (f - 1) / 71.0
        y = 5.6 - 3.3 * ease(min(1.0, t * 1.8)) + 0.10 * ease(max(0.0, (t - 0.55) / 0.45))
        z = zf(0.6, y) + 0.03 * abs(math.sin(f * 0.35)) + 0.10 * ease(max(0.0, (t - 0.55) / 0.45))
        br.location = (0.6, y, z)
        br.keyframe_insert("location", frame=f)
    # foreground framing bushes
    mb = mat("M_bush", (0.16, 0.36, 0.12), 0.85, 0.12)
    for i, (x, y, s) in enumerate(((-1.6, -2.6, 0.55), (2.3, -2.9, 0.65), (-0.2, -3.1, 0.45))):
        sphere("fg_bush%d" % i, (x, y, zf(x, y) + s * 0.4), (s, s, s * 0.7), mb, seg=12, ring=8)
    cam = make_cam(42)
    cam_move(cam, 1, 72, lambda t: (0.25 + 0.2 * t, -4.4 + 1.6 * ease(t), zf(0.3, -3.6) + 1.25), lambda t: (0.6, 2.6, zf(0.6, 2.4) + 1.0))
    return "S10", 72


# =====================================================================  S11
def shot_S11(res, samples, outdir):
    sc = begin(res, samples, 0.2)
    ev = E.env_forest(stream=False)
    zf = ev["zf"]
    # climb tree on the run path
    E.tree("climb_tree", (2.9, -1.1, zf(2.9, -1.1)), height=8.5, spread=1.1, seed=301, blobs=8)
    ren = build_person("ren", "ren_world", hair="short")
    root = ren["root"]
    for f in range(1, 97, 2):
        if f <= 36:
            t = (f - 1) / 35.0
            x = -6.6 + 8.9 * t
            root.location = (x, -1.1, zf(x, -1.1) + 0.06 * abs(math.sin(f * 0.55)))
            root.rotation_euler = (0.12, 0, -PI / 2)
        elif f <= 74:
            t = ease((f - 36) / 38.0)
            x = 2.3 + 0.35 * t
            root.location = (x, -1.0, zf(2.3, -1.0) + 2.15 * t)
            root.rotation_euler = (0.18, 0, math.radians(-90 + 60 * t))
        else:
            root.location = (2.62, -0.95, zf(2.3, -1.0) + 2.15)
            root.rotation_euler = (0.10, 0, math.radians(-25))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    walk(ren, 1, 36, freq=0.20, leg_amp=0.85, arm_amp=0.75)
    for f in range(36, 78, 2):
        a = math.sin(f * 0.75)
        ren["armL"].rotation_euler = (-2.3 - 0.5 * a, 0, 0); ren["armL"].keyframe_insert("rotation_euler", frame=f)
        ren["armR"].rotation_euler = (-2.3 + 0.5 * a, 0, 0); ren["armR"].keyframe_insert("rotation_euler", frame=f)
        ren["legL"].rotation_euler = (-0.5 * a, 0, 0); ren["legL"].keyframe_insert("rotation_euler", frame=f)
        ren["legR"].rotation_euler = (0.5 * a, 0, 0); ren["legR"].keyframe_insert("rotation_euler", frame=f)
    for f in range(78, 97, 2):
        ren["armL"].rotation_euler = (-1.5, 0, 0); ren["armL"].keyframe_insert("rotation_euler", frame=f)
        ren["armR"].rotation_euler = (-1.5, 0, 0); ren["armR"].keyframe_insert("rotation_euler", frame=f)
    for f, a in ((78, 0.0), (88, 0.35), (96, 0.35)):
        ren["head_root"].rotation_euler = (0.05, 0, a); ren["head_root"].keyframe_insert("rotation_euler", frame=f)
    beast = build_beast()
    br = beast["root"]
    for f in range(1, 97, 2):
        if f <= 46:
            t = (f - 1) / 45.0
            x = -9.5 + 11.0 * t
            y = -1.05
            br.location = (x, y, zf(x, y) + 0.14 * abs(math.sin(f * 0.55)))
            br.rotation_euler = (0, 0, -PI / 2)
        elif f <= 74:
            tt = ease((f - 46) / 28.0)
            br.location = (1.5, -0.8, zf(1.5, -0.8) + 0.22 * tt + 0.06 * abs(math.sin(f * 0.4)))
            br.rotation_euler = (math.radians(-26) * tt, 0, -PI / 2 - 0.3 * tt)
        else:
            br.location = (1.55, -0.75, zf(1.5, -0.8) + 0.22 + 0.05 * abs(math.sin(f * 0.4)))
            br.rotation_euler = (math.radians(-26) + 0.06 * math.sin(f * 0.6), 0, -PI / 2 - 0.3)
        br.keyframe_insert("location", frame=f)
        br.keyframe_insert("rotation_euler", frame=f)
    cam = make_cam(26)
    def cl(t):
        if t < 0.45:
            tt = t / 0.45
            return (-6.0 + 8.2 * tt, -4.9, zf(-5.4, -4.5) + 1.35)
        tt = (t - 0.45) / 0.55
        return (2.2 + 1.0 * ease(tt), -4.7 + 0.4 * ease(tt), zf(-5.4, -4.5) + 1.35 + 0.35 * ease(tt))
    def ct(t):
        if t < 0.45:
            tt = t / 0.45
            return (-6.6 + 8.9 * tt, -1.1, 1.05)
        tt = ease((t - 0.45) / 0.55)
        return (2.6 - 1.0 * tt, -0.95, 2.65 - 0.55 * tt)
    cam_move(cam, 1, 96, cl, ct)
    return "S11", 96


# =====================================================================  S12
def _camp_actors(free=False):
    d = {}
    er = build_person("ereya", "ereya", hair="long", dress=True)
    d["er"] = er
    st = build_staff("staff")
    d["st"] = st
    gobs = []
    for i in range(4):
        gobs.append(build_goblin("gob%d" % i, seed=i + 2))
    d["gobs"] = gobs
    return d


def shot_S12(res, samples, outdir):
    sc = begin(res, samples, 0.22)
    ev = E.env_clearing()
    ex, ey = ev["pole"]
    d = _camp_actors()
    er = d["er"]; st = d["st"]
    er["root"].location = (ex, ey - 0.30, 0.03)
    er["root"].rotation_euler = (0, 0, PI)
    for tag in ("L", "R"):
        er["arm" + tag].rotation_euler = (math.radians(38), 0, math.radians(-12 if tag == "L" else 12))
    # ropes around her and the pole
    m_rope = mat("M_rope", (0.72, 0.62, 0.42), 0.9, 0.1)
    for k in range(3):
        torus("bind%d" % k, (ex, ey - 0.12, 1.02 + k * 0.11), 0.185, 0.030, m_rope, scale=(1.0, 1.3, 1.0))
    st["root"].location = (3.55, 1.35, 0.16)
    st["root"].rotation_euler = (PI / 2, 0, 0.55)
    # goblins hopping around her
    spots = ((0.85, 3.45, 0.0), (3.35, 3.35, 2.2), (0.55, 2.15, 4.0), (3.25, 1.95, 1.2))
    for i, g in enumerate(d["gobs"]):
        gx, gy, ph = spots[i]
        face_xy(g["root"], (gx, gy), (ex, ey))
        for f in range(1, 85, 2):
            t = (f - 1) / 83.0
            hop = abs(math.sin(f * 0.45 + ph))
            g["root"].location = (gx + 0.15 * math.sin(f * 0.2 + ph), gy, 0.05 + 0.16 * hop)
            g["root"].keyframe_insert("location", frame=f)
            g["armR"].rotation_euler = (-0.6 - 0.5 * hop, 0, 0.2)
            g["armR"].keyframe_insert("rotation_euler", frame=f)
    # Ereya struggles
    for f in range(1, 85, 3):
        er["torso"].rotation_euler = (0.05 * math.sin(f * 0.3), 0.08 * math.sin(f * 0.22), 0)
        er["torso"].keyframe_insert("rotation_euler", frame=f)
    # Ren peeking from the bush
    ren = build_person("ren", "ren_world", hair="short")
    ren["root"].location = (-4.15, 0.55, -0.12)
    face_xy(ren["root"], (-4.15, 0.55), (ex, ey))
    for f in range(1, 85, 3):
        ren["root"].location = (-4.15, 0.55, -0.12 + 0.03 * math.sin(f * 0.2))
        ren["root"].keyframe_insert("location", frame=f)
    # fire light flicker
    fl = ev["fire_light"]
    for f in range(1, 85, 2):
        fl.data.energy = 170 + 50 * math.sin(f * 0.7) + 25 * math.sin(f * 1.9)
        fl.data.keyframe_insert("energy", frame=f)
        ev["flame_root"].scale = (1 + 0.10 * math.sin(f * 0.8), 1 + 0.10 * math.cos(f * 0.6), 1 + 0.16 * math.sin(f * 1.1))
        ev["flame_root"].keyframe_insert("scale", frame=f)
    cam = make_cam(30)
    cam_move(cam, 1, 84, lambda t: (-8.2 + 9.0 * ease(t), -6.6 + 0.9 * t, 2.45 - 0.75 * ease(t)),
             lambda t: (-1.4 + 3.4 * ease(t), 1.8 + 0.6 * t, 0.85 + 0.15 * t))
    return "S12", 84


# =====================================================================  S13
def shot_S13(res, samples, outdir):
    sc = begin(res, samples, 0.22)
    ev = E.env_clearing()
    ex, ey = ev["pole"]
    d = _camp_actors()
    er = d["er"]; st = d["st"]
    er["root"].location = (ex, ey - 0.30, 0.03)
    er["root"].rotation_euler = (0, 0, PI)
    for tag in ("L", "R"):
        er["arm" + tag].rotation_euler = (math.radians(38), 0, math.radians(-12 if tag == "L" else 12))
    m_rope = mat("M_rope", (0.72, 0.62, 0.42), 0.9, 0.1)
    ropes = [torus("bind%d" % k, (ex, ey - 0.12, 1.02 + k * 0.11), 0.185, 0.030, m_rope, scale=(1.0, 1.3, 1.0)) for k in range(3)]
    st["root"].rotation_euler = (PI / 2, 0, 0.55)
    for f in range(1, 31, 2):
        st["root"].location = (3.55, 1.45, 0.16)
        st["root"].keyframe_insert("location", frame=f)
    # stone flight to the cooking pot
    stone = sphere("stone", (-3.9, 0.85, 1.10), (0.07, 0.07, 0.07), mat("M_stone_proj", (0.5, 0.5, 0.5), 0.9, 0.1), seg=10, ring=6)
    for f in range(1, 11):
        t = (f - 1) / 9.0
        stone.location = (lerp(-3.9, -1.5, t), lerp(0.85, 3.55, t), lerp(1.10, 0.75, t) + 1.0 * math.sin(t * PI))
        stone.keyframe_insert("location", frame=f)
    # bang at the pot
    flash = sphere("bang", (-1.5, 3.55, 0.85), (0.01, 0.01, 0.01), emit_mat("M_bang", (1.0, 0.82, 0.4), 30.0), seg=12, ring=8)
    for f, s in ((1, 0.01), (10, 0.01), (12, 0.55), (16, 0.02)):
        flash.scale = (s, s, s); flash.keyframe_insert("scale", frame=f)
    burst_light("BangLight", (-1.5, 3.55, 1.0), 0, (1.0, 0.75, 0.4), ((1, 0), (10, 0), (12, 500), (18, 0)))
    # goblins near the pot: jump at the bang, then run at the bush
    for i, g in enumerate(d["gobs"][:3]):
        gx, gy = ((0.4, 4.1), (3.0, 3.9), (0.2, 2.5))[i]
        for f in range(1, 73, 2):
            if f < 10:
                face_xy(g["root"], (gx, gy), (ex, ey))
                g["root"].location = (gx, gy, 0.05 + 0.10 * abs(math.sin(f * 0.5 + i)))
            elif f < 44:
                t = (f - 10) / 34.0
                gx2 = lerp(gx, -3.6 + i * 0.5, ease(t)); gy2 = lerp(gy, 1.0 + i * 0.5, ease(t))
                face_xy(g["root"], (gx2, gy2), (-4.2, 0.6))
                g["root"].location = (gx2, gy2, 0.05 + 0.14 * abs(math.sin(f * 0.85 + i)))
            else:
                gx2 = -3.6 + i * 0.5 + 0.02 * (f - 44); gy2 = 1.0 + i * 0.5
                g["root"].location = (gx2, gy2, 0.05 + 0.05 * abs(math.sin(f * 0.5 + i)))
            g["root"].keyframe_insert("location", frame=f)
            g["root"].keyframe_insert("rotation_euler", frame=f)
        g["armR"].rotation_euler = (-1.0, 0, 0.2)
    # Ren throws, then darts in, then crouches
    ren = build_person("ren", "ren_world", hair="short")
    rr = ren["root"]
    for f in range(1, 73, 2):
        if f < 10:
            rr.location = (-4.0, 0.6, 0.0)
            face_xy(rr, (-4.0, 0.6), (-1.5, 3.55))
            ren["armR"].rotation_euler = (math.radians(-1.0 * min(1.0, f / 6.0) * 150), 0, 0)
        elif f < 28:
            t = ease((f - 10) / 18.0)
            x = lerp(-4.0, 3.0, t); y = lerp(0.6, 1.75, t)
            rr.location = (x, y, 0.05 + 0.06 * abs(math.sin(f * 0.9)))
            face_xy(rr, (x, y), (x + 1.0, y - 0.35))
            ren["armR"].rotation_euler = (0.6 * math.sin(f * 0.9), 0, 0)
        else:
            rr.location = (3.0, 1.75, 0.03)
            face_xy(rr, (3.0, 1.75), (ex, ey))
            ren["armR"].rotation_euler = (math.radians(-30), 0, 0)
        rr.keyframe_insert("location", frame=f)
        rr.keyframe_insert("rotation_euler", frame=f)
        ren["armR"].keyframe_insert("rotation_euler", frame=f)
    walk(ren, 10, 28, freq=0.30, leg_amp=0.9, arm_amp=0.2)
    # staff slides over to Ereya, then rises to her hands and the crystal ignites
    for f in range(31, 49, 2):
        t = ease((f - 31) / 17.0)
        st["root"].location = (lerp(3.55, ex, t), lerp(1.45, ey - 0.42, t), 0.16 + 0.05 * math.sin(t * PI))
        st["root"].keyframe_insert("location", frame=f)
    for f in range(49, 73, 2):
        t = ease((f - 49) / 23.0)
        st["root"].location = (ex, ey - 0.42, lerp(0.16, 1.02, t))
        st["root"].rotation_euler = (math.radians(90 * (1 - t)), 0, 0.55 * (1 - t))
        st["root"].keyframe_insert("location", frame=f)
        st["root"].keyframe_insert("rotation_euler", frame=f)
    cry = bpy.data.materials["M_crystal"]
    es = cry.node_tree.nodes["Emission"].inputs["Strength"]
    for f, v in ((48, 3.5), (60, 8.0), (72, 16.0)):
        es.default_value = v
        es.keyframe_insert("default_value", frame=f)
    burst_light("CrystalGlow", (ex, ey - 0.42, 1.58), 0, (1.0, 0.35, 0.65), ((48, 0), (58, 60), (72, 220)))
    # ropes are cut free as she takes the staff
    for r in ropes:
        for f, s in ((1, 1.0), (54, 1.0), (56, 0.0)):
            r.scale = (s, 1.3 * s, 1.0 * s); r.keyframe_insert("scale", frame=f)
    for f in range(1, 73, 3):
        er["torso"].rotation_euler = (0.05 * math.sin(f * 0.3), 0.06 * math.sin(f * 0.22), 0)
        er["torso"].keyframe_insert("rotation_euler", frame=f)
    fl = ev["fire_light"]
    for f in range(1, 73, 2):
        fl.data.energy = 170 + 50 * math.sin(f * 0.7)
        fl.data.keyframe_insert("energy", frame=f)
    cam = make_cam(34)
    cam_move(cam, 1, 72, lambda t: (0.2 + 0.5 * t, -2.1 + 0.55 * ease(t), 1.35), lambda t: (1.55, 2.35, 0.88))
    return "S13", 72


# =====================================================================  S14
def shot_S14(res, samples, outdir):
    sc = begin(res, samples, 0.22)
    ev = E.env_clearing()
    ex, ey = ev["pole"]
    d = _camp_actors()
    er = d["er"]; st = d["st"]
    er["root"].location = (ex, ey - 0.25, 0.03)
    er["root"].rotation_euler = (0, 0, PI)
    st["root"].location = (ex + 0.42, ey - 0.55, 0.45)
    for f, arm in ((1, 0), (10, -125), (36, -125), (48, -20), (84, -15)):
        er["armR"].rotation_euler = (math.radians(arm), 0, math.radians(-10))
        er["armR"].keyframe_insert("rotation_euler", frame=f)
    er["armL"].rotation_euler = (math.radians(-160), 0, math.radians(15))
    er["armL"].keyframe_insert("rotation_euler", frame=1)
    # magic circle on the ground
    m_pink = emit_mat("M_circle_pink", (1.0, 0.35, 0.62), 6.0)
    m_gold = emit_mat("M_circle_gold", (1.0, 0.78, 0.36), 7.0)
    croot = empty("circle_root", (ex, ey - 0.15, 0.08))
    torus("c_ring1", (0, 0, 0), 1.05, 0.035, m_pink, croot, major_seg=48)
    torus("c_ring2", (0, 0, 0.01), 0.72, 0.025, m_gold, croot, major_seg=40)
    torus("c_ring3", (0, 0, 0.02), 0.36, 0.02, m_pink, croot, major_seg=32)
    for k in range(2):
        for j in range(3):
            a = k * PI / 3 + j * 2 * PI / 3
            box("c_tri%d_%d" % (k, j), (math.cos(a) * 0.52, math.sin(a) * 0.52, 0.0), (0.96, 0.035, 0.012), m_gold, croot, rot=(0, 0, a + PI / 2))
    for k in range(10):
        a = k * 2 * PI / 10
        box("c_rune%d" % k, (math.cos(a) * 0.88, math.sin(a) * 0.88, 0.0), (0.10, 0.06, 0.014), m_gold, croot, rot=(0, 0, a))
    cyl("c_glow", (0, 0, 0.005), 1.08, 0.01, emit_mat("M_circle_glow", (1.0, 0.45, 0.68), 0.9), croot, verts=40)
    for f in range(1, 85, 2):
        t = (f - 1) / 83.0
        grow = ease(min(1.0, t / 0.16))
        croot.scale = (grow * (1 + 0.04 * math.sin(f * 0.6)), grow * (1 + 0.04 * math.cos(f * 0.5)), 1.0)
        croot.rotation_euler = (0, 0, 0.7 * ease(min(1.0, t / 0.5)))
        croot.keyframe_insert("scale", frame=f)
        croot.keyframe_insert("rotation_euler", frame=f)
    for mname in ("M_circle_pink", "M_circle_gold", "M_circle_glow"):
        node = bpy.data.materials[mname].node_tree.nodes["Emission"].inputs["Strength"]
        base = {"M_circle_pink": 6.0, "M_circle_gold": 7.0, "M_circle_glow": 0.9}[mname]
        for f, k in ((1, 0.0), (14, 1.0), (26, 1.6), (34, 1.0), (56, 0.25), (84, 0.12)):
            node.default_value = base * k
            node.keyframe_insert("default_value", frame=f)
    # the burst: shock ring, flash, big pink light
    ring = torus("burst_ring", (ex, ey - 0.25, 0.9), 0.5, 0.06, emit_mat("M_burst", (1.0, 0.55, 0.75), 16.0), rot=(PI / 2, 0, 0), major_seg=44)
    for f, s in ((1, 0.01), (26, 0.01), (30, 0.6), (42, 5.5), (46, 6.0)):
        ring.scale = (s, s, s); ring.keyframe_insert("scale", frame=f)
    flash = sphere("burst_flash", (ex, ey - 0.4, 1.25), (0.01, 0.01, 0.01), emit_mat("M_flash", (1.0, 0.85, 0.8), 40.0), seg=16, ring=10)
    for f, s in ((1, 0.01), (26, 0.01), (30, 1.1), (36, 0.02)):
        flash.scale = (s, s, s); flash.keyframe_insert("scale", frame=f)
    burst_light("MagicLight", (ex, ey - 0.2, 1.6), 0, (1.0, 0.42, 0.68), ((1, 0), (14, 120), (26, 320), (30, 1800), (44, 120), (84, 30)))
    for f in range(1, 85, 2):
        st["root"].location = (ex + 0.42 + 0.05 * math.sin(f * 0.9), ey - 0.55, 0.45 + 0.4 * ease(min(1.0, (f - 1) / 12.0)))
        st["root"].keyframe_insert("location", frame=f)
    # goblins get blown backward
    spots = ((0.95, 3.45), (3.45, 3.35), (3.35, 1.95), (-0.6, 2.3))
    for i, g in enumerate(d["gobs"]):
        gx, gy = spots[i]
        face_xy(g["root"], (gx, gy), (ex, ey))
        g["root"].location = (gx, gy, 0.05)
        g["root"].keyframe_insert("location", frame=1)
        g["root"].keyframe_insert("rotation_euler", frame=1)
        for f in range(28, 62, 2):
            t = (f - 28) / 34.0
            if f < 30:
                g["root"].location = (gx, gy, 0.05); g["root"].keyframe_insert("location", frame=f); continue
            tt = (f - 30) / 14.0
            if tt <= 1.0:
                fly = ease(tt)
                fx = gx + (1.8 if gx > ex else -1.6) * fly + (2.6 if i % 2 else 0.5) * fly
                fy = gy + (4.2 + i * 0.4) * fly
                g["root"].location = (fx, fy, 0.05 + 1.25 * math.sin(tt * PI))
                g["root"].rotation_euler = (2.6 * tt, 0.5 * tt * (1 if i % 2 else -1), math.atan2(-(fx - gx), fy - gy))
            else:
                run = (f - 44) / 18.0
                fx = gx + (1.8 if gx > ex else -1.6) + (2.6 if i % 2 else 0.5) + 0.9 * run
                fy = gy + (4.2 + i * 0.4) + 1.4 * run
                g["root"].location = (fx, fy, 0.05 + 0.16 * abs(math.sin(f * 0.9 + i)))
                g["root"].rotation_euler = (0, 0, math.atan2(-(fx - gx), fy - gy))
            g["root"].keyframe_insert("location", frame=f)
            g["root"].keyframe_insert("rotation_euler", frame=f)
    # Ren crouched behind the cart, watching
    ren = build_person("ren", "ren_world", hair="short")
    ren["root"].location = (3.05, 0.75, -0.05)
    face_xy(ren["root"], (3.05, 0.75), (ex, ey))
    ren["armL"].rotation_euler = (-0.9, 0, 0.3); ren["armR"].rotation_euler = (-0.9, 0, -0.3)
    for f in range(1, 85, 3):
        ren["root"].location = (3.05, 0.75, -0.05 + 0.04 * math.sin(f * 0.3))
        ren["root"].keyframe_insert("location", frame=f)
    cam = make_cam(30)
    cam_move(cam, 1, 84, lambda t: (2.0 - 0.4 * ease(t), -5.0 + 2.3 * ease(t), 1.55 - 0.25 * ease(t)), lambda t: (1.95, 2.15, 0.95))
    return "S14", 84


# =====================================================================  S15
def shot_S15(res, samples, outdir):
    sc = begin(res, samples, 0.28)
    ev = E.env_clearing()
    er = build_person("ereya", "ereya", hair="long", dress=True)
    ren = build_person("ren", "ren_world", hair="short")
    st = build_staff("staff")
    er["root"].location = (2.35, 2.2, 0.03)
    ren["root"].location = (1.1, 1.6, 0.03)
    face_xy(er["root"], (2.35, 2.2), (1.1, 1.6))
    face_xy(ren["root"], (1.1, 1.6), (2.35, 2.2))
    st["root"].location = (2.62, 1.98, 0.05)
    # Ren raises his hands, then lowers them
    for f, a, z in ((1, -145, 0.35), (18, -145, 0.35), (30, -12, -0.1), (84, -8, -0.1)):
        for tag in ("L", "R"):
            ren["arm" + tag].rotation_euler = (math.radians(a), 0, math.radians(z if tag == "L" else -z))
            ren["arm" + tag].keyframe_insert("rotation_euler", frame=f)
    # Ereya points the staff at him, then laughs, then heals
    for f, arm, cz in ((1, -100, -8), (22, -100, -8), (32, -18, -12), (40, -62, -25), (84, -62, -25)):
        er["armR"].rotation_euler = (math.radians(arm), 0, math.radians(-10))
        er["armR"].keyframe_insert("rotation_euler", frame=f)
        er["armL"].rotation_euler = (math.radians(cz), 0, math.radians(8))
        er["armL"].keyframe_insert("rotation_euler", frame=f)
    for f in range(22, 44, 2):
        h = 0.035 * abs(math.sin((f - 22) * 0.45))
        er["root"].location = (2.35, 2.2, 0.03 + h)
        er["root"].keyframe_insert("location", frame=f)
        er["head_root"].rotation_euler = (-0.10 + 0.05 * math.sin(f * 0.4), 0, 0.05)
        er["head_root"].keyframe_insert("rotation_euler", frame=f)
    for f, hz in ((1, 0.0), (50, 0.0), (62, 0.35), (84, 0.32)):
        ren["head_root"].rotation_euler = (0, 0, hz); ren["head_root"].keyframe_insert("rotation_euler", frame=f)
    # healing glow on Ren's arm
    glow = sphere("heal_glow", (1.36, 1.50, 1.16), (0.01, 0.01, 0.01), emit_mat("M_heal", (0.45, 1.0, 0.40), 4.5), seg=16, ring=10)
    for f, s in ((1, 0.01), (36, 0.01), (44, 0.105), (58, 0.09), (70, 0.02)):
        glow.scale = (s, s, s); glow.keyframe_insert("scale", frame=f)
    burst_light("HealLight", (1.36, 1.50, 1.2), 0, (0.55, 1.0, 0.45), ((1, 0), (36, 0), (46, 55), (64, 25), (72, 0)))
    cam = make_cam(44)
    cam_move(cam, 1, 84, lambda t: (1.85 - 0.1 * t, -0.65 + 0.15 * t, 1.42), lambda t: (1.78, 1.95, 1.26))
    return "S15", 84


# =====================================================================  S16
def shot_S16(res, samples, outdir):
    sc = begin(res, samples, 0.15)
    ev = E.env_kingdom()
    hillz = ev["hillz"]

    def road(t):
        x = -2.0 + 2.2 * t + 0.5 * math.sin(t * 6)
        y = -12 + 40 * t
        return x, y

    ren = build_person("ren", "ren_world", hair="short")
    er = build_person("ereya", "ereya", hair="long", dress=True)
    st = build_staff("staff")
    walk(ren, 1, 96, freq=0.085, leg_amp=0.5, arm_amp=0.35, phase=0.0)
    walk(er, 1, 96, freq=0.085, leg_amp=0.4, arm_amp=0.25, phase=0.5)
    pose_arm(er, "R", 1, deg_x=-35, deg_z=-20)
    for f in range(1, 97, 2):
        t = 0.165 + 0.145 * ((f - 1) / 95.0)
        x, y = road(t)
        z = hillz(x, y)
        x2, y2 = road(t + 0.004)
        dx, dy = x2 - x, y2 - y
        L = math.hypot(dx, dy); ang = math.atan2(-dx, dy)
        px, py = dy / L, -dx / L
        bob = 0.025 * abs(math.sin(f * 0.085 * 2 * PI))
        ren["root"].location = (x - px * 0.45, y - py * 0.45, z + 0.03 + bob)
        ren["root"].rotation_euler = (0, 0, ang)
        ren["root"].keyframe_insert("location", frame=f); ren["root"].keyframe_insert("rotation_euler", frame=f)
        er["root"].location = (x + px * 0.45, y + py * 0.45, z + 0.03 + bob)
        er["root"].rotation_euler = (0, 0, ang)
        er["root"].keyframe_insert("location", frame=f); er["root"].keyframe_insert("rotation_euler", frame=f)
        st["root"].location = (x + px * 0.95 + 0.12, y + py * 0.95, z + 0.02 + bob)
        st["root"].keyframe_insert("location", frame=f)
    cam = make_cam(24)
    z0 = hillz(-1.2, -9.5)
    cam_move(cam, 1, 96, lambda t: (-1.3 + 0.9 * ease(t), -9.5 - 6.5 * ease(t), z0 + 1.9 + 4.2 * ease(t)),
             lambda t: (-1.6 - 2.2 * ease(t), 12 + 42 * ease(t), 2.8 - 3.4 * ease(t)))
    return "S16", 96


SHOTS = {k: v for k, v in list(globals().items()) if k.startswith("shot_S")}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--frames", nargs=2, type=int, default=None)
    ap.add_argument("--res", default="480x270")
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--outdir", default=os.path.join(HERE, "frames"))
    a = ap.parse_args()
    rx, ry = [int(v) for v in a.res.split("x")]
    t0 = time.time()
    prefix, n = SHOTS["shot_" + a.shot]( (rx, ry), a.samples, a.outdir)
    f0, f1 = a.frames if a.frames else (1, n)
    linear_all()
    sc = bpy.context.scene
    sc.frame_start = 1; sc.frame_end = n
    print("BUILT", prefix, round(time.time() - t0, 1), "s", flush=True)
    render_frames(sc, f0, min(f1, n), a.outdir, prefix)
