"""Stylised procedural 3D anime characters for Episode 1."""
import bpy, math, random
from lib import (PAL, mat, emit_mat, sphere, cyl, box, torus, empty, look_at)


def _c(col):
    return mat("M_" + "_".join("%.2f" % v for v in col[:3]), col)


def build_person(name, pal="ren", hair="short", dress=False, robe=False, halo=False,
                 bag=False, scale=1.0, skin_glow=0.28):
    P = PAL[pal] if isinstance(pal, str) else pal
    m_skin = mat("SK_" + name, P["skin"], 0.7, skin_glow)
    m_hair = mat("HR_" + name, P["hair"], 0.55, 0.16)
    m_eye = mat("EYE_" + name, P["eye"], 0.3, 0.35)
    m_top = mat("TOP_" + name, P["top"], 0.8, 0.22)
    m_bot = mat("BOT_" + name, P["bottom"], 0.8, 0.2)
    m_acc = mat("ACC_" + name, P["accent"], 0.45, 0.2)
    m_shoe = mat("SHOE_" + name, P["shoe"], 0.7, 0.12)
    m_dark = mat("DARK_" + name, (0.04, 0.03, 0.03), 0.5, 0.0)
    m_white = mat("WH_" + name, (0.97, 0.97, 0.97), 0.4, 0.3)

    root = empty(name + "_root")
    d = {}

    # ---- torso
    torso = empty(name + "_torso", (0, 0, 1.0), root)
    if dress or robe:
        cyl(name + "_bodice", (0, 0, 0.17), 0.125, 0.42, m_top, torso, scale=(1.0, 0.78, 1.0), verts=20)
        if robe:
            cyl(name + "_robe", (0, 0, -0.48), 0.42, 1.0, m_top, torso, scale=(1.0, 0.85, 1.0), verts=28, radius2=0.125)
            torus(name + "_hem", (0, 0, -0.97), 0.41, 0.02, m_acc, torso, scale=(1.0, 0.85, 1.0))
            box(name + "_sash", (0, 0.10, 0.12), (0.10, 0.03, 0.30), m_acc, torso)
        else:
            cyl(name + "_skirt", (0, 0, -0.42), 0.372, 0.72, m_bot, torso, scale=(1.0, 0.88, 1.0), verts=26, radius2=0.125)
            torus(name + "_hem", (0, 0, -0.77), 0.36, 0.018, m_top, torso, scale=(1.0, 0.88, 1.0))
            box(name + "_sash", (0, 0.095, 0.10), (0.09, 0.03, 0.13), m_acc, torso)
        sphere(name + "_mantle", (0, 0.0, 0.335), (0.19, 0.145, 0.075), m_acc if robe else m_top, torso)
    else:
        sphere(name + "_chest", (0, 0, 0.26), (0.185, 0.125, 0.22), m_top, torso)
        cyl(name + "_waist", (0, 0, 0.05), 0.135, 0.22, m_top, torso, scale=(1.0, 0.78, 1.0), verts=18)
        cyl(name + "_hips", (0, 0, -0.10), 0.15, 0.22, m_bot, torso, scale=(1.0, 0.82, 1.0), verts=18)
    if bag:
        box(name + "_bag", (-0.20, -0.06, 0.10), (0.10, 0.26, 0.30), mat("M_bag", (0.10, 0.12, 0.17), 0.7, 0.1), torso)
        box(name + "_strap", (0.02, 0.08, 0.30), (0.03, 0.04, 0.42), mat("M_bag", (0.10, 0.12, 0.17), 0.7, 0.1), torso, rot=(0, 0.45, 0))

    # ---- head
    hr = empty(name + "_head", (0, 0, 1.40), root)
    d["head_root"] = hr
    # parent the torso to its real shoulder height
    torso.location = (0, 0, 1.0)
    head = sphere(name + "_face", (0, 0.005, 0.17), (0.135, 0.135, 0.145), m_skin, hr, seg=28, ring=18)
    d["head"] = head
    # hair cap
    sphere(name + "_haircap", (0, -0.028, 0.19), (0.152, 0.152, 0.158), m_hair, hr, seg=24, ring=14)
    # bangs
    for i, x in enumerate((-0.085, -0.03, 0.03, 0.085)):
        sphere(name + "_bang%d" % i, (x, 0.105, 0.255 - abs(x) * 0.25), (0.045, 0.05, 0.075), m_hair, hr, seg=14, ring=8)
    if hair in ("long", "flow"):
        # back hair sheet
        sphere(name + "_hairback", (0, -0.10, -0.14), (0.155, 0.085, 0.44), m_hair, hr, seg=20, ring=14)
        cyl(name + "_hairfall", (0, -0.12, -0.48), 0.15, 0.34, m_hair, hr, scale=(1.0, 0.55, 1.0), radius2=0.07, verts=16)
        for s in (-1, 1):
            sphere(name + "_lock%d" % s, (0.135 * s, 0.045, -0.12), (0.042, 0.048, 0.30), m_hair, hr, seg=14, ring=10)
    if hair == "flow":
        # longer floating side strands for the goddess
        for s in (-1, 1):
            sphere(name + "_strand%d" % s, (0.19 * s, -0.02, -0.30), (0.05, 0.05, 0.52), m_hair, hr, seg=14, ring=10, rot=(0.1, 0.25 * s, 0))
        sphere(name + "_hairback2", (0, -0.15, -0.52), (0.20, 0.07, 0.42), m_hair, hr, seg=18, ring=12)
    if hair == "short":
        sphere(name + "_tuft", (0.03, -0.01, 0.34), (0.07, 0.07, 0.05), m_hair, hr, seg=14, ring=8)

    # face
    for s in (-1, 1):
        sphere(name + "_sclera%d" % s, (0.052 * s, 0.112, 0.165), (0.034, 0.016, 0.043), m_white, hr, seg=18, ring=10)
        sphere(name + "_iris%d" % s, (0.052 * s, 0.121, 0.162), (0.024, 0.012, 0.032), m_eye, hr, seg=18, ring=10)
        sphere(name + "_pupil%d" % s, (0.052 * s, 0.128, 0.160), (0.011, 0.007, 0.016), m_dark, hr, seg=12, ring=8)
        sphere(name + "_shine%d" % s, (0.052 * s - 0.009, 0.134, 0.176), (0.008, 0.006, 0.010), emit_mat("M_shine", (1, 1, 1), 1.2), hr, seg=10, ring=6)
        # brows
        box(name + "_brow%d" % s, (0.052 * s, 0.128, 0.215), (0.055, 0.012, 0.010), m_hair, hr, rot=(0, 0.14 * s, 0))
    sphere(name + "_nose", (0, 0.140, 0.120), (0.010, 0.012, 0.012), m_skin, hr, seg=10, ring=6)
    sphere(name + "_mouth", (0, 0.128, 0.088), (0.024, 0.010, 0.010), mat("M_mouth", (0.55, 0.22, 0.22), 0.6, 0.2), hr, seg=12, ring=6)

    if halo:
        torus(name + "_halo", (0, -0.14, 0.24), 0.21, 0.008, emit_mat("M_halo", (1.0, 0.82, 0.38), 7.0), hr, rot=(math.radians(90), 0, 0))

    # ---- arms
    for s, tag in ((-1, "L"), (1, "R")):
        a = empty(name + "_arm" + tag, (0.185 * s, 0, 1.33), root)
        ue = m_top if (dress or robe) else m_top
        cyl(name + "_armmesh" + tag, (0, 0, -0.20), 0.048, 0.36, ue, a, verts=14, radius2=0.052)
        if dress or robe:
            sphere(name + "_sleeve" + tag, (0, 0, -0.07), (0.075, 0.075, 0.11), m_top, a, seg=14, ring=8)
        if robe:
            cyl(name + "_drape" + tag, (0.02 * s, -0.02, -0.30), 0.10, 0.30, m_top, a, radius2=0.045, verts=14, scale=(1.0, 0.8, 1.0))
        sphere(name + "_hand" + tag, (0, 0, -0.41), (0.050, 0.045, 0.055), m_skin, a, seg=14, ring=8)
        d["arm" + tag] = a

    # ---- legs
    for s, tag in ((-1, "L"), (1, "R")):
        lg = empty(name + "_leg" + tag, (0.085 * s, 0, 0.92), root)
        if not robe:
            cyl(name + "_legmesh" + tag, (0, 0, -0.40), 0.060, 0.78, m_skin if dress else m_bot, lg, verts=14, radius2=0.07)
        sphere(name + "_shoe" + tag, (0, 0.035, -0.82), (0.068, 0.115, 0.055), m_shoe if not dress else m_shoe, lg, seg=14, ring=8)
        d["leg" + tag] = lg

    if bag:
        pass
    d["root"] = root
    d["torso"] = torso
    if scale != 1.0:
        root.scale = (scale, scale, scale)
    return d


def walk(d, f0, f1, stride=0.55, freq=0.55, arm_amp=0.45, leg_amp=0.55, phase=0.0, step=1):
    """Simple in-place walk cycle on the limb pivots."""
    def ang(f, off):
        return math.sin((f * freq + off + phase) * 2 * math.pi) * 0.5 + 0.5
    for f in range(f0, f1 + 1, step):
        a = math.sin((f * freq + phase) * 2 * math.pi)
        for tag, s in (("L", 1), ("R", -1)):
            d["leg" + tag].rotation_euler = (a * leg_amp * s, 0, 0)
            d["leg" + tag].keyframe_insert("rotation_euler", frame=f)
            d["arm" + tag].rotation_euler = (-a * arm_amp * s, 0, 0.08 * s)
            d["arm" + tag].keyframe_insert("rotation_euler", frame=f)


def raise_arms(d, frame, left_deg=-120, right_deg=-120, spread=0.0):
    for tag, deg in (("L", left_deg), ("R", right_deg)):
        d["arm" + tag].rotation_euler = (math.radians(deg), 0, 0)
        d["arm" + tag].keyframe_insert("rotation_euler", frame=frame)


def pose_arm(d, tag, frame, deg_x=0, deg_z=0):
    d["arm" + tag].rotation_euler = (math.radians(deg_x), 0, math.radians(deg_z))
    d["arm" + tag].keyframe_insert("rotation_euler", frame=frame)


# ----------------------------------------------------------------- props and creatures
def build_staff(name="staff"):
    root = empty(name + "_root")
    m_silver = mat("M_staff_silver", (0.82, 0.84, 0.90), 0.25, 0.25, 0.7)
    m_gold = mat("M_staff_gold", (1.0, 0.78, 0.30), 0.3, 0.3, 0.6)
    m_cry = emit_mat("M_crystal", (1.0, 0.35, 0.62), 3.5)
    cyl(name + "_shaft", (0, 0, 0.72), 0.016, 1.44, m_silver, root)
    torus(name + "_crescent", (0, 0, 1.58), 0.10, 0.016, m_gold, root, rot=(math.radians(90), 0, 0), major_seg=24)
    ic = sphere(name + "_crystal", (0, 0, 1.58), (0.055, 0.055, 0.075), m_cry, root, seg=12, ring=8)
    return dict(root=root, crystal=ic, crystal_mat=m_cry)


def build_beast(name="beast"):
    root = empty(name + "_root")
    m_fur = mat("M_beast_fur", (0.10, 0.09, 0.10), 0.9, 0.08)
    m_fur2 = mat("M_beast_fur2", (0.20, 0.17, 0.16), 0.9, 0.08)
    m_claw = mat("M_beast_claw", (0.85, 0.82, 0.75), 0.4, 0.2)
    m_eye = emit_mat("M_beast_eye", (1.0, 0.55, 0.10), 8.0)
    sphere(name + "_body", (0, -0.25, 0.78), (0.42, 0.78, 0.42), m_fur, root, seg=22, ring=14)
    sphere(name + "_chest", (0, 0.22, 0.86), (0.40, 0.42, 0.46), m_fur2, root, seg=20, ring=12)
    sphere(name + "_head", (0, 0.66, 1.02), (0.30, 0.34, 0.28), m_fur, root, seg=20, ring=12)
    sphere(name + "_snout", (0, 0.94, 0.93), (0.16, 0.22, 0.15), m_fur2, root, seg=16, ring=10)
    sphere(name + "_nose", (0, 1.12, 0.94), (0.05, 0.04, 0.04), mat("M_nose", (0.03, 0.02, 0.02), 0.4, 0), root, seg=10, ring=6)
    for s in (-1, 1):
        cyl(name + "_ear%d" % s, (0.20 * s, 0.52, 1.32), 0.11, 0.28, m_fur, root, rot=(math.radians(-20), math.radians(25 * s), 0), radius2=0.01, verts=10)
        sphere(name + "_eye%d" % s, (0.13 * s, 0.90, 1.10), (0.048, 0.030, 0.036), m_eye, root, seg=14, ring=8)
        for i in range(3):
            cyl(name + "_fang%d_%d" % (s, i), (0.08 * s + (i - 1) * 0.06, 1.02, 0.84), 0.022, 0.12, m_claw, root, rot=(math.radians(180), 0, 0), radius2=0.002, verts=8)
    for i, (x, y) in enumerate(((-0.26, 0.30), (0.26, 0.30), (-0.26, -0.70), (0.26, -0.70))):
        cyl(name + "_leg%d" % i, (x, y, 0.36), 0.10, 0.72, m_fur, root, radius2=0.13, verts=12)
        sphere(name + "_paw%d" % i, (x, y + 0.06, 0.05), (0.13, 0.20, 0.07), m_fur2, root, seg=14, ring=8)
        for c in (-1, 0, 1):
            cyl(name + "_claw%d_%d" % (i, c), (x + c * 0.06, y + 0.24, 0.045), 0.028, 0.14, m_claw, root, rot=(math.radians(-80), 0, 0), radius2=0.002, verts=8)
    for i in range(3):
        cyl(name + "_tail%d" % i, (0, -0.95 - i * 0.26, 0.90 + i * 0.12), 0.10 - i * 0.025, 0.36, m_fur, root, rot=(math.radians(-72), 0, 0), radius2=0.06 - i * 0.02, verts=10)
    return dict(root=root)


def build_goblin(name="gob", scale=1.0, seed=0):
    rng = random.Random(seed)
    P = dict(PAL["goblin"])
    P["skin"] = (0.36 + rng.uniform(-0.04, 0.05), 0.56 + rng.uniform(-0.05, 0.05), 0.24)
    d = build_person(name, pal=P, hair="short", scale=0.68 * scale)
    hr = d["head_root"]
    m_skin = mat("SK_" + name, P["skin"], 0.7, 0.26)
    m_dark = mat("M_gob_club", (0.30, 0.20, 0.12), 0.85, 0.05)
    # bald cap hides the hair look: add big ears and a long pointy nose
    for s in (-1, 1):
        cyl(name + "_ear%d" % s, (0.185 * s, -0.01, 0.22), 0.075, 0.24, m_skin, hr, rot=(0, math.radians(78 * s), 0), radius2=0.01, verts=10)
    cyl(name + "_nose", (0, 0.165, 0.125), 0.032, 0.13, m_skin, hr, rot=(math.radians(90), 0, 0), radius2=0.012, verts=10)
    # club in right hand
    club = cyl(name + "_club", (0, 0, -0.62), 0.05, 0.52, m_dark, d["armR"], radius2=0.02, verts=10)
    d["club"] = club
    d["skin"] = P["skin"]
    return d

# ----------------------------------------------------------------- small props
def build_truck():
    root = empty("truck_root")
    m_body = mat("M_truck_white", (0.86, 0.87, 0.90), 0.45, 0.22)
    m_cab = mat("M_truck_blue", (0.20, 0.32, 0.55), 0.45, 0.22)
    m_glass = mat("M_truck_glass", (0.10, 0.16, 0.22), 0.15, 0.3)
    m_tyre = mat("M_truck_tyre", (0.03, 0.03, 0.03), 0.9, 0.0)
    m_head = emit_mat("M_truck_headlight", (1.0, 0.92, 0.72), 14.0)
    # truck faces +X (driving direction)
    box("truck_cargo", (-1.25, 0, 1.55), (3.6, 2.1, 2.2), m_body, root)
    box("truck_cab", (1.35, 0, 1.25), (1.5, 2.0, 1.7), m_cab, root)
    box("truck_windshield", (2.06, 0, 1.65), (0.06, 1.7, 0.62), m_glass, root)
    for s in (-1, 1):
        sphere("truck_hl%d" % s, (2.13, 0.70 * s, 0.78), (0.07, 0.16, 0.12), m_head, root, seg=12, ring=8)
        sphere("truck_taill%d" % s, (-3.06, 0.70 * s, 0.85), (0.05, 0.14, 0.10), emit_mat("M_truck_tail", (1.0, 0.12, 0.08), 5.0), root, seg=12, ring=8)
    for x in (-2.2, -0.6, 0.9, 1.9):
        for s in (-1, 1):
            torus("truck_wheel_%s_%s" % (x, s), (x, 0.98 * s, 0.48), 0.42, 0.16, m_tyre, root, rot=(math.radians(90), 0, 0), major_seg=20, minor_seg=8)
    return dict(root=root)
