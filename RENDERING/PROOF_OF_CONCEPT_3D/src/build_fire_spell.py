"""Fire spell VFX proof of concept for THE GODDESS'S GIFT.
Run:
  python3 build_fire_spell.py --blend out/fire_spell.blend
  python3 build_fire_spell.py --frames 1 30 --res 480x270 --samples 16 --outdir out/anim_frames
  python3 build_fire_spell.py --still 92 --res 960x540 --samples 64 --still_path out/fire_spell_impact_still.png
Timeline (24 fps, 108 frames = 4.5 s):
  1-10   magic circle forms        (real emissive ring/rune geometry, scale + emission animated)
  12-60  energy particles gather    (real emissive sphere geometry, keyframed spiral paths)
  46-74  fireball forms and hovers  (noise-shader core + displaced flame shells + orbiting embers + smoke volume)
  75-90  fireball launches          (keyframed arc, light follows)
  90-108 impact explosion           (flash sphere, shock ring, ballistic sparks, debris, smoke, scene light)
Everything is procedural geometry and node shaders. No video plates or painted textures.
"""
import bpy, bmesh, math, random, sys, time, os
from mathutils import Vector, Matrix, noise

ROOT = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[1:]
def arg(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default
BLEND_PATH = arg("--blend", "")
OUTDIR = arg("--outdir", os.path.join(ROOT, "out", "anim_frames"))
RES = arg("--res", "480x270").split("x"); RX, RY = int(RES[0]), int(RES[1])
SAMPLES = int(arg("--samples", "16"))
STILL = arg("--still", "")
STILL_PATH = arg("--still_path", os.path.join(ROOT, "out", "fire_still.png"))
F_START, F_END = 1, 108
if "--frames" in ARGS:
    F_START = int(ARGS[ARGS.index("--frames") + 1]); F_END = int(ARGS[ARGS.index("--frames") + 2])
os.makedirs(OUTDIR, exist_ok=True)

random.seed(23)
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
sc.frame_start = 1; sc.frame_end = 108

P0 = Vector((1.10, -0.98, 1.80))     # staff tip, where the fireball forms
P1 = Vector((6.10, 2.30, 1.05))      # target rock, impact point
CAST = Vector((0.55, -1.50, 0.0))    # caster position on the ground


def key(target, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(target, path)[index] = value
        else:
            setattr(target, path, value)
    target.keyframe_insert(data_path=path, frame=frame, index=index)


def key_socket(sock, frame, value):
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def link_obj(ob, coll=None):
    (coll or sc.collection).objects.link(ob)
    return ob


# ------------------------------------------------------------------ materials
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    return m, nt, out


def mat_emission(name, color, strength):
    m, nt, out = new_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "EM"
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em


def mat_fire_core():
    m, nt, out = new_mat("MAT_FireCore")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 3.2
    n.inputs["Detail"].default_value = 5.0
    n.inputs["Roughness"].default_value = 0.62
    n.inputs["Distortion"].default_value = 1.2
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.34; e[0].color = (0.55, 0.02, 0.0, 1)
    e[1].position = 0.80; e[1].color = (1.0, 0.72, 0.18, 1)
    mid = ramp.color_ramp.elements.new(0.48); mid.color = (1.0, 0.12, 0.0, 1)
    mid2 = ramp.color_ramp.elements.new(0.64); mid2.color = (1.0, 0.38, 0.03, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "EM"
    em.inputs["Strength"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em, n


def mat_flame_shell():
    m, nt, out = new_mat("MAT_FlameShell")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 2.4
    n.inputs["Detail"].default_value = 6.0
    n.inputs["Roughness"].default_value = 0.7
    n.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.38; e[0].color = (0.0, 0.0, 0.0, 1)
    e[1].position = 0.72; e[1].color = (1.0, 1.0, 1.0, 1)
    emb = nt.nodes.new("ShaderNodeValToRGB")
    eb = emb.color_ramp.elements
    eb[0].position = 0.42; eb[0].color = (0.75, 0.04, 0.0, 1)
    eb[1].position = 0.86; eb[1].color = (1.0, 0.42, 0.06, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "EM"; em.inputs["Strength"].default_value = 3.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(n.outputs["Fac"], emb.inputs["Fac"])
    nt.links.new(emb.outputs["Color"], em.inputs["Color"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, em, n


def mat_smoke(name, density):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 1.6
    n.inputs["Detail"].default_value = 5.0
    n.inputs["Distortion"].default_value = 0.9
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.42; e[0].color = (0, 0, 0, 1)
    e[1].position = 0.78; e[1].color = (1, 1, 1, 1)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.name = "DENS"
    mul.inputs[1].default_value = density
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.42, 0.36, 0.31, 1)
    vol.inputs["Anisotropy"].default_value = 0.25
    vol.inputs["Emission Color"].default_value = (1.0, 0.30, 0.07, 1)
    vol.inputs["Emission Strength"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m, n, mul


M_CORE, EM_CORE, N_CORE = mat_fire_core()
M_FLAME, EM_FLAME, N_FLAME = mat_flame_shell()
M_PART, EM_PART = mat_emission("MAT_EnergyParticle", (1.0, 0.72, 0.38), 14.0)
M_CIRCLE, EM_CIRCLE = mat_emission("MAT_MagicCircle", (1.0, 0.30, 0.62), 0.0)
M_RUNE, EM_RUNE = mat_emission("MAT_MagicRune", (1.0, 0.78, 0.35), 0.0)
M_SPARK, EM_SPARK = mat_emission("MAT_Spark", (1.0, 0.55, 0.12), 32.0)
M_FLASH, EM_FLASH = mat_emission("MAT_Flash", (1.0, 0.60, 0.26), 0.0)
M_SHOCK, EM_SHOCK = mat_emission("MAT_ShockRing", (1.0, 0.45, 0.12), 0.0)
M_CRYSTAL, EM_CRYSTAL = mat_emission("MAT_StaffCrystal", (1.0, 0.45, 0.75), 4.0)
M_SMOKE_FB, N_SMOKE_FB, DENS_FB = mat_smoke("MAT_SmokeFireball", 0.35)
M_SMOKE_EX, N_SMOKE_EX, DENS_EX = mat_smoke("MAT_SmokeExplosion", 1.1)


def mat_ground():
    m = bpy.data.materials.new("MAT_Ground"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; nt = m.node_tree
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.5; n.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.03, 0.045, 0.03, 1)
    ramp.color_ramp.elements[1].color = (0.075, 0.11, 0.05, 1)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_simple(name, color, rough=0.8, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m


M_GROUND = mat_ground()
M_BARK = mat_simple("MAT_BarkDark", (0.05, 0.035, 0.025), 0.9)
M_LEAF = mat_simple("MAT_LeavesDark", (0.025, 0.06, 0.03), 0.7)
M_ROCK = mat_simple("MAT_RockTarget", (0.16, 0.15, 0.14), 0.85)
M_ROBE = mat_simple("MAT_MageRobe", (0.72, 0.30, 0.48), 0.7)
M_WHITE = mat_simple("MAT_MageWhite", (0.82, 0.80, 0.84), 0.7)
M_SKIN = mat_simple("MAT_Skin", (0.85, 0.66, 0.52), 0.6)
M_HAIR = mat_simple("MAT_HairPink", (0.85, 0.38, 0.58), 0.55)
M_GOLD = mat_simple("MAT_Gold", (0.9, 0.62, 0.2), 0.35, ((1.0, 0.62, 0.2), 0.25))


# ------------------------------------------------------------------ object helpers
def add_mesh(name, bm, mats):
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def sphere_obj(name, radius, loc, mat, subdiv=2, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    if smooth:
        for f in bm.faces:
            f.smooth = True
    ob = add_mesh(name, bm, [mat]); ob.location = loc
    return ob


def torus_obj(name, R, r, loc, mat, segs=72, sides=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=segs, minor_segments=sides, location=loc)
    ob = bpy.context.object; ob.name = name
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def cube_obj(name, size, loc, rot, mat):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name
    ob.data.materials.append(mat)
    return ob


def empty(name, loc):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.3; sc.collection.objects.link(e); e.location = loc
    return e


# ------------------------------------------------------------------ environment
# ground
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=80, y_segments=80, size=26.0)
for v in bm.verts:
    v.co.z = noise.noise(Vector((v.co.x * 0.15, v.co.y * 0.15, 0.0))) * 0.35 + noise.noise(Vector((v.co.x * 0.6, v.co.y * 0.6, 4.0))) * 0.05
for f in bm.faces: f.smooth = True
ground = add_mesh("GROUND", bm, [M_GROUND])


# simple procedural trees (reuse tube builder, low detail for the VFX stage)
def add_tube(bm, pts, radii, sides, mat_index):
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[1]) - p) if i == 0 else (p - Vector(pts[i - 1])) if i == len(pts) - 1 else (Vector(pts[i + 1]) - Vector(pts[i - 1]))
        d.normalize()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        u = d.cross(up).normalized(); v = d.cross(u).normalized()
        ring = [bm.verts.new(p + (u * math.cos(2 * math.pi * s / sides) + v * math.sin(2 * math.pi * s / sides)) * radii[i]) for s in range(sides)]
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for s in range(sides):
            f = bm.faces.new((a[s], a[(s + 1) % sides], b[(s + 1) % sides], b[s])); f.material_index = mat_index; f.smooth = True
    bm.faces.new(rings[-1]).material_index = mat_index


def add_blob(bm, center, radius, scale, mat_index, subdiv=1):
    tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
    mtx = Matrix.Translation(center) @ Matrix.Diagonal((radius * scale[0], radius * scale[1], radius * scale[2], 1))
    for v in tmp.verts: v.co = mtx @ v.co
    vmap = [bm.verts.new(v.co) for v in tmp.verts]
    for f in tmp.faces:
        bm.faces.new([vmap[v.index] for v in f.verts]).material_index = mat_index
    tmp.free()


def make_tree(name, seed, height, loc):
    r = random.Random(seed); bm = bmesh.new()
    pts, radii = [], []
    segs = 6
    for i in range(segs + 1):
        f = i / segs
        pts.append(Vector((r.uniform(-0.15, 0.15) * f, r.uniform(-0.15, 0.15) * f, height * 0.62 * f)))
        radii.append(height * 0.03 * (1 - f * 0.8) + 0.02)
    pts.insert(0, Vector((0, 0, -0.2))); radii.insert(0, height * 0.042)
    add_tube(bm, pts, radii, 7, 0)
    ends = []
    for b in range(4):
        f = 0.45 + 0.45 * (b + r.uniform(0, 0.5)) / 4
        base = Vector(pts[min(segs, int(f * segs)) + 1])
        ang = r.uniform(0, 6.28); L = height * r.uniform(0.3, 0.42)
        tip = base + Vector((math.cos(ang) * L * 0.7, math.sin(ang) * L * 0.7, L * 0.55))
        add_tube(bm, [base, (base + tip) / 2 + Vector((0, 0, L * 0.1)), tip], [radii[min(segs, int(f * segs)) + 1] * 0.55, 0.05, 0.02], 5, 0)
        ends.append(tip)
    for c in ends + [pts[-1] + Vector((0, 0, height * 0.1))]:
        for _ in range(2):
            add_blob(bm, c + Vector((r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8), r.uniform(-0.5, 0.7))) * height * 0.08, height * r.uniform(0.09, 0.14), (1, 1, 0.85), 1)
    ob = add_mesh(name, bm, [M_BARK, M_LEAF]); ob.location = loc
    for p in [-0.0, 0.0]:
        pass
    return ob


for i, (seed, h, x, y) in enumerate([(3, 9.0, -3.6, 4.0), (8, 11.0, 4.8, 6.6), (21, 8.0, 8.6, 5.4), (33, 10.0, 0.8, 10.0), (44, 7.5, -1.4, 8.0)]):
    make_tree("TREE_%d" % i, seed, h, (x, y, -0.1))

# target rock pillar at the impact point
rock = sphere_obj("TARGET_ROCK", 0.75, (P1.x, P1.y, 0.55), M_ROCK, subdiv=2)
for v in rock.data.vertices:
    k = 1.0 + 0.3 * noise.noise(Vector((v.co.x * 2.2 + 3, v.co.y * 2.2, v.co.z * 2.2)))
    v.co = Vector((v.co.x * k * 0.9, v.co.y * k * 0.85, v.co.z * k * 1.25))
for _ in range(3):
    sphere_obj("ROCK_S", random.uniform(0.25, 0.42), (P1.x + random.uniform(-2.4, 1.2), P1.y + random.uniform(-1.2, 1.6), 0.12), M_ROCK, subdiv=1)

# ------------------------------------------------------------------ caster (placeholder mage, Ereya colours)
caster = empty("CASTER", CAST)
def child(ob, parent, loc=(0, 0, 0)):
    ob.parent = parent; ob.location = loc; return ob

# robe: cone
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.52, radius2=0.16, depth=1.25, location=(0, 0, 0.625))
robe = bpy.context.object; robe.name = "MAGE_Robe"; robe.data.materials.append(M_ROBE)
for p in robe.data.polygons: p.use_smooth = True
child(robe, caster)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.30, radius2=0.10, depth=0.65, location=(0, -0.28, 0.55), rotation=(math.radians(8), 0, 0))
apron = bpy.context.object; apron.name = "MAGE_Apron"; apron.data.materials.append(M_WHITE)
child(apron, caster)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.155, location=(0, 0, 1.42))
head = bpy.context.object; head.name = "MAGE_Head"; head.data.materials.append(M_SKIN)
for p in head.data.polygons: p.use_smooth = True
child(head, caster)
# hair: back hair + bangs
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.185, location=(0, 0.045, 1.45))
hair = bpy.context.object; hair.name = "MAGE_Hair"; hair.data.materials.append(M_HAIR)
for p in hair.data.polygons: p.use_smooth = True
hair.scale = (1.0, 1.0, 1.15)
child(hair, caster)
bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.17, radius2=0.05, depth=1.05, location=(0, 0.13, 0.95), rotation=(math.radians(-8), 0, 0))
backhair = bpy.context.object; backhair.name = "MAGE_BackHair"; backhair.data.materials.append(M_HAIR)
for p in backhair.data.polygons: p.use_smooth = True
child(backhair, caster)
# arm + staff (right side, toward +x)
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.05, depth=0.62, location=(0.26, -0.10, 1.12), rotation=(math.radians(20), math.radians(-48), 0))
arm = bpy.context.object; arm.name = "MAGE_Arm"; arm.data.materials.append(M_ROBE)
child(arm, caster)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.028, depth=1.95, location=(0.56, -0.42, 1.32), rotation=(math.radians(18), math.radians(14), 0))
staff = bpy.context.object; staff.name = "MAGE_Staff"; staff.data.materials.append(M_GOLD)
child(staff, caster)
crystal = child(sphere_obj("STAFF_Crystal", 0.085, (0, 0, 0), M_CRYSTAL, subdiv=2), caster, (P0.x - CAST.x, P0.y - CAST.y, P0.z - CAST.z + 0.04))
# crescent around crystal
from mathutils import Euler
cres = torus_obj("STAFF_Crescent", 0.16, 0.022, (0, 0, 0), M_GOLD, segs=32, sides=6)
cres.rotation_euler = Euler((math.radians(90), 0, math.radians(20)))
child(cres, caster, (P0.x - CAST.x, P0.y - CAST.y, P0.z - CAST.z + 0.04))

# ------------------------------------------------------------------ magic circle (real geometry)
CIRC = Vector((1.15, -1.35, 0.03))
croot = empty("CIRCLE_ROOT", CIRC)
croot.rotation_euler = (math.radians(9), 0, 0)  # slight tilt to sit on the sloped ground visually
ring1 = torus_obj("CIRCLE_RingOuter", 1.55, 0.022, (0, 0, 0), M_CIRCLE, segs=96, sides=8); child(ring1, croot)
ring2 = torus_obj("CIRCLE_RingMid", 1.30, 0.016, (0, 0, 0), M_RUNE, segs=96, sides=8); child(ring2, croot)
ring3 = torus_obj("CIRCLE_RingInner", 0.78, 0.014, (0, 0, 0), M_CIRCLE, segs=72, sides=8); child(ring3, croot)
rune_root = empty("CIRCLE_RUNES", (0, 0, 0)); rune_root.parent = croot
for i in range(24):
    a = 2 * math.pi * i / 24
    rune = cube_obj("CIRCLE_Rune_%02d" % i, 1.0, (1.425 * math.cos(a), 1.425 * math.sin(a), 0.0), (0, 0, a + math.pi / 4), M_RUNE)
    rune.scale = (0.085, 0.022, 0.03)
    rune.parent = rune_root
star_root = empty("CIRCLE_STAR", (0, 0, 0)); star_root.parent = croot
for i in range(6):
    a = 2 * math.pi * i / 6
    # hexagram: two overlapping triangles
    for k, tri in enumerate([0, 1]):
        pass
# hexagram from 6 thin bars across every second vertex
verts6 = [Vector((1.28 * math.cos(2 * math.pi * i / 6), 1.28 * math.sin(2 * math.pi * i / 6), 0)) for i in range(6)]
pairs = [(0, 2), (2, 4), (4, 0), (1, 3), (3, 5), (5, 1)]
for i, (a, b) in enumerate(pairs):
    va, vb = verts6[a], verts6[b]
    mid = (va + vb) / 2; L = (vb - va).length
    ang = math.atan2((vb - va).y, (vb - va).x)
    bar = cube_obj("CIRCLE_Star_%d" % i, 1.0, mid, (0, 0, ang), M_RUNE)
    bar.scale = (L, 0.03, 0.03)
    bar.parent = star_root
    # cube is 1m => scale x = L gives length L
# ground glow disc under the circle (soft, additive-looking emissive)
M_DISC, EM_DISC = mat_emission("MAT_CircleGroundGlow", (1.0, 0.22, 0.5), 0.0)
key_socket(EM_DISC.inputs["Strength"], 1, 0.0); key_socket(EM_DISC.inputs["Strength"], 6, 1.1); key_socket(EM_DISC.inputs["Strength"], 10, 1.7); key_socket(EM_DISC.inputs["Strength"], 96, 1.7); key_socket(EM_DISC.inputs["Strength"], 108, 0.2)
disc = sphere_obj("CIRCLE_Glow", 1.0, (0, 0, -0.01), M_DISC, subdiv=2)
disc.scale = (1.7, 1.7, 0.02); disc.parent = croot
# circle light
cl_d = bpy.data.lights.new("L_Circle", "POINT"); cl_d.color = (1.0, 0.32, 0.62); cl_d.energy = 0.0; cl_d.shadow_soft_size = 0.4
cl = link_obj(bpy.data.objects.new("L_Circle", cl_d)); cl.location = CIRC + Vector((0, 0, 0.55))

# animate circle: forms 1-10, spins slowly, fades 96-108
key(croot, "scale", 1, (0.02, 0.02, 0.02)); key(croot, "scale", 6, (0.55, 0.55, 0.55)); key(croot, "scale", 10, (1.0, 1.0, 1.0))
key_socket(EM_CIRCLE.inputs["Strength"], 1, 0.0); key_socket(EM_CIRCLE.inputs["Strength"], 5, 4.0); key_socket(EM_CIRCLE.inputs["Strength"], 10, 7.0)
key_socket(EM_CIRCLE.inputs["Strength"], 96, 7.0); key_socket(EM_CIRCLE.inputs["Strength"], 108, 1.0)
for f, v in [(1, 0.0), (6, 260.0), (12, 120.0), (60, 90.0), (95, 80.0), (108, 0.0)]:
    key(cl_d, "energy", f, v)
key(rune_root, "rotation_euler", 1, (0, 0, 0)); key(rune_root, "rotation_euler", 108, (0, 0, 1.4))
key(star_root, "rotation_euler", 1, (0, 0, 0)); key(star_root, "rotation_euler", 108, (0, 0, -0.9))
key(rune_root, "scale", 1, (0.02, 0.02, 0.02)); key(rune_root, "scale", 10, (1, 1, 1))
key(star_root, "scale", 1, (0.02, 0.02, 0.02)); key(star_root, "scale", 10, (1, 1, 1))

# ------------------------------------------------------------------ energy particles gather
pmesh = bpy.data.meshes.new("PART_mesh")
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.045); bm.to_mesh(pmesh); bm.free()
pmesh.materials.append(M_PART)
for i in range(44):
    ob = bpy.data.objects.new("PART_%02d" % i, pmesh); sc.collection.objects.link(ob)
    ang = random.uniform(0, 6.28); rad = random.uniform(1.8, 3.6); h = random.uniform(-0.9, 1.8)
    start = P0 + Vector((math.cos(ang) * rad, math.sin(ang) * rad * 0.7, h))
    # spiral path: three keys turning toward the staff tip
    mid_a = P0 + Vector((math.cos(ang + 1.4) * rad * 0.55, math.sin(ang + 1.4) * rad * 0.45, h * 0.55 + 0.2))
    mid_b = P0 + Vector((math.cos(ang + 2.6) * rad * 0.22, math.sin(ang + 2.6) * rad * 0.2, h * 0.2 + 0.1))
    t_start = random.randint(10, 34); t_end = random.randint(48, 62)
    s = random.uniform(0.5, 1.3)
    for fr, pos in [(t_start, start), ((t_start + t_end) // 2, mid_a), (t_end - 2, mid_b), (t_end, P0)]:
        ob.location = pos; ob.keyframe_insert("location", frame=fr)
    for fr, sv in [(t_start - 1, 0.0), (t_start + 1, s), (t_end, s * 0.9), (t_end + 2, 0.0)]:
        ob.scale = (sv, sv, sv); ob.keyframe_insert("scale", frame=fr)

# ------------------------------------------------------------------ fireball assembly
fb = empty("FIREBALL_ROOT", P0)


def ease_keys_times():
    return [(46, 0.0), (52, 0.45), (60, 1.0), (66, 0.96), (74, 1.05)]


# core
core = sphere_obj("FB_Core", 0.17, (0, 0, 0), M_CORE, subdiv=3)
core.parent = fb
for fr, sv in ease_keys_times():
    core.scale = (sv, sv, sv); core.keyframe_insert("scale", frame=fr)
# core noise animation (shader time)
for fr, w in [(44, 0.0), (74, 2.6)]:
    N_CORE.inputs["W"].default_value = w; N_CORE.inputs["W"].keyframe_insert("default_value", frame=fr)
for fr, st in [(46, 0.0), (58, 4.0), (74, 5.5), (90, 5.5), (91, 0.0)]:
    key_socket(EM_CORE.inputs["Strength"], fr, st)


# flame shells (displaced sphere geometry, noise-driven transparency)
def flame_shell(name, radius, seed, mat, stretch=1.0):
    r = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        p = v.co.copy()
        n1 = noise.noise(Vector((p.x * 2.2 + seed, p.y * 2.2, p.z * 2.2 + seed)))
        n2 = noise.noise(Vector((p.x * 5.0, p.y * 5.0 + seed, p.z * 5.0)))
        up = max(0.0, p.z / radius)
        k = 1.0 + 0.28 * n1 + 0.14 * n2 + 0.55 * up * up
        v.co = Vector((p.x * k, p.y * k, p.z * k * (1.15 + 0.35 * up) * stretch))
    for f in bm.faces: f.smooth = True
    ob = add_mesh(name, bm, [mat]); ob.parent = fb
    return ob


shell1 = flame_shell("FB_Flame_Inner", 0.25, 3.0, M_FLAME, 1.0)
shell2 = flame_shell("FB_Flame_Outer", 0.36, 9.0, M_FLAME, 1.0)
shell3 = flame_shell("FB_Flame_Wisp", 0.46, 17.0, M_FLAME, 1.1)
for sh in (shell1, shell2, shell3):
    for fr, sv in ease_keys_times():
        sh.scale = (sv, sv, sv); sh.keyframe_insert("scale", frame=fr)
    for fr, sv in [(90, 1.05), (91, 0.0)]:
        sh.scale = (sv, sv, sv); sh.keyframe_insert("scale", frame=fr)
for fr, w in [(44, 0.0), (74, 3.4), (92, 4.2)]:
    N_FLAME.inputs["W"].default_value = w; N_FLAME.inputs["W"].keyframe_insert("default_value", frame=fr)
for fr, st in [(46, 0.0), (58, 2.6), (74, 3.4), (90, 3.4), (91, 0.0)]:
    key_socket(EM_FLAME.inputs["Strength"], fr, st)
# slow spin of the shells inside the root
for sh, spd in [(shell1, 0.5), (shell2, -0.35), (shell3, 0.22)]:
    key(sh, "rotation_euler", 46, (0, 0, 0)); key(sh, "rotation_euler", 108, (0, 0, spd * 4))

# embers orbiting the fireball (children, animated locally)
emesh = bpy.data.meshes.new("EMBER_mesh")
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.028); bm.to_mesh(emesh); bm.free()
emesh.materials.append(M_SPARK)
for i in range(34):
    ob = bpy.data.objects.new("FB_Ember_%02d" % i, emesh); sc.collection.objects.link(ob); ob.parent = fb
    a0 = random.uniform(0, 6.28); rr = random.uniform(0.32, 0.85); hh = random.uniform(-0.35, 0.75)
    spin = random.uniform(-2.6, 2.6); rise = random.uniform(0.3, 1.1)
    for fr in (46, 60, 76, 90, 91):
        tt = (fr - 46) / 44.0
        a = a0 + spin * tt * 2.2
        rad = rr * (1.0 + 0.5 * tt)
        z = hh + rise * tt
        ob.location = (math.cos(a) * rad, math.sin(a) * rad, z)
        ob.keyframe_insert("location", frame=fr)
    for fr, sv in [(45, 0.0), (52, 1.0), (74, 1.0), (90, 1.0), (91, 0.0)]:
        s = sv * random.uniform(0.6, 1.4)
        ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=fr)

# smoke trail volume around the fireball (density animated)
smoke_fb = sphere_obj("FB_SmokeVolume", 0.9, (0, 0.25, 0.15), M_SMOKE_FB, subdiv=2)
smoke_fb.parent = fb
for fr, sv in [(52, 0.0), (62, 0.75), (74, 1.0), (90, 1.15), (91, 0.0)]:
    smoke_fb.scale = (sv, sv, sv); smoke_fb.keyframe_insert("scale", frame=fr)
for fr, w in [(50, 0.0), (92, 2.6)]:
    N_SMOKE_FB.inputs["W"].default_value = w; N_SMOKE_FB.inputs["W"].keyframe_insert("default_value", frame=fr)

# fireball light
fl_d = bpy.data.lights.new("L_Fireball", "POINT"); fl_d.color = (1.0, 0.45, 0.12); fl_d.energy = 0.0; fl_d.shadow_soft_size = 0.25
fl = link_obj(bpy.data.objects.new("L_Fireball", fl_d)); fl.location = P0
for fr in (46, 52, 60, 74, 80, 86, 90):
    t = (fr - 46) / 44.0
    if fr < 75:
        fl.location = P0
    else:
        tt = (fr - 74) / 16.0
        fl.location = P0.lerp(P1, tt) + Vector((0, 0, math.sin(tt * math.pi) * 0.55))
    fl.keyframe_insert("location", frame=fr)
for fr, e in [(46, 0), (52, 260), (60, 620), (74, 620), (82, 780), (90, 900), (91, 0)]:
    key(fl_d, "energy", fr, e)

# fireball launch path
for fr in (74, 78, 82, 86, 90):
    tt = (fr - 74) / 16.0
    fb.location = P0.lerp(P1, tt) + Vector((0, 0, math.sin(tt * math.pi) * 0.55))
    fb.keyframe_insert("location", frame=fr)
# stretch flames along travel direction during flight (scale y)
for sh in (shell1, shell2, shell3):
    for fr, sy in [(74, 1.0), (82, 1.55), (90, 1.15)]:
        base = sh.scale[0]
        sh.scale = (base * 0.85, base * sy, base * 0.9); sh.keyframe_insert("scale", frame=fr)
for fr, sv in [(90, 1.0), (91, 0.0)]:
    core.scale = (sv, sv, sv); core.keyframe_insert("scale", frame=fr)
for p in (core,):
    for fr, sy in [(74, 1.0), (82, 1.4), (90, 1.0)]:
        b = 1.0 if fr != 82 else 0.92
        p.scale = (b * 0.9, b * sy, b * 0.9); p.keyframe_insert("scale", frame=fr)

# ------------------------------------------------------------------ impact explosion at P1
flash = sphere_obj("EX_Flash", 0.55, P1, M_FLASH, subdiv=2)
for fr, sv in [(88, 0.0), (90, 0.5), (92, 1.5), (95, 2.3), (99, 2.7)]:
    flash.scale = (sv, sv, sv); flash.keyframe_insert("scale", frame=fr)
for fr, st in [(88, 0.0), (90, 15.0), (91, 9.0), (93, 3.0), (95, 0.0)]:
    key_socket(EM_FLASH.inputs["Strength"], fr, st)

shock = torus_obj("EX_ShockRing", 0.8, 0.05, (P1.x, P1.y, 0.14), M_SHOCK, segs=72, sides=8)
for fr, sv in [(90, 0.08), (94, 1.3), (100, 2.4), (108, 3.2)]:
    shock.scale = (sv, sv, sv * 0.6); shock.keyframe_insert("scale", frame=fr)
for fr, st in [(90, 0.0), (92, 14.0), (98, 4.0), (104, 0.0)]:
    key_socket(EM_SHOCK.inputs["Strength"], fr, st)

# sparks: ballistic keyframed trajectories
smesh = bpy.data.meshes.new("SPARK_mesh")
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.026); bm.to_mesh(smesh); bm.free()
smesh.materials.append(M_SPARK)
for i in range(84):
    ob = bpy.data.objects.new("EX_Spark_%02d" % i, smesh); sc.collection.objects.link(ob)
    a = random.uniform(0, 6.28); el = random.uniform(-0.2, 1.2); sp = random.uniform(2.2, 7.5)
    v = Vector((math.cos(a) * math.cos(el) * sp, math.sin(a) * math.cos(el) * sp, math.sin(el) * sp + 1.4))
    s = random.uniform(0.6, 1.8)
    for fr in range(90, 109, 2):
        t = (fr - 90) / 24.0
        pos = P1 + v * t + Vector((0, 0, -4.9 * t * t))
        ob.location = pos; ob.keyframe_insert("location", frame=fr)
    for fr, sv in [(89, 0.0), (90, s), (104, s * 0.7), (108, 0.0)]:
        ob.scale = (sv, sv, sv); ob.keyframe_insert("scale", frame=fr)

# debris chunks from the target rock
for i in range(10):
    d = sphere_obj("EX_Debris_%02d" % i, random.uniform(0.08, 0.18), P1, M_ROCK, subdiv=1)
    a = random.uniform(0, 6.28); sp = random.uniform(1.8, 4.6)
    v = Vector((math.cos(a) * sp * 0.8, math.sin(a) * sp * 0.8, random.uniform(2.0, 4.2)))
    for fr in range(90, 109, 2):
        t = (fr - 90) / 24.0
        d.location = P1 + v * t + Vector((0, 0, -4.9 * t * t)); d.keyframe_insert("location", frame=fr)
        d.rotation_euler = (t * 6 + i, t * 4, i)
        d.keyframe_insert("rotation_euler", frame=fr)

# explosion smoke volume
smoke_ex = sphere_obj("EX_SmokeVolume", 1.0, (P1.x, P1.y + 0.2, P1.z + 0.3), M_SMOKE_EX, subdiv=2)
for fr, sv in [(90, 0.15), (94, 0.95), (100, 1.4), (108, 1.7)]:
    smoke_ex.scale = (sv, sv, sv * 0.9); smoke_ex.keyframe_insert("scale", frame=fr)
for fr, w in [(88, 0.0), (108, 3.0)]:
    N_SMOKE_EX.inputs["W"].default_value = w; N_SMOKE_EX.inputs["W"].keyframe_insert("default_value", frame=fr)
for fr, d in [(88, 0.0), (93, 0.26), (100, 0.18), (108, 0.05)]:
    key_socket(DENS_EX.inputs[1], fr, d)

# explosion light (lights the forest for real)
el_d = bpy.data.lights.new("L_Explosion", "POINT"); el_d.color = (1.0, 0.52, 0.18); el_d.energy = 0.0; el_d.shadow_soft_size = 0.6
el = link_obj(bpy.data.objects.new("L_Explosion", el_d)); el.location = P1 + Vector((0, 0, 0.3))
for fr, e in [(89, 0.0), (91, 12000.0), (95, 5000.0), (101, 1200.0), (108, 260.0)]:
    key(el_d, "energy", fr, e)

# ------------------------------------------------------------------ world, mist, camera
w = bpy.data.worlds.new("WORLD_Dusk"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(2.0); sky.sun_rotation = math.radians(200); sky.sun_disc = False
bg.inputs["Strength"].default_value = 0.12
w.node_tree.links.new(sky.outputs[0], bg.inputs["Color"])

sun_d = bpy.data.lights.new("SUN_RimDusk", "SUN"); sun_d.energy = 0.45; sun_d.color = (0.55, 0.68, 1.0); sun_d.angle = math.radians(3)
sun = link_obj(bpy.data.objects.new("SUN_RimDusk", sun_d))
sun.rotation_euler = (Vector((0, 0, 0)) - Vector((-8, 18, 9))).to_track_quat("-Z", "Y").to_euler()

# thin mist so the fire glow reads in the air
mm = bpy.data.materials.new("MAT_Mist"); mm.use_nodes = True
nt = mm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.5, 0.58, 0.75, 1); vol.inputs["Density"].default_value = 0.0045; vol.inputs["Anisotropy"].default_value = 0.55
nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); mist_me = bpy.data.meshes.new("MIST"); bm.to_mesh(mist_me); bm.free()
mist = link_obj(bpy.data.objects.new("MIST", mist_me)); mist.location = (2, 4, 3.5); mist.scale = (34, 34, 7); mist_me.materials.append(mm)

cam_d = bpy.data.cameras.new("CAM_Spell"); cam_d.lens = 30; cam_d.sensor_width = 36
cam = link_obj(bpy.data.objects.new("CAM_Spell", cam_d)); sc.camera = cam
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 7.5; cam_d.dof.aperture_fstop = 4.0
for fr, loc in [(1, Vector((-1.35, -6.6, 1.65))), (74, Vector((-0.85, -6.45, 1.7))), (108, Vector((0.25, -6.9, 1.8)))]:
    cam.location = loc; cam.keyframe_insert("location", frame=fr)
    cam.rotation_euler = (Vector((2.4, 0.6, 1.35)) - loc).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("rotation_euler", frame=fr)

# ------------------------------------------------------------------ render settings
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.volume_bounces = 1
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 12
sc.cycles.volume_step_rate = 3.0
sc.cycles.sample_clamp_indirect = 8.0
sc.render.threads_mode = "FIXED"; sc.render.threads = 2
sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.0

# linear interpolation for all keyframes so timing is predictable
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
for mat in bpy.data.materials:
    if mat.node_tree and mat.node_tree.animation_data and mat.node_tree.animation_data.action:
        for fc in mat.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

print("BUILD_TIME", round(time.time() - T0, 1))
if BLEND_PATH:
    os.makedirs(os.path.dirname(os.path.abspath(BLEND_PATH)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND_PATH))
    print("SAVED_BLEND", BLEND_PATH, round(os.path.getsize(BLEND_PATH) / 1e6, 2), "MB")
if STILL:
    sc.frame_set(int(STILL))
    sc.render.filepath = os.path.abspath(STILL_PATH)
    t1 = time.time(); bpy.ops.render.render(write_still=True)
    print("STILL_TIME", round(time.time() - t1, 1), "s frame", STILL, RX, "x", RY, "samples", SAMPLES)
if "--frames" in ARGS:
    os.makedirs(OUTDIR, exist_ok=True)
    times = []
    for fr in range(F_START, F_END + 1):
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(OUTDIR, "f_%04d.png" % fr)
        t1 = time.time()
        if "--overwrite" not in ARGS and os.path.exists(sc.render.filepath):
            continue
        bpy.ops.render.render(write_still=True)
        times.append(round(time.time() - t1, 1))
    print("FRAMES_DONE", F_START, F_END, "times", times)
