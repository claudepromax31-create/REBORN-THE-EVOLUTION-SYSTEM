"""Procedural 3D environments for Episode 1."""
import bpy, math, random
from mathutils import Vector, noise
from lib import (mat, emit_mat, sphere, cyl, box, torus, plane, empty, world_gradient, world_color,
                 sun, area_light, point_light)


def noise2(x, y, s=1.0):
    return noise.noise(Vector((x * s, y * s, 0.37)))


# ----------------------------------------------------------------- trees
def tree(name, loc, height=7.0, spread=1.0, leaf=(0.16, 0.42, 0.14), trunk=(0.22, 0.15, 0.10),
         seed=0, blobs=6, conifer=False, rot_z=0.0):
    rng = random.Random(seed)
    root = empty(name + "_root", loc)
    root.rotation_euler = (0, 0, rot_z)
    m_trunk = mat("M_trunk", trunk, 0.9, 0.08)
    m_leaf = mat("M_leaf_%d" % (seed % 5), leaf, 0.75, 0.14)
    m_leaf2 = mat("M_leaf2_%d" % (seed % 5), tuple(min(1, c * 1.25) for c in leaf), 0.75, 0.18)
    r = 0.035 * height
    cyl(name + "_trunk", (0, 0, height * 0.42), r, height * 0.84, m_trunk, root, radius2=r * 0.45, verts=10)
    # a couple of root flares and branches
    for i in range(3):
        a = rng.uniform(0, 6.28)
        cyl(name + "_root%d" % i, (math.cos(a) * r * 1.3, math.sin(a) * r * 1.3, 0.12), r * 0.5, r * 3.4, m_trunk, root,
            rot=(math.radians(72) * math.sin(a), math.radians(72) * math.cos(a), 0), radius2=r * 0.2, verts=8)
    if conifer:
        for i in range(4):
            z = height * (0.35 + 0.15 * i)
            cyl(name + "_tier%d" % i, (0, 0, z), height * 0.20 * (1 - 0.18 * i) * spread, height * 0.30, m_leaf, root,
                radius2=0.02, verts=14)
        return root
    for i in range(3):
        a = rng.uniform(0, 6.28)
        z = height * rng.uniform(0.45, 0.72)
        ln = height * rng.uniform(0.28, 0.42)
        cyl(name + "_br%d" % i, (math.cos(a) * ln * 0.4, math.sin(a) * ln * 0.4, z + ln * 0.35), r * 0.34, ln, m_trunk, root,
            rot=(math.radians(52) * math.sin(a), -math.radians(52) * math.cos(a), 0), radius2=r * 0.14, verts=8)
    for i in range(blobs):
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(0.0, 0.45) * height * 0.22 * spread
        z = height * rng.uniform(0.68, 1.0)
        s = height * rng.uniform(0.16, 0.27) * spread
        sphere(name + "_leaf%d" % i, (math.cos(a) * rr, math.sin(a) * rr, z), (s, s, s * rng.uniform(0.62, 0.85)),
               m_leaf if i % 2 else m_leaf2, root, seg=12, ring=8)
    return root


def scatter_trees(names, count, xr, yr, zfn, avoid=None, rng=None, hmin=5.0, hmax=9.5, **kw):
    rng = rng or random.Random(5)
    out = []
    tries = 0
    while len(out) < count and tries < count * 30:
        tries += 1
        x = rng.uniform(*xr); y = rng.uniform(*yr)
        if avoid and avoid(x, y):
            continue
        out.append(tree("%s_%d" % (names, len(out)), (x, y, zfn(x, y)), height=rng.uniform(hmin, hmax),
                        seed=rng.randint(0, 9999), rot_z=rng.uniform(0, 6.28), **kw))
    return out


# ----------------------------------------------------------------- A. modern Japan street
def env_street():
    rng = random.Random(3)
    world_gradient((0.10, 0.14, 0.42), (0.95, 0.42, 0.18), 0.75)
    sun(dir_to=(0.60, 0.50, -0.22), energy=4.5, color=(1.0, 0.62, 0.34), angle=0.06)
    m_asph = mat("M_asphalt", (0.11, 0.11, 0.13), 0.85, 0.06)
    m_pave = mat("M_pave", (0.42, 0.40, 0.38), 0.85, 0.1)
    m_line = mat("M_roadline", (0.92, 0.90, 0.84), 0.7, 0.22)
    m_wall = mat("M_wall1", (0.78, 0.70, 0.60), 0.85, 0.15)
    m_wall2 = mat("M_wall2", (0.62, 0.60, 0.66), 0.85, 0.14)
    m_roof = mat("M_roof", (0.20, 0.18, 0.22), 0.8, 0.08)
    m_win = emit_mat("M_window_warm", (1.0, 0.78, 0.42), 3.0)
    m_wood = mat("M_wood", (0.30, 0.19, 0.11), 0.8, 0.1)
    m_pole = mat("M_pole", (0.25, 0.25, 0.27), 0.8, 0.1)
    m_metal = mat("M_metal", (0.35, 0.36, 0.4), 0.4, 0.2, 0.5)
    # road along X
    plane("road", (0, 0, 0), (90, 7.0, 1), m_asph)
    plane("sidewalk_n", (0, -5.2, 0.12), (90, 3.4, 1), m_pave)
    plane("sidewalk_f", (0, 5.2, 0.12), (90, 3.4, 1), m_pave)
    # kerbs
    box("kerb_n", (0, -3.55, 0.08), (90, 0.14, 0.16), m_pave)
    box("kerb_f", (0, 3.55, 0.08), (90, 0.14, 0.16), m_pave)
    # centre dashes
    for i in range(-12, 14):
        box("dash%d" % i, (i * 3.5, 0, 0.005), (1.8, 0.12, 0.01), m_line)
    # zebra crossing at x = 13
    for i in range(7):
        box("zebra%d" % i, (13.0, -2.85 + i * 0.95, 0.006), (3.2, 0.45, 0.012), m_line)
    box("stopline", (10.6, -1.7, 0.006), (0.35, 3.2, 0.012), m_line)
    # traffic light pole
    cyl("tl_pole", (10.2, -4.2, 2.2), 0.07, 4.4, m_pole)
    box("tl_head", (10.2, -3.85, 4.3), (0.28, 0.22, 0.78), m_pole)
    for k, (dz, col, st) in enumerate(((0.24, (1.0, 0.15, 0.1), 0.6), (0.0, (1.0, 0.75, 0.15), 0.6), (-0.24, (0.25, 1.0, 0.5), 7.0))):
        sphere("tl_lamp%d" % k, (10.2, -3.72, 4.3 + dz), (0.08, 0.03, 0.08), emit_mat("M_tl%d" % k, col, st), seg=12, ring=8)
    # street lamps on the far side
    for x in (-14, -3, 8):
        cyl("lamp_pole_%d" % x, (x, 5.0, 2.3), 0.06, 4.6, m_pole)
        cyl("lamp_arm_%d" % x, (x, 4.5, 4.6), 0.05, 1.1, m_pole, rot=(math.radians(90), 0, 0))
        sphere("lamp_bulb_%d" % x, (x, 3.95, 4.55), (0.14, 0.14, 0.10), emit_mat("M_lamp", (1.0, 0.82, 0.55), 9.0), seg=12, ring=8)
    # utility poles and wires on the far side
    for x in (-16, -6, 4, 14):
        cyl("util_%d" % x, (x, 6.0, 4.0), 0.11, 8.0, m_pole, verts=10)
        box("util_bar_%d" % x, (x, 6.0, 7.3), (0.12, 1.8, 0.10), m_pole)
    for i, x in enumerate((-16, -6, 4, 14)):
        if i < 3:
            for dy in (-0.7, 0.7):
                cyl("wire_%d_%s" % (i, dy), (x + 5, 6.0 + dy * 0.5, 7.55), 0.018, 10.06, m_pole, rot=(0, math.radians(90), 0), verts=6)
    # houses behind the far sidewalk
    xs = -26.0
    idx = 0
    while xs < 26:
        w = rng.uniform(4.2, 6.0)
        h = rng.uniform(3.6, 6.4)
        d = 5.5
        cx = xs + w / 2
        box("house%d" % idx, (cx, 8.4 + d / 2, h / 2), (w, d, h), m_wall if idx % 2 else m_wall2)
        # pyramid roof
        cyl("roof%d" % idx, (cx, 8.4 + d / 2, h + 0.75), w * 0.80, 1.5, m_roof, rot=(0, 0, math.radians(45)), verts=4)
        # windows facing the road (-Y)
        for k in range(2):
            wx = cx - w * 0.22 + k * w * 0.44
            for wz in (1.35, 3.1) if h > 4.6 else (1.6,):
                box("hwin%d_%d_%s" % (idx, k, wz), (wx, 8.36, wz), (1.15, 0.05, 1.0),
                    m_win if rng.random() < 0.75 else mat("M_win_dark", (0.10, 0.12, 0.18), 0.3, 0.15))
        xs += w + rng.uniform(0.5, 1.4)
        idx += 1
    # vending machine
    box("vm", (-0.8, 6.0, 0.95), (1.05, 0.75, 1.9), mat("M_vm", (0.88, 0.88, 0.92), 0.4, 0.25))
    box("vm_face", (-0.8, 5.61, 1.15), (0.86, 0.03, 1.05), emit_mat("M_vm_light", (0.75, 0.9, 1.0), 2.6))
    for k, col in enumerate(((1, 0.2, 0.2), (0.2, 0.6, 1), (1, 0.8, 0.2))):
        box("vm_btn%d" % k, (-1.10 + k * 0.30, 5.58, 0.38), (0.2, 0.03, 0.08), emit_mat("M_vmb%d" % k, col, 3.0))
    # cherry trees
    for i, x in enumerate((-10.5, 1.2, 16.0)):
        tree("sakura%d" % i, (x, 5.4, 0.12), height=4.6, spread=1.35, leaf=(1.0, 0.62, 0.76), trunk=(0.25, 0.17, 0.14), seed=40 + i, blobs=7)
    # bakery at x = 4.2 on the far side
    bx = 4.2
    m_bwall = mat("M_bakery", (0.94, 0.86, 0.72), 0.8, 0.2)
    box("bakery_wall_l", (bx - 2.7, 8.6, 2.3), (0.2, 4.4, 4.6), m_bwall)
    box("bakery_wall_r", (bx + 2.7, 8.6, 2.3), (0.2, 4.4, 4.6), m_bwall)
    box("bakery_roofslab", (bx, 8.6, 4.5), (5.6, 4.4, 0.2), m_bwall)
    box("bakery_floor", (bx, 8.6, 0.15), (5.6, 4.4, 0.1), m_wood)
    box("bakery_front_l", (bx - 2.23, 6.44, 2.3), (1.14, 0.14, 4.6), m_bwall)
    box("bakery_front_top", (bx, 6.44, 3.66), (3.4, 0.14, 1.9), m_bwall)
    box("bakery_front_bot", (bx, 6.44, 0.38), (3.4, 0.14, 0.56), m_bwall)
    cyl("bakery_roof", (bx, 8.6, 5.05), 4.1, 1.4, mat("M_bakery_roof", (0.62, 0.25, 0.20), 0.8, 0.15), rot=(0, 0, math.radians(45)), verts=4)
    box("bakery_frame_l", (bx - 1.66, 6.34, 1.65), (0.12, 0.10, 2.1), m_wood)
    box("bakery_frame_r", (bx + 1.66, 6.34, 1.65), (0.12, 0.10, 2.1), m_wood)
    box("bakery_frame_t", (bx, 6.34, 2.66), (3.5, 0.10, 0.12), m_wood)
    box("bakery_sill", (bx, 6.25, 0.66), (3.5, 0.30, 0.12), m_wood)
    box("bakery_door", (bx + 2.0, 6.37, 1.25), (1.0, 0.06, 2.3), m_wood)
    box("bakery_sign", (bx, 6.30, 3.65), (3.4, 0.10, 0.62), mat("M_sign", (0.28, 0.16, 0.10), 0.7, 0.2))
    # awning stripes
    for k in range(6):
        box("awn%d" % k, (bx - 1.5 + k * 0.6, 5.95, 2.95), (0.58, 1.1, 0.06),
            mat("M_awn_a", (0.78, 0.22, 0.2), 0.8, 0.2) if k % 2 == 0 else mat("M_awn_b", (0.96, 0.93, 0.85), 0.8, 0.22), rot=(math.radians(22), 0, 0))
    # bread display inside the window
    for k in range(5):
        sphere("loaf%d" % k, (bx - 1.2 + k * 0.6, 6.48, 0.92), (0.20, 0.14, 0.11), mat("M_bread", (0.80, 0.52, 0.22), 0.7, 0.3), seg=14, ring=8)
    # shop interior back wall and counter
    box("bakery_back", (bx, 10.6, 2.2), (5.4, 0.2, 4.4), mat("M_bakery_in", (0.55, 0.40, 0.26), 0.8, 0.25))
    box("bakery_counter", (bx, 8.2, 0.95), (4.6, 0.6, 1.0), m_wood)
    # festival poster
    box("poster", (-4.5, 6.02, 2.0), (1.1, 0.05, 1.5), emit_mat("M_poster", (0.95, 0.55, 0.25), 1.2))
    # power box, bikes
    box("pbox", (7.2, 5.8, 0.6), (0.6, 0.4, 1.0), m_metal)
    return dict(road_y=0.0)


# ----------------------------------------------------------------- B. the space between
def env_void():
    w = world_gradient((0.008, 0.008, 0.035), (0.018, 0.018, 0.06), 1.0)
    # stars in the world shader
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 160.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.9, 0.92, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.05
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    mixn = nt.nodes.new("ShaderNodeMixRGB")
    mixn.inputs["Color1"].default_value = (0.015, 0.015, 0.05, 1)
    nt.links.new(ramp.outputs["Color"], mixn.inputs["Color2"])
    nt.links.new(mixn.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.4
    # dark glossy floor to catch the light
    m_floor = mat("M_void_floor", (0.015, 0.015, 0.04), 0.45, 0.02)
    cyl("void_floor", (0, 0, -0.01), 6.5, 0.02, m_floor, verts=48)
    # glow disc under Elaria
    torus("void_ring", (0, 0, 0.02), 2.4, 0.03, emit_mat("M_void_ring", (1.0, 0.82, 0.45), 5.0))
    torus("void_ring2", (0, 0, 0.02), 3.1, 0.02, emit_mat("M_void_ring2", (1.0, 0.88, 0.6), 2.5))
    return dict()


# ----------------------------------------------------------------- C. Astoria forest and stream
def env_forest(stream=True, clearing=False, road_side=False):
    rng = random.Random(21)
    world_gradient((0.30, 0.50, 0.85), (0.85, 0.86, 0.78), 1.15)
    sun(dir_to=(0.35, 0.55, -0.55), energy=4.2, color=(1.0, 0.93, 0.78), angle=0.05)
    m_ground = mat("M_forest_ground", (0.13, 0.24, 0.09), 0.9, 0.10)
    m_ground2 = mat("M_forest_ground2", (0.22, 0.30, 0.12), 0.9, 0.12)
    m_rock = mat("M_rock", (0.36, 0.36, 0.34), 0.9, 0.10)
    m_water = mat("M_water", (0.10, 0.40, 0.62), 0.06, 0.22, 0.0)
    m_grass = mat("M_grass_blade", (0.24, 0.50, 0.16), 0.8, 0.16)

    def zf(x, y):
        base = 0.55 * noise2(x, y, 0.035) + 0.15 * noise2(x, y, 0.12)
        if stream:
            base -= 0.55 * math.exp(-((y - 4.2) ** 2) / 6.0)
        return base

    # ground grid
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=90, location=(0, 4, 0))
    g = bpy.context.object
    g.name = "terrain"
    for v in g.data.vertices:
        v.co.z = zf(v.co.x, v.co.y)
    g.data.materials.append(m_ground2)
    bpy.ops.object.shade_smooth()
    if stream:
        # winding stream strip
        pts = []
        for i in range(-30, 31):
            t = i / 6.0
            pts.append((t, 4.2 + 0.7 * math.sin(t * 0.55), -0.22))
        for i in range(len(pts) - 1):
            x0, y0, z0 = pts[i]; x1, y1, z1 = pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            box("stream%d" % i, ((x0 + x1) / 2, (y0 + y1) / 2, -0.20), (L * 1.05, 2.1, 0.04), m_water, rot=(0, 0, math.atan2(dy, dx)))
        for i in range(14):
            x = rng.uniform(-10, 10); y = rng.uniform(2.6, 6.0)
            sphere("srock%d" % i, (x, y, -0.08), (rng.uniform(0.18, 0.42), rng.uniform(0.15, 0.3), rng.uniform(0.12, 0.24)), m_rock, seg=10, ring=6)
        # little waterfall sparkle / foam
        for i in range(8):
            x = rng.uniform(-8, 8); y = 4.2 + 0.7 * math.sin(x * 0.55 / 1) * 0.55
            sphere("foam%d" % i, (x, y + rng.uniform(-0.5, 0.5), -0.17), (0.14, 0.10, 0.02), emit_mat("M_foam", (0.85, 0.95, 1.0), 1.2), seg=8, ring=4)
    # tree scatter around the stage
    def avoid(x, y):
        if abs(x) < 7.5 and -3.5 < y < (7.5 if not stream else 6.4):
            return True
        if clearing and -9 < x < 9 and -9 < y < 9:
            return True
        return False
    scatter_trees("tree", 46, (-34, 34), (-30, 34), zf, avoid=avoid, rng=rng, hmin=6.0, hmax=11.0)
    # near hero trees
    for i, (x, y) in enumerate(((-8.5, -1.0), (8.8, 0.0), (-6.5, 8.5), (7.5, 9.5))):
        if clearing and abs(x) < 9 and abs(y) < 9:
            continue
        tree("hero_tree%d" % i, (x, y, zf(x, y)), height=rng.uniform(9.0, 12.0), spread=1.15, seed=100 + i, blobs=8)
    # bushes and ferns
    m_bush = mat("M_bush", (0.16, 0.36, 0.12), 0.85, 0.12)
    m_bush2 = mat("M_bush2", (0.26, 0.44, 0.16), 0.85, 0.16)
    for i in range(40):
        x = rng.uniform(-22, 22); y = rng.uniform(-16, 26)
        if avoid(x, y) or (stream and abs(y - 4.2) < 1.4):
            continue
        s = rng.uniform(0.35, 0.85)
        sphere("bush%d" % i, (x, y, zf(x, y) + s * 0.45), (s, s, s * 0.7), m_bush if i % 2 else m_bush2, seg=10, ring=6)
    # grass tufts scattered on the stage area
    for i in range(140):
        x = rng.uniform(-14, 14); y = rng.uniform(-10, 6 if stream else 12)
        if stream and abs(y - 4.2) < 1.3:
            continue
        for k in range(3):
            cyl("grass%d_%d" % (i, k), (x + rng.uniform(-0.10, 0.10), y + rng.uniform(-0.1, 0.1), zf(x, y) + 0.14),
                0.035, 0.30, m_grass, rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0), radius2=0.002, verts=6)
    # rocks
    for i in range(8):
        x = rng.uniform(-12, 12); y = rng.uniform(-8, 10)
        s = rng.uniform(0.3, 0.9)
        sphere("rock%d" % i, (x, y, zf(x, y) + s * 0.2), (s, s * 0.8, s * 0.55), m_rock, seg=10, ring=6, rot=(0, 0, rng.uniform(0, 3)))
    return dict(zf=zf)


# ----------------------------------------------------------------- D. goblin camp clearing
def env_clearing():
    rng = random.Random(33)
    world_gradient((0.34, 0.52, 0.84), (0.88, 0.86, 0.74), 1.2)
    sun(dir_to=(-0.35, 0.5, -0.6), energy=4.0, color=(1.0, 0.92, 0.76), angle=0.05)
    m_ground = mat("M_clear_ground", (0.20, 0.26, 0.10), 0.92, 0.10)
    m_dirt = mat("M_dirt", (0.38, 0.29, 0.19), 0.95, 0.08)
    m_rock = mat("M_rock", (0.36, 0.36, 0.34), 0.9, 0.10)
    m_wood = mat("M_camp_wood", (0.33, 0.20, 0.11), 0.85, 0.1)
    m_leaf = mat("M_leaf_0", (0.16, 0.42, 0.14), 0.75, 0.14)

    def zf(x, y):
        return 0.25 * noise2(x, y, 0.05)

    plane("clear_ground", (0, 4, 0), (90, 90, 1), m_ground)
    # dirt patch in the middle
    cyl("clearing_dirt", (0.5, 2.2, 0.02), 7.5, 0.04, m_dirt, verts=32)
    def avoid(x, y):
        return (x / 10.0) ** 2 + ((y - 2.2) / 9.0) ** 2 < 1.0
    scatter_trees("tree", 36, (-32, 32), (-26, 32), zf, avoid=avoid, rng=rng, hmin=6.5, hmax=11.5)
    for i in range(26):
        a = rng.uniform(0, 6.28); r = rng.uniform(8.5, 14)
        x, y = math.cos(a) * r, 2.2 + math.sin(a) * r * 0.9
        s = rng.uniform(0.35, 0.8)
        sphere("cbush%d" % i, (x, y, s * 0.45), (s, s, s * 0.7), mat("M_cbush%d" % (i % 2), (0.16, 0.36, 0.12) if i % 2 else (0.26, 0.44, 0.16), 0.85, 0.14), seg=10, ring=6)
    for i in range(60):
        x = rng.uniform(-10, 10); y = rng.uniform(-7, 11)
        for k in range(2):
            cyl("cgrass%d_%d" % (i, k), (x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.1, 0.1), 0.16), 0.035, 0.32,
                mat("M_grass_blade", (0.24, 0.50, 0.16), 0.8, 0.16), rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0), radius2=0.002, verts=6)
    # --- campfire at (0, 3.0)
    fx, fy = 0.0, 3.2
    for i in range(5):
        a = i * 1.256
        cyl("fire_log%d" % i, (fx + math.cos(a) * 0.22, fy + math.sin(a) * 0.22, 0.16), 0.06, 0.62, m_wood,
            rot=(math.radians(72) * math.sin(a), math.radians(72) * math.cos(a), 0), verts=8)
    for i in range(10):
        a = i * 0.628
        sphere("fire_stone%d" % i, (fx + math.cos(a) * 0.55, fy + math.sin(a) * 0.55, 0.07), (0.12, 0.12, 0.10), m_rock, seg=10, ring=6)
    m_flame = emit_mat("M_flame", (1.0, 0.42, 0.08), 9.0)
    m_flame2 = emit_mat("M_flame2", (1.0, 0.72, 0.22), 14.0)
    flame_root = empty("flame_root", (fx, fy, 0.25))
    for i in range(4):
        s = 0.26 - i * 0.05
        cyl("flame%d" % i, (0.06 * math.cos(i * 1.7), 0.06 * math.sin(i * 1.7), 0.20 + i * 0.12), s * 0.6, s * 1.7,
            m_flame if i < 2 else m_flame2, flame_root, radius2=0.005, verts=10, rot=(0.10 * math.sin(i * 2.1), 0.12 * math.cos(i * 1.3), 0))
    fire_light = point_light((fx, fy, 0.9), 180.0, (1.0, 0.55, 0.2), 0.4, "FireLight")
    # --- cooking pot on a tripod
    px, py = -1.5, 3.6
    for i in range(3):
        a = i * 2.094
        cyl("tripod%d" % i, (px + math.cos(a) * 0.33, py + math.sin(a) * 0.33, 0.72), 0.022, 1.5, m_wood,
            rot=(-math.sin(a) * 0.40, math.cos(a) * 0.40, 0), verts=8)
    sphere("pot", (px, py, 0.42), (0.30, 0.30, 0.26), mat("M_pot", (0.08, 0.08, 0.09), 0.35, 0.15, 0.6), seg=18, ring=10)
    torus("pot_rim", (px, py, 0.60), 0.27, 0.025, mat("M_pot", (0.08, 0.08, 0.09), 0.35, 0.15, 0.6))
    # --- Ereya's pole at (2.0, 2.6)
    ex, ey = 2.2, 2.6
    cyl("pole", (ex, ey, 1.25), 0.09, 2.5, m_wood)
    cyl("pole_bar", (ex, ey, 2.0), 0.05, 1.3, m_wood, rot=(0, math.radians(90), 0))
    for k in range(3):
        torus("rope%d" % k, (ex, ey, 1.02 + k * 0.10), 0.12, 0.025, mat("M_rope", (0.72, 0.62, 0.42), 0.9, 0.1))
    # --- stolen bags and a crate
    for i, (x, y, c) in enumerate(((3.8, 3.2, (0.55, 0.36, 0.2)), (4.3, 2.7, (0.30, 0.42, 0.5)), (-3.2, 3.0, (0.62, 0.5, 0.25)))):
        sphere("bag%d" % i, (x, y, 0.28), (0.40, 0.30, 0.30), mat("M_bag%d" % i, c, 0.85, 0.1), seg=12, ring=8)
    box("crate", (3.6, 3.9, 0.30), (0.8, 0.8, 0.6), m_wood, rot=(0, 0, 0.4))
    # bush where Ren hides (left foreground) at (-4.5, 0.2)
    for i in range(4):
        sphere("hide_bush%d" % i, (-4.6 + i * 0.35, 0.2 + (i % 2) * 0.3, 0.55), (0.75, 0.7, 0.62), m_leaf if i % 2 else mat("M_bush2", (0.26, 0.44, 0.16), 0.85, 0.16), seg=14, ring=8)
    return dict(fire=(fx, fy), fire_light=fire_light, flame_root=flame_root, pole=(ex, ey))


# ----------------------------------------------------------------- E. forest road above the kingdom
def env_kingdom():
    rng = random.Random(44)
    world_gradient((0.22, 0.46, 0.86), (0.92, 0.90, 0.78), 1.2)
    sun(dir_to=(0.30, 0.45, -0.62), energy=4.4, color=(1.0, 0.94, 0.80), angle=0.04)
    m_grass = mat("M_hill_grass", (0.26, 0.48, 0.15), 0.9, 0.14)
    m_road = mat("M_road_dirt", (0.62, 0.52, 0.34), 0.95, 0.16)
    m_mount = mat("M_mountain", (0.32, 0.42, 0.52), 0.9, 0.25)
    m_mount2 = mat("M_mountain2", (0.42, 0.50, 0.58), 0.9, 0.30)
    m_stone = mat("M_kstone", (0.80, 0.76, 0.66), 0.85, 0.22)
    m_roof = mat("M_kroof", (0.58, 0.20, 0.16), 0.75, 0.18)
    m_roof2 = mat("M_kroof2", (0.22, 0.32, 0.56), 0.75, 0.2)
    m_win = emit_mat("M_kwin", (1.0, 0.85, 0.5), 2.2)
    m_field1 = mat("M_field1", (0.42, 0.60, 0.20), 0.95, 0.14)
    m_field2 = mat("M_field2", (0.72, 0.66, 0.28), 0.95, 0.16)
    m_field3 = mat("M_field3", (0.30, 0.50, 0.22), 0.95, 0.14)
    m_river = mat("M_river", (0.30, 0.60, 0.82), 0.1, 0.3)

    # foreground hill: slope falling toward +Y and slightly to the sides
    def hillz(x, y):
        return 6.0 - 0.105 * (y + 8) - 0.004 * x * x + 0.35 * noise2(x, y, 0.08)

    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=40, size=44, location=(0, 8, 0))
    h = bpy.context.object
    h.name = "hill"
    for v in h.data.vertices:
        v.co.z = hillz(v.co.x, v.co.y + 8.0)
    h.data.materials.append(m_grass)
    bpy.ops.object.shade_smooth()
    # road strip down the hill: from (-2.5, -12) to (1.0, 28) along y
    for i in range(22):
        t0 = i / 22.0; t1 = (i + 1) / 22.0
        y0 = -12 + t0 * 40; y1 = -12 + t1 * 40
        x0 = -2.0 + 2.2 * t0 + 0.5 * math.sin(t0 * 6); x1 = -2.0 + 2.2 * t1 + 0.5 * math.sin(t1 * 6)
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.atan2(y1 - y0, x1 - x0)
        box("kroad%d" % i, ((x0 + x1) / 2, (y0 + y1) / 2, (hillz(x0, y0) + hillz(x1, y1)) / 2 + 0.03),
            (L * 1.08, 2.3, 0.05), m_road, rot=(0, 0, ang))
    # trees on the hill flanks
    for i in range(14):
        side = -1 if i % 2 == 0 else 1
        x = side * rng.uniform(5.5, 14.0); y = rng.uniform(-10, 20)
        tree("ktree%d" % i, (x, y, hillz(x, y) - 0.1), height=rng.uniform(5.5, 8.5), spread=1.05, seed=200 + i)
    # valley floor
    plane("valley", (0, 140, -6.5), (420, 280, 1), m_field1)
    for i in range(26):
        x = rng.uniform(-90, 90); y = rng.uniform(50, 150)
        w = rng.uniform(10, 24); d = rng.uniform(7, 16)
        plane("field%d" % i, (x, y, -6.45), (w, d, 1), (m_field2 if i % 3 == 0 else (m_field3 if i % 3 == 1 else m_field1)), rot=(0, 0, rng.uniform(-0.3, 0.3)))
    # river
    plane("river", (20, 120, -6.4), (220, 5.0, 1), m_river, rot=(0, 0, 0.22))
    # far mountains
    for i, (x, y, r, hh) in enumerate(((-150, 260, 95, 55), (-40, 290, 110, 70), (80, 270, 100, 62), (190, 250, 90, 50), (-240, 240, 80, 40))):
        cyl("mount%d" % i, (x, y, -6.5 + hh / 2), r, hh, m_mount if i % 2 else m_mount2, radius2=1.0, verts=9)
    # clouds
    for i in range(9):
        x = rng.uniform(-140, 140); y = rng.uniform(120, 240); z = rng.uniform(34, 70)
        s = rng.uniform(7, 16)
        for k in range(3):
            sphere("cloud%d_%d" % (i, k), (x + k * s * 0.5 - s * 0.5, y + (k % 2) * 3, z + (k % 2) * 1.2), (s, s * 0.6, s * 0.28), emit_mat("M_cloud", (1.0, 0.98, 0.96), 1.15), seg=10, ring=6)
    # the kingdom at (0, 92), ground z = -6.5
    kx, ky, kz = -6.0, 95.0, -6.5
    # curtain wall: ring of tall boxes around centre
    for i in range(28):
        a = i / 28.0 * 6.283
        wx = kx + math.cos(a) * 17.0; wy = ky + math.sin(a) * 17.0
        box("wall%d" % i, (wx, wy, kz + 3.2), (4.2, 1.6, 6.4), m_stone, rot=(0, 0, a + math.pi / 2))
        if i % 4 == 0:
            cyl("wtower%d" % i, (kx + math.cos(a) * 17.4, ky + math.sin(a) * 17.4, kz + 5.2), 2.4, 10.4, m_stone, verts=12)
            cyl("wroof%d" % i, (kx + math.cos(a) * 17.4, ky + math.sin(a) * 17.4, kz + 11.6), 2.9, 3.2, m_roof2, radius2=0.1, verts=12)
    # inner buildings and a castle keep
    for i in range(12):
        a = rng.uniform(0, 6.283); r = rng.uniform(3, 13)
        bx_ = kx + math.cos(a) * r; by_ = ky + math.sin(a) * r
        bh = rng.uniform(4.0, 8.0)
        box("khouse%d" % i, (bx_, by_, kz + bh / 2), (rng.uniform(3.0, 5.0), rng.uniform(3.0, 5.0), bh), m_stone)
        cyl("khouse_roof%d" % i, (bx_, by_, kz + bh + 1.2), 2.6, 2.4, m_roof if i % 2 else m_roof2, rot=(0, 0, math.radians(45)), verts=4)
    box("keep", (kx, ky, kz + 11.0), (10.0, 10.0, 22.0), m_stone)
    box("keep_top", (kx, ky, kz + 23.0), (12.0, 12.0, 2.4), m_stone)
    cyl("keep_roof", (kx, ky, kz + 27.0), 8.6, 7.5, m_roof2, radius2=0.15, verts=4, rot=(0, 0, math.radians(45)))
    for sx, sy in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
        cyl("keep_tower_%d_%d" % (sx, sy), (kx + sx, ky + sy, kz + 15.0), 2.9, 30.0, m_stone, verts=12)
        cyl("keep_towerroof_%d_%d" % (sx, sy), (kx + sx, ky + sy, kz + 32.5), 3.6, 5.2, m_roof, radius2=0.1, verts=12)
        for w in range(3):
            sphere("keep_win_%d_%d_%d" % (sx, sy, w), (kx + sx, ky + sy - 2.9, kz + 18.0 + w * 5.0), (0.55, 0.2, 0.85), m_win, seg=10, ring=6)
    return dict(hillz=hillz)
