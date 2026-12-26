"""CINEMATIC UPGRADE - test scene: "Elaria's golden light" (upgrade of Episode 1 shot S06).
Rebuilds the star-void scene with upgraded model, materials, volumetric lighting and golden magic VFX.
Usage:
  python3 upg_scene_elaria.py --still 36 --res 960x540 --samples 64 --out out/hero.png
  python3 upg_scene_elaria.py --anim 1 72 --res 480x270 --samples 16 --outdir out/anim
"""
import bpy, math, random, sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upg_lib import *
from upg_elaria import build_elaria_upgraded, animate_elaria

PI = math.pi
F0, F1 = 1, 72


def build_world():
    w = bpy.data.worlds.new("W_nebula")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # ---- nebula: layered noise at two scales
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.4, 0.2, 0.7)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.35; n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Roughness"].default_value = 0.62; n1.inputs["Distortion"].default_value = 0.9
    nt.links.new(mp.outputs[0], n1.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    e = r1.color_ramp.elements
    e[0].position = 0.36; e[0].color = (0.004, 0.005, 0.020, 1)
    e[1].position = 0.78; e[1].color = (0.070, 0.045, 0.190, 1)
    mid = r1.color_ramp.elements.new(0.58); mid.color = (0.014, 0.028, 0.105, 1)
    nt.links.new(n1.outputs["Fac"], r1.inputs["Fac"])
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 2.6; n2.inputs["Detail"].default_value = 8.0
    n2.inputs["Roughness"].default_value = 0.68; n2.inputs["Distortion"].default_value = 1.4
    nt.links.new(mp.outputs[0], n2.inputs["Vector"])
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    e = r2.color_ramp.elements
    e[0].position = 0.52; e[0].color = (0, 0, 0, 1)
    e[1].position = 0.72; e[1].color = (0.150, 0.085, 0.030, 1)
    nt.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
    # ---- stars: two voronoi layers
    def star_layer(scale, thresh, bright, seed_off):
        v = nt.nodes.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = scale
        v.inputs["Randomness"].default_value = 1.0
        m2 = nt.nodes.new("ShaderNodeMapping")
        m2.inputs["Location"].default_value = (seed_off, seed_off * 2.0, seed_off * 0.5)
        nt.links.new(tc.outputs["Generated"], m2.inputs["Vector"])
        nt.links.new(m2.outputs[0], v.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.interpolation = "CONSTANT"
        ee = r.color_ramp.elements
        ee[0].position = 0.0; ee[0].color = (bright, bright * 0.97, bright * 0.90, 1)
        ee[1].position = thresh; ee[1].color = (0, 0, 0, 1)
        nt.links.new(v.outputs["Distance"], r.inputs["Fac"])
        return r.outputs["Color"]
    # generated coords are -1..1 box; scale 260 gives dense small points
    s1 = star_layer(260.0, 0.040, 2.2, 3.1)
    s2 = star_layer(130.0, 0.022, 1.6, 9.0)
    s3 = star_layer(520.0, 0.050, 1.0, 17.0)
    add1 = nt.nodes.new("ShaderNodeMixRGB"); add1.blend_type = "ADD"; add1.inputs["Fac"].default_value = 1.0
    nt.links.new(r1.outputs["Color"], add1.inputs["Color1"]); nt.links.new(r2.outputs["Color"], add1.inputs["Color2"])
    add2 = nt.nodes.new("ShaderNodeMixRGB"); add2.blend_type = "ADD"; add2.inputs["Fac"].default_value = 1.0
    nt.links.new(add1.outputs["Color"], add2.inputs["Color1"]); nt.links.new(s1, add2.inputs["Color2"])
    add3 = nt.nodes.new("ShaderNodeMixRGB"); add3.blend_type = "ADD"; add3.inputs["Fac"].default_value = 1.0
    nt.links.new(add2.outputs["Color"], add3.inputs["Color1"]); nt.links.new(s2, add3.inputs["Color2"])
    add4 = nt.nodes.new("ShaderNodeMixRGB"); add4.blend_type = "ADD"; add4.inputs["Fac"].default_value = 1.0
    nt.links.new(add3.outputs["Color"], add4.inputs["Color1"]); nt.links.new(s3, add4.inputs["Color2"])
    nt.links.new(add4.outputs["Color"], bg.inputs["Color"])


def build_floor():
    # dark polished disc with subtle reflection, gold radial glow, concentric rune rings
    m = bpy.data.materials.new("U_void_floor")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    # emission falloff (bright near Elaria, dark at the edges)
    em = nt.nodes.new("ShaderNodeMapRange")
    em.inputs["From Min"].default_value = 0.6; em.inputs["From Max"].default_value = 3.6
    em.inputs["To Min"].default_value = 3.0; em.inputs["To Max"].default_value = 0.0
    em.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(ln.outputs["Value"], em.inputs["Value"])
    nt.links.new(em.outputs["Result"], b.inputs["Emission Strength"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[0].color = (0.95, 0.66, 0.28, 1)
    ramp.color_ramp.elements[1].position = 3.6; ramp.color_ramp.elements[1].color = (0.05, 0.03, 0.02, 1)
    nt.links.new(ln.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Base Color"].default_value = (0.016, 0.016, 0.026, 1)
    b.inputs["Roughness"].default_value = 0.24
    b.inputs["Metallic"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.5
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 22.0; n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    mrake = m
    bpy.ops.mesh.primitive_circle_add(radius=14.0, fill_type="NGON", location=(0, 0, 0))
    fl = bpy.context.object; fl.name = "void_floor"
    fl.data.materials.append(mrake)
    # concentric gold rings (bevelled metal + soft emission lines)
    gold_e = emit("U_ring_glow", (1.0, 0.80, 0.42), 4.0)
    torus("ring_a", (0, 0, 0.015), 1.18, 0.010, gold_e, mseg=128, nseg=8)
    torus("ring_b", (0, 0, 0.015), 1.52, 0.006, gold_e, mseg=128, nseg=8)
    torus("ring_c", (0, 0, 0.015), 2.15, 0.004, emit("U_ring_glow2", (1.0, 0.85, 0.55), 1.8), mseg=128, nseg=6)
    # spinning rune circles with tick marks and diamonds (procedural geometric symbols)
    m_sym = emit("U_symbol", (1.0, 0.84, 0.48), 6.0)
    spinA = empty("symbols_A")
    for i in range(36):
        a = 2 * PI * i / 36
        L = 0.075 if i % 3 == 0 else 0.045
        r0, r1 = 1.70, 1.70 + L
        tube_curve("tickA%d" % i, [(math.cos(a) * r0, math.sin(a) * r0, 0.018), (math.cos(a) * r1, math.sin(a) * r1, 0.018)],
                   0.006, m_sym, par=spinA, radii=[0.55, 0.25], res=4, bevel_res=2)
    spinB = empty("symbols_B")
    for i in range(12):
        a = 2 * PI * i / 12 + 0.26
        cx, cy = math.cos(a) * 2.55, math.sin(a) * 2.55
        # diamond glyph built from 4 tiny bars
        for j in range(4):
            b0 = j * PI / 2 + PI / 4
            p0 = (cx + math.cos(b0) * 0.085, cy + math.sin(b0) * 0.085, 0.016)
            p1 = (cx + math.cos(b0 + PI / 2) * 0.085, cy + math.sin(b0 + PI / 2) * 0.085, 0.016)
            tube_curve("dia%d_%d" % (i, j), [p0, p1], 0.005, m_sym, par=spinB, radii=[0.7, 0.7], res=2, bevel_res=2)
    # inner glowing magic circle under Elaria
    m_c = emit("U_magic_circle", (1.0, 0.84, 0.50), 7.0, noise_amount=0.35, noise_scale=4.0)
    circ = empty("magic_circle")
    torus("mc_ring1", (0, 0, 0.02), 0.80, 0.010, m_c, par=circ, mseg=96, nseg=8)
    torus("mc_ring2", (0, 0, 0.02), 0.62, 0.007, m_c, par=circ, mseg=96, nseg=8)
    torus("mc_ring3", (0, 0, 0.02), 1.02, 0.005, m_c, par=circ, mseg=96, nseg=6)
    for i in range(6):
        a = 2 * PI * i / 6
        # triangle points as bars
        p0 = (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.021)
        p1 = (math.cos(a + 2 * PI / 3) * 0.62, math.sin(a + 2 * PI / 3) * 0.62, 0.021)
        tube_curve("mc_tri%d" % i, [p0, p1], 0.0045, m_c, par=circ, radii=[0.8, 0.8], res=2, bevel_res=2)
    for i in range(18):
        a = 2 * PI * i / 18
        tube_curve("mc_tick%d" % i, [(math.cos(a) * 0.80, math.sin(a) * 0.80, 0.021), (math.cos(a) * 0.90, math.sin(a) * 0.90, 0.021)],
                   0.0045, m_c, par=circ, radii=[0.6, 0.25], res=2, bevel_res=2)
    return dict(spinA=spinA, spinB=spinB, circle=circ)


def build_golden_magic():
    """Animated golden-white magic: aura, ribbons, particles, filaments, shockwave, beam volumes."""
    rng = random.Random(42)
    V = {}
    # ---- soft golden aura shell (fresnel driven, no hard sphere edge)
    V["aura"] = None
    V["pillar"] = None

    # ---- floating energy ribbons: spirals around her, each on its own orbit pivot
    V["ribbons"] = []
    for i in range(4):
        piv = empty("ribbon_piv%d" % i)
        ph = rng.uniform(0, 6.28)
        r0 = rng.uniform(1.0, 1.25); r1 = r0 + rng.uniform(0.10, 0.30)
        h0 = rng.uniform(0.05, 0.35); h1 = rng.uniform(2.05, 2.75)
        pts = []
        radii = []
        steps = 11
        turns = rng.uniform(0.55, 1.05) * 2 * PI * (1 if i % 2 == 0 else -1)
        for k in range(steps):
            t = k / (steps - 1)
            a = ph + t * turns
            r = lerp(r0, r1, t) + 0.07 * math.sin(t * 9 + i)
            z = lerp(h0, h1, t) + 0.06 * math.sin(t * 7 + i * 1.3)
            pts.append((math.cos(a) * r, math.sin(a) * r, z))
            radii.append(0.25 + 0.75 * math.sin(PI * t) ** 0.8)
        m_rib = emit("U_ribbon%d" % i, (1.0, 0.82 + 0.05 * (i % 2), 0.48), rng.uniform(3.2, 4.2),
                     noise_amount=0.6, noise_scale=3.2)
        rb = tube_curve("ribbon%d" % i, pts, rng.uniform(0.005, 0.008), m_rib, par=piv, radii=radii, res=24, bevel_res=5)
        # bright travelling bead along each ribbon (animated)
        bead = sphere("ribbon_bead%d" % i, pts[0], (0.016, 0.016, 0.016), emit("U_bead%d" % i, (1.0, 0.93, 0.74), 10.0), par=piv, seg=14, ring=8)
        V["ribbons"].append((piv, i, rng.uniform(0.055, 0.11) * (1 if i % 2 == 0 else -1), ph, r0, r1, h0, h1, turns, bead, steps))

    # ---- fine luminous particles in three size classes
    particle_mats = [emit("U_dust_fine", (1.0, 0.88, 0.58), 16.0),
                     emit("U_dust_mid", (1.0, 0.84, 0.50), 8.0, noise_amount=0.4, noise_scale=5.0),
                     emit("U_dust_bokeh", (1.0, 0.82, 0.46), 1.2)]
    V["particles"] = []
    for i in range(110):
        cls = 0 if i < 68 else (1 if i < 102 else 2)
        rr = rng.uniform(0.35, 2.1) if cls < 2 else rng.uniform(1.0, 2.4)
        ang = rng.uniform(0, 6.28)
        z0 = rng.uniform(-0.15, 2.6)
        size = [rng.uniform(0.007, 0.015), rng.uniform(0.016, 0.030), rng.uniform(0.040, 0.070)][cls]
        o = sphere("p%d" % i, (math.cos(ang) * rr, math.sin(ang) * rr, z0), (size, size, size), particle_mats[cls], seg=10, ring=6)
        ph = rng.uniform(0, 6.28)
        speed = [rng.uniform(0.35, 0.95), rng.uniform(0.22, 0.60), rng.uniform(0.10, 0.30)][cls]
        swirl = rng.uniform(0.25, 0.9) * (1 if i % 2 else -1)
        V["particles"].append((o, rr, ang, z0, size, ph, speed, swirl, cls))

    # ---- energy filaments from the floor up to the raised hands
    V["filaments"] = []
    for i, (tx, ty, tz) in enumerate(((0.62, 0.10, 1.75), (-0.62, 0.10, 1.75), (0.48, -0.30, 1.55), (-0.48, -0.30, 1.55), (0.15, 0.42, 1.95), (-0.20, 0.40, 1.90))):
        piv = empty("fil_piv%d" % i)
        sx, sy = tx * 1.5 + rng.uniform(-0.1, 0.1), ty * 1.5 + rng.uniform(-0.1, 0.1)
        pts = [(sx, sy, 0.02)]
        for k in range(1, 6):
            t = k / 5.0
            pts.append((lerp(sx, tx, t) + 0.10 * math.sin(t * 8 + i * 1.7), lerp(sy, ty, t) + 0.07 * math.cos(t * 6 + i), lerp(0.02, tz, t) + 0.05 * math.sin(t * 10 + i)))
        m_f = emit("U_filament%d" % i, (1.0, 0.86, 0.55), rng.uniform(4.0, 6.5), noise_amount=0.6, noise_scale=4.5)
        fl = tube_curve("filament%d" % i, pts, rng.uniform(0.0045, 0.0065), m_f, par=piv, radii=[0.3, 0.8, 1.0, 0.85, 0.6, 0.3], res=18, bevel_res=4)
        V["filaments"].append((piv, rng.uniform(0, 6.28)))

    # ---- shockwave rings on the floor
    m_shock = emit("U_shock", (1.0, 0.88, 0.62), 11.0)
    V["shock1"] = torus("shock1", (0, 0, 0.03), 1.0, 0.022, m_shock, mseg=96, nseg=8)
    V["shock2"] = torus("shock2", (0, 0, 0.035), 1.0, 0.012, m_shock, mseg=96, nseg=8)

    # ---- volumetric light beams: cones with volumetric scatter + spot lights
    m_vol = bpy.data.materials.new("U_beam_volume")
    m_vol.use_nodes = True
    nt = m_vol.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (1.0, 0.86, 0.60, 1)
    pv.inputs["Density"].default_value = 0.075
    pv.inputs["Anisotropy"].default_value = 0.55
    pv.inputs["Emission Strength"].default_value = 0.0
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    V["beam_vol"] = pv
    V["beams"] = []
    for i, (bx, by, tiltx, tilty, rad) in enumerate(((-1.35, 1.25, 0.26, -0.20, 0.20), (1.45, 1.05, 0.26, 0.22, 0.24), (0.05, 1.9, 0.34, 0.0, 0.30))):
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=rad * 1.5, radius2=rad * 0.55, depth=5.6, end_fill_type="NOTHING", location=(bx, by, 2.8))
        cone = bpy.context.object; cone.name = "beam_cone%d" % i
        cone.rotation_euler = (tilty, tiltx, 0)
        cone.data.materials.append(m_vol)
        for p in cone.data.polygons:
            p.use_smooth = True
        sp = spot("beam_spot%d" % i, (bx + tiltx * 0.6, by - tilty * 0.4, 5.6), (bx * 0.18, by * 0.18, 0.6), 1500, (1.0, 0.85, 0.58), angle=0.42, blend=0.7, radius=0.35)
        V["beams"].append((cone, sp, i))
    return V


def animate_magic(V, f0, f1):
    # rune circles
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / max(1, f1 - f0)
        V["spinA"].rotation_euler = (0, 0, -0.40 * t * 2 * PI)
        V["spinA"].keyframe_insert("rotation_euler", frame=f)
        V["spinB"].rotation_euler = (0, 0, 0.22 * t * 2 * PI)
        V["spinB"].keyframe_insert("rotation_euler", frame=f)
        V["circle"].rotation_euler = (0, 0, 0.20 * t * 2 * PI)
        V["circle"].keyframe_insert("rotation_euler", frame=f)
        # ribbons orbit and pulse
        for (piv, i, w, ph, r0, r1, h0, h1, turns, bead, steps) in V["ribbons"]:
            piv.rotation_euler = (0.07 * math.sin(f * 0.06 + i), 0.05 * math.cos(f * 0.05 + i * 1.4), w * (f - f0) * 0.18)
            piv.keyframe_insert("rotation_euler", frame=f)
            piv.location = (0, 0, 0.05 * math.sin(f * 0.07 + i * 2.1))
            piv.keyframe_insert("location", frame=f)
            # travelling bead
            u = ((f - f0) / max(1, f1 - f0) * 1.4 + i * 0.27) % 1.0
            k = min(steps - 2, int(u * (steps - 1)))
            lt = u * (steps - 1) - k
            a = ph + u * turns
            r = lerp(r0, r1, u) + 0.07 * math.sin(u * 9 + i)
            z = lerp(h0, h1, u) + 0.06 * math.sin(u * 7 + i * 1.3)
            bead.location = (math.cos(a) * r, math.sin(a) * r, z)
            bead.keyframe_insert("location", frame=f)
            bs = 0.75 + 0.45 * math.sin(f * 0.4 + i)
            bead.scale = (0.016 * bs, 0.016 * bs, 0.016 * bs)
            bead.keyframe_insert("scale", frame=f)
        # particles spiral up
        for (o, rr, ang, z0, size, ph, speed, swirl, cls) in V["particles"]:
            tt = (f - f0) / 12.0
            span = 3.2
            zz = ((z0 + speed * tt) % span) - 0.15
            aa = ang + swirl * 0.16 * tt
            rad = rr * (1.0 + 0.10 * math.sin(tt * 1.7 + ph)) * (0.75 + 0.25 * (zz / span + 0.2))
            o.location = (math.cos(aa) * rad, math.sin(aa) * rad, zz + 0.04 * math.sin(tt * 2.3 + ph))
            o.keyframe_insert("location", frame=f)
            tw = 0.55 + 0.45 * math.sin(f * 0.33 + ph) ** 2
            fade = min(1.0, max(0.15, (zz + 0.15) / 0.5)) * min(1.0, max(0.1, (span - zz) / 0.6))
            sc = size * tw * fade
            o.scale = (sc, sc, sc)
            o.keyframe_insert("scale", frame=f)
        # filaments sway
        for (piv, ph) in V["filaments"]:
            piv.rotation_euler = (0.035 * math.sin(f * 0.11 + ph), 0.045 * math.sin(f * 0.09 + ph * 1.3), 0.0)
            piv.keyframe_insert("rotation_euler", frame=f)
        # aura and pillar breathe
    # shock rings: one pulse crosses the shot (frames 26-58)
    for sh, delay, maxs, mn in ((V["shock1"], 0, 3.3, 0.028), (V["shock2"], 7, 4.0, 0.014)):
        for f in range(f0, f1 + 1, 1):
            u = (f - (26 + delay)) / 30.0
            u = max(0.0, min(1.0, u))
            s = 0.18 + (maxs - 0.18) * (1 - (1 - u) ** 2.2)
            vis = 0.0001 if (f < 26 + delay or u >= 1.0) else 1.0
            sh.scale = (s * vis, s * vis, 1.0)
            sh.keyframe_insert("scale", frame=f)
            mt = sh.data.materials[0]
            nt = mt.node_tree
            for n in nt.nodes:
                if n.type == "EMISSION":
                    n.inputs["Strength"].default_value = (1.0 - u) ** 1.5 * 13.0 * vis
                    n.inputs["Strength"].keyframe_insert("default_value", frame=f)


def build_lights():
    L = {}
    # Three point cinema lighting + magical practicals.
    L["key"] = area("Key", (2.4, -2.9, 3.1), (0, 0, 1.55), 88, (1.0, 0.94, 0.86), 2.0)
    L["fill"] = area("Fill", (-2.8, -1.8, 1.9), (0, 0, 1.35), 22, (0.70, 0.80, 1.0), 3.2)
    L["rimL"] = area("RimL", (-1.7, 2.3, 2.5), (0, 0, 1.6), 150, (1.0, 0.78, 0.42), 1.2)
    L["rimR"] = area("RimR", (1.9, 1.7, 2.9), (0, 0, 1.7), 110, (1.0, 0.90, 0.72), 1.0)
    L["top"] = spot("TopRim", (0.2, -0.4, 4.6), (0, 0, 1.4), 120, (1.0, 0.90, 0.72), angle=0.55, blend=0.8, radius=0.3)
    # magical dynamic light (animated energy flicker)
    L["magic"] = point("MagicLight", (0, 0, 1.25), 22, (1.0, 0.82, 0.48), 0.55)
    L["floor_bounce"] = point("FloorBounce", (0, 0, 0.18), 8, (1.0, 0.80, 0.45), 0.35)
    for f in range(F0, F1 + 1, 2):
        t = (f - F0) / (F1 - F0)
        e = 18 + 26 * t + 4.5 * math.sin(f * 0.55) + 2.5 * math.sin(f * 0.21 + 1.0)
        L["magic"].data.energy = e
        L["magic"].data.keyframe_insert("energy", frame=f)
        L["floor_bounce"].data.energy = 6 + 10 * t + 1.6 * math.sin(f * 0.4)
        L["floor_bounce"].data.keyframe_insert("energy", frame=f)
    return L


def build_scene(res=(960, 540), samples=64, exposure=-0.55, bloom=True, beams=True, fx=True):
    sc = new_scene(res, samples, exposure)
    if bloom:
        enable_compositor(bloom_threshold=1.25, bloom_mix=-0.85)
    build_world()
    floor = build_floor()
    el = build_elaria_upgraded()
    animate_elaria(el, F0, F1)
    V = build_golden_magic()
    V.update(floor)
    if not beams:
        for cone, sp, i in V["beams"]:
            cone.hide_render = True; sp.data.energy = 0.0
    if not fx:
        for o in list(bpy.data.objects):
            if o.name.startswith(("ribbon", "aura", "p", "filament", "shock", "light_pillar")):
                o.hide_render = True
    animate_magic(V, F0, F1)
    L = build_lights()
    # camera: slow orbit push-in like S06, 50 mm, subtle DOF
    cam = make_cam(lens=42.0, fstop=2.4, focus_dist=3.0)
    def loc(t):
        a = -0.36 + 0.42 * t
        r = 3.45 - 0.42 * t
        return (r * math.sin(a), r * math.cos(a), 1.80 + 0.08 * t)
    cam_keys(cam, F0, F1, loc, lambda t: (0, 0, 1.50 - 0.02 * t), step=1, focus_fn=lambda t: 3.45 - 0.42 * t)
    return dict(floor=floor, el=el, V=V, L=L, cam=cam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=int, default=0)
    ap.add_argument("--anim", nargs=2, type=int, default=None)
    ap.add_argument("--res", default="960x540")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--out", default="out/still.png")
    ap.add_argument("--outdir", default="out/anim")
    ap.add_argument("--prefix", default="U06")
    ap.add_argument("--blend", default="")
    ap.add_argument("--no-bloom", action="store_true")
    ap.add_argument("--no-beams", action="store_true")
    ap.add_argument("--no-fx", action="store_true")
    a = ap.parse_args()
    w, h = [int(v) for v in a.res.split("x")]
    build_scene((w, h), a.samples, bloom=not a.no_bloom, beams=not a.no_beams, fx=not a.no_fx)
    if a.blend:
        os.makedirs(os.path.dirname(a.blend) or ".", exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
        print("BLEND_SAVED", a.blend, flush=True)
    if a.still:
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        render_still(os.path.abspath(a.out), a.still)
    if a.anim:
        render_range(os.path.abspath(a.outdir), a.prefix, a.anim[0], a.anim[1])


if __name__ == "__main__":
    main()
