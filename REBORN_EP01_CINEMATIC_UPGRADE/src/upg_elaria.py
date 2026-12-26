"""Upgraded Elaria (Supreme Goddess) model, built by code.
Adds: sculpted anime head, layered eyes, strand hair, pleated robe, gold metal, SSS skin, halo.
Returns a dict of control empties for animation.
"""
import bpy, bmesh, math, random
from upg_lib import (pbr, emit, empty, mesh_obj, lathe, sphere, torus, tube_curve, key)

PI = math.pi


def iris_material():
    m = bpy.data.materials.new("U_elaria_iris")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-0.5, -0.5, -0.5)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    g = nt.nodes.new("ShaderNodeTexGradient")
    g.gradient_type = "SPHERICAL"
    nt.links.new(mp.outputs[0], g.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e0, e1, e2 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1], ramp.color_ramp.elements.new(0.55)
    e0.position = 0.0; e0.color = (0.95, 0.78, 0.25, 1)     # bright gold centre
    e2.position = 0.45; e2.color = (0.55, 0.33, 0.08, 1)    # amber mid
    e1.position = 1.0; e1.color = (0.10, 0.05, 0.02, 1)     # dark limbal ring
    nt.links.new(g.outputs["Fac"], ramp.inputs["Fac"])
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Specular IOR Level"].default_value = 0.8
    b.inputs["Coat Weight"].default_value = 0.6
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.85
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def build_elaria_upgraded(name="elaria"):
    rng = random.Random(11)
    M = {}
    M["skin"] = pbr("U_skin", (1.0, 0.86, 0.78), rough=0.42, sss=0.7, sss_scale=0.03, noise_var=0.035,
                    rough_var=0.06, bump_scale=70, bump_strength=0.06)
    M["hair"] = pbr("U_hair", (0.86, 0.90, 1.0), rough=0.22, aniso=0.55, coat=0.3, noise_var=0.05,
                    rough_var=0.10, bump_scale=95, bump_strength=0.35, stretch=(1, 1, 0.12),
                    emission=(0.86, 0.90, 1.0), emit_strength=0.06)
    M["hairhi"] = pbr("U_hair_hi", (1.0, 0.97, 0.88), rough=0.25, coat=0.3, noise_var=0.04,
                      bump_scale=90, bump_strength=0.25, emission=(1.0, 0.95, 0.8), emit_strength=0.12)
    M["robes"] = pbr("U_robe", (0.84, 0.82, 0.75), rough=0.74, sheen=0.55, noise_var=0.12,
                     rough_var=0.12, bump_scale=46, bump_strength=0.5, bump_detail=7.0, stretch=(1, 1, 0.35))
    M["robe_in"] = pbr("U_robe_inner", (0.62, 0.58, 0.50), rough=0.8, sheen=0.3, noise_var=0.08, bump_strength=0.35)
    M["gold"] = pbr("U_gold", (0.98, 0.76, 0.33), rough=0.24, metal=1.0, noise_var=0.07, rough_var=0.12,
                    bump_scale=44, bump_strength=0.16, coat=0.2)
    M["golde"] = emit("U_gold_emit", (1.0, 0.80, 0.40), 7.0)
    M["dark"] = pbr("U_line", (0.16, 0.11, 0.10), rough=0.55, noise_var=0.05, bump_strength=0.1)
    M["lash"] = pbr("U_lash", (0.10, 0.07, 0.07), rough=0.45, noise_var=0.05, bump_strength=0.1)
    M["white"] = pbr("U_eye_white", (0.96, 0.96, 0.98), rough=0.2, coat=0.4, sss=0.25, sss_scale=0.02, noise_var=0.02, bump_strength=0.03)
    M["lip"] = pbr("U_lip", (0.86, 0.55, 0.52), rough=0.32, sss=0.5, sss_scale=0.02, noise_var=0.03, bump_strength=0.05)
    M["pupil"] = pbr("U_pupil", (0.03, 0.02, 0.02), rough=0.2, noise_var=0.0, bump_strength=0.0)
    M["iris"] = iris_material()
    M["shine"] = emit("U_eye_shine", (1.0, 0.98, 0.92), 2.2)

    root = empty(name + "_root")
    d = {"root": root, "M": M}

    # ---------------- robe (pleated, wide hem)
    def skirt_fold(th, t):
        return (0.050 * (t ** 1.35) * math.cos(15 * th + 0.9 * math.sin(2 * th) + 0.35 * t)
                + 0.018 * (t ** 1.1) * math.cos(7 * th + 1.3 * t)
                + 0.006 * math.sin(3 * th + 4.0 * t))
    prof = []
    n = 28
    for i in range(n):
        t = i / (n - 1)
        z = 0.97 - 0.90 * t
        r = 0.135 + 0.385 * (t ** 1.55)
        prof.append((z, r))
    skirt = lathe(name + "_skirt", prof, segs=120, material=M["robes"], par=root, yscale=0.92, swirl=0.28,
                  fold=skirt_fold, subsurf=1)
    # inner skirt underside (stops seeing through)
    lathe(name + "_skirt_in", [(0.10, 0.47), (0.16, 0.30), (0.22, 0.12)], segs=48, material=M["robe_in"], par=root,
          yscale=0.92, subsurf=1)
    # hem trims (bevelled metal bands)
    torus(name + "_hem_gold", (0, 0, 0.085), 0.512, 0.016, M["gold"], par=root, scale=(1, 0.92, 1), mseg=96, nseg=10)
    torus(name + "_hem_gold2", (0, 0, 0.20), 0.455, 0.008, M["gold"], par=root, scale=(1, 0.92, 1), mseg=96, nseg=8)
    # front opening strip
    strip = lathe(name + "_front_trim", [(0.94, 0.142), (0.02, 0.50)], segs=16, material=M["robes"], par=root,
                  subsurf=1)
    strip.scale = (1.0, 0.92, 1.0)

    # ---------------- bodice
    bprof = [(0.94, 0.140), (1.02, 0.132), (1.11, 0.140), (1.20, 0.165), (1.28, 0.180), (1.36, 0.190),
             (1.42, 0.150), (1.455, 0.105)]
    bfold = lambda th, t: 0.004 * math.cos(20 * th) * math.sin(PI * t)
    lathe(name + "_bodice", bprof, segs=56, material=M["robes"], par=root, yscale=0.70, fold=bfold, subsurf=1)
    # waist sash with gold clasp
    torus(name + "_sash", (0, 0, 1.06), 0.150, 0.026, M["gold"], par=root, scale=(1, 0.72, 1.0), mseg=56, nseg=12)
    torus(name + "_sash2", (0, 0, 1.032), 0.152, 0.009, M["gold"], par=root, scale=(1, 0.74, 1), mseg=56, nseg=8)
    sphere(name + "_clasp", (0, 0.118, 1.07), (0.034, 0.020, 0.046), M["gold"], par=root, seg=20, ring=12)
    sphere(name + "_clasp_gem", (0, 0.134, 1.07), (0.016, 0.012, 0.024), M["golde"], par=root, seg=14, ring=8)
    # hanging sash tails with gold tips
    for s in (-1, 1):
        tube_curve(name + "_sashtail%d" % s, [(0.035 * s, 0.118, 1.04), (0.055 * s, 0.135, 0.86), (0.085 * s, 0.16, 0.62), (0.10 * s, 0.19, 0.40)],
                   0.026, M["robes"], par=root, radii=[1.0, 0.95, 0.85, 0.45], res=10, bevel_res=4)
        sphere(name + "_sashtip%d" % s, (0.10 * s, 0.19, 0.395), (0.022, 0.02, 0.034), M["gold"], par=root, seg=12, ring=8)

    # ---------------- shoulder mantle with pleats
    def mantle_fold(th, t):
        return 0.020 * (t ** 1.2) * math.cos(11 * th + 0.4) + 0.007 * (t ** 0.8) * math.cos(17 * th)
    mprof = [(1.455, 0.082), (1.425, 0.120), (1.37, 0.172), (1.31, 0.218), (1.27, 0.238), (1.25, 0.244)]
    lathe(name + "_mantle", mprof, segs=96, material=M["robes"], par=root, yscale=0.80, fold=mantle_fold, subsurf=1)
    torus(name + "_mantle_trim", (0, 0, 1.250), 0.245, 0.008, M["gold"], par=root, scale=(1, 0.80, 1), mseg=96, nseg=8)
    # collar
    cprof = [(1.44, 0.088), (1.48, 0.100), (1.53, 0.104)]
    lathe(name + "_collar", cprof, segs=48, material=M["robes"], par=root, yscale=0.86,
          fold=lambda th, t: 0.008 * t * math.cos(16 * th), subsurf=1)
    torus(name + "_collar_gold", (0, 0, 1.525), 0.100, 0.009, M["gold"], par=root, scale=(1, 0.86, 1), mseg=48, nseg=8)

    # ---------------- neck
    lathe(name + "_neck", [(1.44, 0.050), (1.50, 0.046), (1.57, 0.048)], segs=24, material=M["skin"], par=root, subsurf=1)

    # ---------------- head (sculpted)
    hr = empty(name + "_head", (0, 0, 1.665), root)
    d["head"] = hr
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=56, v_segments=36, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        zn = z
        # anime proportions
        x *= 0.113; y *= 0.120; z *= 0.132
        if zn < 0:
            k = (-zn) ** 1.55
            x *= (1.0 - 0.46 * k)             # taper toward soft pointed chin
            y *= (1.0 - 0.22 * k)
            y += 0.010 * k if y > 0 else 0.0  # chin pushed slightly forward
        if y > 0:
            y *= 0.93                          # flatter face plane
            # cheek softness
            ch = math.exp(-((abs(x) - 0.062) / 0.045) ** 2 - ((z + 0.035) / 0.045) ** 2)
            y += 0.006 * ch
        else:
            y *= 1.04                          # fuller back of skull
        v.co = (x, y, z)
    me = bpy.data.meshes.new(name + "_face")
    bm.to_mesh(me); bm.free()
    face = bpy.data.objects.new(name + "_face", me)
    bpy.context.scene.collection.objects.link(face)
    face.parent = hr
    me.materials.append(M["skin"])
    for p in me.polygons:
        p.use_smooth = True
    sm = face.modifiers.new("subsurf", "SUBSURF"); sm.levels = 1; sm.render_levels = 1
    d["face"] = face

    # ---------------- eyes, brows, nose, mouth (in head space)
    for s in (-1, 1):
        ex = 0.047 * s
        # eye socket white, slightly tilted almond
        sphere(name + "_eyeW%d" % s, (ex, 0.0995, 0.004), (0.0305, 0.0115, 0.034), M["white"], hr, seg=28, ring=16,
               rot=(0, 0, math.radians(8 * s)))
        # iris with layered radial gold gradient
        sphere(name + "_iris%d" % s, (ex, 0.1065, 0.001), (0.0240, 0.0075, 0.0305), M["iris"], hr, seg=28, ring=16,
               rot=(0, 0, math.radians(8 * s)))
        sphere(name + "_pupil%d" % s, (ex, 0.1115, 0.000), (0.0095, 0.0045, 0.0150), M["pupil"], hr, seg=18, ring=10)
        sphere(name + "_shineA%d" % s, (ex - 0.008, 0.1145, 0.012), (0.0062, 0.0035, 0.0072), M["shine"], hr, seg=14, ring=8)
        sphere(name + "_shineB%d" % s, (ex + 0.007, 0.1135, -0.010), (0.0030, 0.0020, 0.0034), M["shine"], hr, seg=12, ring=6)
        # upper lash line: swooping arc with outer flick
        lash_pts = [(ex - 0.034 * s, 0.101, 0.018), (ex - 0.018 * s, 0.1105, 0.036), (ex + 0.006 * s, 0.112, 0.040),
                    (ex + 0.028 * s, 0.104, 0.026), (ex + 0.042 * s, 0.094, 0.020)]
        tube_curve(name + "_lash%d" % s, lash_pts, 0.0050, M["lash"], par=hr, radii=[0.5, 1.0, 1.05, 0.85, 0.25], res=14, bevel_res=3)
        # lower lash (thin, subtle)
        low_pts = [(ex - 0.024 * s, 0.100, -0.024), (ex, 0.106, -0.034), (ex + 0.022 * s, 0.099, -0.022)]
        tube_curve(name + "_lashLow%d" % s, low_pts, 0.0022, M["lash"], par=hr, radii=[0.3, 0.9, 0.3], res=12, bevel_res=2)
        # eyelid crease line
        crease_pts = [(ex - 0.028 * s, 0.100, 0.036), (ex, 0.105, 0.054), (ex + 0.028 * s, 0.098, 0.040)]
        tube_curve(name + "_crease%d" % s, crease_pts, 0.0016, M["skin"], par=hr, radii=[0.3, 0.9, 0.3], res=10, bevel_res=2)
        # eyebrow
        brow_pts = [(ex - 0.030 * s, 0.103, 0.072), (ex - 0.005 * s, 0.110, 0.082), (ex + 0.024 * s, 0.101, 0.072)]
        tube_curve(name + "_brow%d" % s, brow_pts, 0.0034, M["hairhi"], par=hr, radii=[0.55, 1.0, 0.45], res=12, bevel_res=3)
    # nose: small soft wedge
    sphere(name + "_nose", (0, 0.112, -0.022), (0.0075, 0.012, 0.011), M["skin"], hr, seg=18, ring=12)
    sphere(name + "_noseTip", (0, 0.119, -0.032), (0.0085, 0.008, 0.006), M["skin"], hr, seg=16, ring=10)
    # mouth: gentle closed smile
    mouth_pts = [(-0.023, 0.097, -0.068), (-0.010, 0.104, -0.075), (0.010, 0.104, -0.075), (0.023, 0.097, -0.068)]
    tube_curve(name + "_mouth", mouth_pts, 0.0028, M["lip"], par=hr, radii=[0.35, 1.0, 1.0, 0.35], res=14, bevel_res=3)
    sphere(name + "_lipLow", (0, 0.1015, -0.079), (0.0155, 0.006, 0.0055), M["lip"], hr, seg=18, ring=10)
    sphere(name + "_lipUp", (0, 0.1035, -0.0705), (0.0165, 0.005, 0.0040), M["lip"], hr, seg=18, ring=10)

    # ---------------- hair (silver-white, long, flowing)
    # cap
    sphere(name + "_haircap", (0, -0.014, 0.016), (0.124, 0.127, 0.136), M["hair"], hr, seg=40, ring=24)
    sphere(name + "_haircrown", (0, -0.030, 0.060), (0.112, 0.108, 0.096), M["hair"], hr, seg=32, ring=20)
    # front fringe base so the forehead is covered by hair, not skin
    sphere(name + "_fringe", (0, 0.040, 0.098), (0.116, 0.080, 0.062), M["hair"], hr, seg=32, ring=20)
    sphere(name + "_fringe2", (0.030, 0.060, 0.082), (0.086, 0.062, 0.040), M["hair"], hr, seg=28, ring=16, rot=(0.1, 0.25, 0))
    # bangs: many tapered strands swept from a parting
    nb = 26
    for i in range(nb):
        u = i / (nb - 1)
        sx = (u - 0.5) * 2.0                   # -1..1
        part_x = 0.020 * (1 if sx > 0 else -1)
        ex = sx * 0.116 + rng.uniform(-0.008, 0.008) + 0.016 * (1 if sx > 0 else -1)
        ey = 0.111 - 0.040 * abs(sx) + rng.uniform(-0.003, 0.004)
        # bangs stop above the eyes, longer at the temples, with gaps between strands
        ez = rng.uniform(0.052, 0.090) - 0.040 * (abs(sx) ** 2) + 0.030 * (abs(sx) ** 3)
        mid = ((part_x + ex) * 0.5, 0.108, 0.140 - 0.008 * abs(sx))
        top = (part_x * 0.4 + sx * 0.02, 0.032, 0.184)
        v1 = ((part_x * 0.5 + ex * 0.42), 0.092, 0.148 - 0.018 * abs(sx))
        pts = [top, v1, mid, (ex, ey, ez)]
        r = rng.uniform(0.0055, 0.0085)
        tube_curve(name + "_bang%d" % i, pts, r, M["hair"], par=hr, radii=[0.55, 0.95, 0.85, 0.16], res=12, bevel_res=4)
    # side locks framing the face
    for s in (-1, 1):
        for j, (dx, dz, rad, flare) in enumerate(((0.000, -0.215, 0.0145, 0.030), (0.018, -0.170, 0.010, 0.018))):
            pts = [(0.108 * s, 0.030, 0.075), (0.134 * s + 0.010 * s * j, 0.062, 0.020),
                   (0.128 * s + flare * s, 0.066, -0.070), (0.114 * s + dx * s + flare * s, 0.062, -0.150),
                   (0.095 * s + dx * s + flare * 1.6 * s, 0.064, dz)]
            tube_curve(name + "_sidelock%d_%d" % (s, j), pts, rad, M["hair"], par=hr,
                       radii=[0.6, 0.95, 1.0, 0.85, 0.15], res=14, bevel_res=4)
    # back hair mass, grooved by pleats
    bh_fold = lambda th, t: 0.016 * math.sin(PI * min(1.0, t * 1.2)) * math.cos(9 * th + 0.5) + 0.006 * math.cos(19 * th + t)
    bprof2 = [(0.075, 0.092), (0.030, 0.128), (-0.050, 0.150), (-0.180, 0.156), (-0.320, 0.150),
              (-0.460, 0.132), (-0.580, 0.100), (-0.680, 0.060), (-0.740, 0.020)]
    lathe(name + "_hairback", bprof2, segs=56, material=M["hair"], par=hr, loc=(0, -0.052, 0),
          yscale=0.66, fold=bh_fold, subsurf=1)
    # flowing wind strands (own pivots so they can sway)
    d["wind_strands"] = []
    ns = 16
    for i in range(ns):
        u = i / (ns - 1)
        sx = (u - 0.5) * 0.30 + rng.uniform(-0.015, 0.015)
        sy = -0.115 + rng.uniform(-0.025, 0.015)
        sz = rng.uniform(-0.74, -0.56)
        piv = empty(name + "_wpiv%d" % i, (sx, sy, sz), hr)
        L = rng.uniform(0.30, 0.58)
        bend = rng.uniform(-0.10, 0.14)
        side = 0.55 + rng.uniform(-0.20, 0.20)
        pts = [(0, 0, 0), (0.06 * side + bend * 0.2, -0.03, -0.10 * L),
               (0.20 * side + bend, -0.05 + rng.uniform(-0.03, 0.03), -0.22 * L),
               (0.40 * side + bend * 1.3, -0.04 + rng.uniform(-0.04, 0.04), -0.28 * L),
               (0.58 * side + bend * 1.1, 0.02 + rng.uniform(-0.05, 0.05), -0.20 * L),
               (0.70 * side + bend * 0.6, 0.08 + rng.uniform(-0.06, 0.06), -0.06 * L)]
        tube_curve(name + "_wstrand%d" % i, pts, rng.uniform(0.009, 0.014), M["hair"] if i % 3 else M["hairhi"], par=piv,
                   radii=[1.0, 0.95, 0.85, 0.70, 0.45, 0.10], res=14, bevel_res=4)
        d["wind_strands"].append((piv, rng.uniform(0, 6.28), rng.uniform(0.05, 0.09)))

    # tiara / hair ornament
    tiara_pts = [(-0.092, 0.070, 0.108), (-0.050, 0.098, 0.128), (0, 0.108, 0.136), (0.050, 0.098, 0.128), (0.092, 0.070, 0.108)]
    tube_curve(name + "_tiara", tiara_pts, 0.0060, M["gold"], par=hr, radii=[0.4, 0.9, 1.0, 0.9, 0.4], res=14, bevel_res=4)
    sphere(name + "_tiara_gem", (0, 0.111, 0.137), (0.013, 0.008, 0.017), M["golde"], hr, seg=18, ring=10)

    # ---------------- halo (behind head, spins)
    halo = empty(name + "_halo", (0, -0.180, 0.105), hr)
    torus(name + "_halo1", (0, 0, 0), 0.190, 0.0065, M["golde"], par=halo, rot=(math.radians(90), 0, 0), mseg=96, nseg=10)
    torus(name + "_halo2", (0, 0.004, 0), 0.226, 0.0026, emit("U_gold_emit2", (1.0, 0.86, 0.55), 5.0), par=halo, rot=(math.radians(90), 0, 0), mseg=96, nseg=8)
    # segmented ray ticks on the outer ring
    halo_spin = empty(name + "_halo_spin", (0, 0, 0), halo)
    for i in range(24):
        a = 2 * PI * i / 24
        L = 0.036 if i % 2 == 0 else 0.020
        r0, r1 = 0.242, 0.242 + L * 0.7
        pts = [(math.cos(a) * r0, 0, math.sin(a) * r0), (math.cos(a) * r1, 0, math.sin(a) * r1)]
        tube_curve(name + "_ray%d" % i, pts, 0.0045 if i % 2 == 0 else 0.003, M["golde"], par=halo_spin, radii=[0.6, 0.2], res=6, bevel_res=2)
    d["halo"] = halo
    d["halo_spin"] = halo_spin

    # ---------------- arms with bell sleeves and hands
    d["arms"] = {}
    for s, tag in ((-1, "L"), (1, "R")):
        a = empty(name + "_arm" + tag, (0.196 * s, 0, 1.395), root)
        fold = lambda th, t: 0.014 * (t ** 1.3) * math.cos(8 * th + 0.6 * s) + 0.004 * math.sin(3 * th + 2 * t)
        aprof = [(0.045, 0.055), (-0.020, 0.062), (-0.110, 0.064), (-0.240, 0.070), (-0.340, 0.086), (-0.415, 0.104)]
        lathe(name + "_sleeve" + tag, aprof, segs=48, material=M["robes"], par=a, fold=fold, subsurf=1)
        torus(name + "_cuff" + tag, (0, 0, -0.416), 0.105, 0.008, M["gold"], par=a, mseg=56, nseg=8)
        torus(name + "_sleeveband" + tag, (0, 0, -0.240), 0.072, 0.007, M["gold"], par=a, mseg=48, nseg=8)
        # inner sleeve shade so the cuff is not hollow
        sphere(name + "_sleevein" + tag, (0, 0, -0.408), (0.096, 0.096, 0.016), M["robe_in"], par=a, seg=32, ring=10)
        # shoulder brooch
        sphere(name + "_brooch" + tag, (0.012 * s, 0.045, 0.030), (0.030, 0.020, 0.026), M["gold"], par=a, seg=18, ring=10)
        sphere(name + "_broochgem" + tag, (0.012 * s, 0.060, 0.030), (0.013, 0.010, 0.013), M["golde"], par=a, seg=14, ring=8)
        # hand
        hand = empty(name + "_hand" + tag, (0, 0, -0.425), a)
        sphere(name + "_palm" + tag, (0, 0, -0.030), (0.036, 0.022, 0.052), M["skin"], par=hand, seg=24, ring=14)
        for k in range(4):
            fx = (k - 1.5) * 0.018
            L = 0.060 - 0.006 * abs(k - 1.2)
            pts = [(fx, 0.002, -0.070), (fx * 1.15, 0.006, -0.070 - L * 0.55), (fx * 1.10, -0.012, -0.070 - L)]
            tube_curve(name + "_finger%s%d" % (tag, k), pts, 0.0078, M["skin"], par=hand, radii=[1.0, 0.95, 0.72], res=10, bevel_res=3)
        tube_curve(name + "_thumb" + tag, [(0.032 * s, -0.004, -0.018), (0.048 * s, 0.004, -0.040), (0.044 * s, 0.000, -0.066)],
                   0.0085, M["skin"], par=hand, radii=[1.0, 0.95, 0.70], res=10, bevel_res=3)
        d["arms"][tag] = a
        d["hand" + tag] = hand

    return d


# ------------------------------------------------------------------ motion
def animate_elaria(d, f0, f1):
    """Floating idle: bob, breathing, arm lift, head turn, halo spin, hair and sleeve sway."""
    root = d["root"]
    hr = d["head"]
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / max(1, (f1 - f0))
        bob = 0.045 * math.sin(t * 2 * PI * 1.0 - 0.6) + 0.02 * math.sin(t * 2 * PI * 2.0)
        root.location = (0.012 * math.sin(t * 2 * PI * 0.7), 0, 0.30 + bob)
        root.keyframe_insert("location", frame=f)
        # head: gentle turn toward camera and soft tilt
        hr.rotation_euler = (0.04 + 0.03 * math.sin(f * 0.10), 0.0, 0.10 * math.sin(t * 2 * PI * 0.9 + 0.3) + 0.02)
        hr.keyframe_insert("rotation_euler", frame=f)
        # breathing on bodice (tiny scale on root is not wanted) -> torso via slight arm lift
        lift = 0.68 + 0.10 * math.sin(t * 2 * PI * 1.0) + 0.22 * t * t   # slowly raises arms as magic builds
        d["arms"]["R"].rotation_euler = (math.radians(-10 - 8 * t), -lift, math.radians(6))
        d["arms"]["R"].keyframe_insert("rotation_euler", frame=f)
        d["arms"]["L"].rotation_euler = (math.radians(-10 - 8 * t), lift, math.radians(-6))
        d["arms"]["L"].keyframe_insert("rotation_euler", frame=f)
        d["handR"].rotation_euler = (0.12 * math.sin(f * 0.12), 0, 0.25 + 0.10 * math.sin(f * 0.09))
        d["handR"].keyframe_insert("rotation_euler", frame=f)
        d["handL"].rotation_euler = (0.12 * math.sin(f * 0.12 + 1.0), 0, -0.25 - 0.10 * math.sin(f * 0.09 + 0.6))
        d["handL"].keyframe_insert("rotation_euler", frame=f)
        # halo spin
        d["halo_spin"].rotation_euler = (0, f * 0.026, 0)
        d["halo_spin"].keyframe_insert("rotation_euler", frame=f)
        d["halo"].rotation_euler = (0.05 * math.sin(f * 0.08), 0, 0.04 * math.sin(f * 0.06))
        d["halo"].keyframe_insert("rotation_euler", frame=f)
    for piv, ph, amp in d["wind_strands"]:
        for f in range(f0, f1 + 1, 3):
            t = (f - f0) / max(1, (f1 - f0))
            piv.rotation_euler = (0.10 * math.sin(f * 0.085 + ph), 0.16 * math.sin(f * 0.07 + ph * 1.7) + 0.10 * t, 0.10 * math.sin(f * 0.06 + ph * 0.6))
            piv.keyframe_insert("rotation_euler", frame=f)
