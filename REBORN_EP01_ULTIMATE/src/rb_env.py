"""REBORN EP01 ULTIMATE - environments: Elarion forest (day/night/dawn), Astoria kingdom, castle wall."""
import bpy, bmesh, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import R

PAL = {
    'day': dict(ground='#586b32', ground2='#6d7a3d', grass='#6f9436', grass2='#8fb04a', leaf=['#3c6a2b', '#4b7b31', '#5c8e3c', '#35602a'],
                trunk='#4b3626', rock='#77736b', mount='#7286a0', mount2='#8a9cb4', bush='#436f2f', sky_top='#3f7fc4', sky_hor='#f2d9ad', fog='#fff2d8'),
    'night': dict(ground='#1b2a3c', ground2='#22364a', grass='#26405a', grass2='#2f4d68', leaf=['#16293c', '#1c344c', '#223d57', '#132436'],
                  trunk='#1d1f2b', rock='#2e3848', mount='#1c2c46', mount2='#283b58', bush='#1b3145', sky_top='#050b1a', sky_hor='#16264a', fog='#9ab6e0'),
    'dawn': dict(ground='#5d6a3b', ground2='#6f7844', grass='#7b8f43', grass2='#99a552', leaf=['#3e5d31', '#4e6d36', '#5f7f3d', '#35522c'],
                 trunk='#4a3526', rock='#6f6b66', mount='#6b7b98', mount2='#8b98b2', bush='#456031', sky_top='#5f86bd', sky_hor='#f6b269', fog='#ffe0b0'),
}

def _mesh_obj(coll, name, bm, m, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    if m: me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot; ob.scale = scale
    coll.objects.link(ob)
    return ob

# ------------------------------------------------------------------ ground
def terrain_h(x, y, clearing_r=3.2, hill=0.22):
    noise = (math.sin(x * 0.37 + 1.3) * math.cos(y * 0.41 - 0.7) + 0.5 * math.sin(x * 0.91 + y * 0.73) + 0.25 * math.sin(x * 1.7 - y * 1.3)) / 1.75
    d = math.hypot(x, y)
    f = min(1.0, max(0.0, (d - clearing_r) / 6.0))
    z = hill * noise * (0.15 + 0.85 * f) + 0.025 * math.sin(x * 2.1) * math.cos(y * 2.3) * (0.3 + 0.7 * f)
    if d > 33:
        z += (d - 33) * 0.09 * (0.6 + 0.4 * math.sin(math.atan2(y, x) * 5))
    return z

def build_ground(coll, pal, tag, size=90, sub=48, clearing_r=3.2, hill=0.22, seed=1):
    random.seed(seed)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=sub, y_segments=sub, size=size / 2)
    for v in bm.verts:
        v.co.z = terrain_h(v.co.x, v.co.y, clearing_r, hill)
    g = _mesh_obj(coll, tag + '_ground', bm, mat(tag + '_ground', srgb(pal['ground']), 0.95, spec=0.15), smooth=True)
    g['clearing_r'] = clearing_r; g['hill'] = hill
    return g

def scatter_grass(coll, tag, pal, ground, count=900, radius=15.0, h=0.30, seed=2, clearing=3.2, hill=0.22):
    """Procedural grass: one combined mesh of blade tufts placed on the terrain (two green shades)."""
    random.seed(seed)
    m = mat(tag + '_grass', srgb(pal['grass']), 0.8, spec=0.2)
    m2 = mat(tag + '_grass2', srgb(pal['grass2']), 0.8, spec=0.25)
    bms = [bmesh.new(), bmesh.new()]
    for i in range(count):
        # denser near the clearing, thinner outside
        r = (random.random() ** 0.7) * radius
        a = random.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if math.hypot(x, y) < 1.2:
            continue
        z = terrain_h(x, y, clearing, hill) - 0.01
        k = 1 if i % 3 == 0 else 0
        bm = bms[k]
        sc = random.uniform(0.65, 1.45) * (h / 0.30)
        nblade = 4 if k == 0 else 5
        base_rot = random.uniform(0, 6.28)
        for b in range(nblade):
            aa = base_rot + b * math.pi / nblade
            dx, dy = math.cos(aa) * 0.08 * sc, math.sin(aa) * 0.08 * sc
            hh = h * sc * random.uniform(0.75, 1.3)
            w = 0.035 * sc
            px, py = -math.sin(aa) * w, math.cos(aa) * w
            v1 = bm.verts.new((x - px, y - py, z)); v2 = bm.verts.new((x + px, y + py, z))
            v3 = bm.verts.new((x + px * 0.5 + dx, y + py * 0.5 + dy, z + hh)); v4 = bm.verts.new((x - px * 0.5 + dx, y - py * 0.5 + dy, z + hh))
            bm.faces.new((v1, v2, v3, v4))
    for k, bm in enumerate(bms):
        bm.normal_update()
        _mesh_obj(coll, tag + f'_grassmesh{k}', bm, m if k == 0 else m2, smooth=False)


# ------------------------------------------------------------------ trees
_TREE_MESH = {}
def _tree_meshes(coll, name, leaf_colors, trunk_c):
    key_ = (name, tuple(leaf_colors))
    if key_ in _TREE_MESH:
        return _TREE_MESH[key_]
    out = {}
    tm = mat(name + '_trunk', srgb(trunk_c), 0.85, spec=0.2)
    # trunk
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.30, radius2=0.17, depth=4.0)
    for v in bm.verts:
        v.co.x += 0.25 * math.sin(v.co.z * 0.9 + 0.5)
        v.co.y += 0.15 * math.cos(v.co.z * 0.7)
    out['trunk'] = _mesh_obj(coll, name + '_trunk', bm, tm, smooth=True, loc=(0, 0, 2.0))
    # broadleaf canopy: clusters of icos
    bm = bmesh.new()
    for i, (cx, cy, cz, r) in enumerate([(0, 0, 4.9, 1.45), (1.05, 0.25, 4.35, 1.1), (-0.95, -0.2, 4.5, 1.05), (0.15, 1.0, 4.45, 1.0),
                                         (-0.25, -0.95, 4.25, 0.95), (0.2, 0.1, 5.75, 1.0), (-0.45, 0.5, 3.75, 0.72)]):
        geom = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        for v in geom['verts']:
            v.co.x = v.co.x * 1.0 + cx; v.co.y = v.co.y + cy; v.co.z = v.co.z * 0.85 + cz
    lm = mat(name + '_leaf', srgb(leaf_colors[0]), 0.75, spec=0.25)
    out['leaf'] = _mesh_obj(coll, name + '_canopy', bm, lm, smooth=True, loc=(0, 0, 0))
    # pine: stacked cones
    bm = bmesh.new()
    for r1, z, d in ((1.75, 3.1, 2.3), (1.35, 4.5, 2.1), (0.95, 5.8, 1.9), (0.55, 6.9, 1.6)):
        g = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=9, radius1=r1, radius2=0.06, depth=d)
        for v in g['verts']:
            v.co.z += z
            v.co.x += 0.09 * math.sin(v.co.z * 4.0)
    lm2 = mat(name + '_pineleaf', srgb(leaf_colors[1]), 0.78, spec=0.2)
    out['pine'] = _mesh_obj(coll, name + '_pine', bm, lm2, smooth=False, loc=(0, 0, 0))
    for ob in out.values():
        for uc in list(ob.users_collection):
            uc.objects.unlink(ob)          # templates only: never rendered
    _TREE_MESH[key_] = out
    return out

ROCK_MESH = {}
def _rock_mesh(coll, name, c, seed=0):
    key_ = (name, c, seed)
    if key_ in ROCK_MESH:
        return ROCK_MESH[key_]
    random.seed(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = 1.0 + 0.22 * math.sin(v.co.x * 3.1 + v.co.y * 2.3 + seed) + 0.15 * math.cos(v.co.z * 4.2 + seed * 2)
        v.co.x *= n * (1.0 + 0.25 * random.uniform(-1, 1)); v.co.y *= n * (1.0 + 0.25 * random.uniform(-1, 1)); v.co.z *= n * (1.0 + 0.25 * random.uniform(-1, 1))
    ob = _mesh_obj(coll, name, bm, mat(name + '_m', srgb(c), 0.9, spec=0.2), smooth=False)
    ob.hide_render = True
    ROCK_MESH[key_] = ob
    return ob

def place_tree(coll, tag, x, y, z, s, kind, meshes, rot=None):
    t = bpy.data.objects.new(tag + '_trunk', meshes['trunk'].data)
    t.location = (x, y, z + 0.0); t.scale = (s, s, s); t.rotation_euler = (0, 0, rot if rot is not None else random.uniform(0, 6.28))
    t.location.z = z
    coll.objects.link(t)
    if kind == 'pine':
        c = bpy.data.objects.new(tag + '_pine', meshes['pine'].data)
        c.location = t.location; c.scale = (s, s, s); c.rotation_euler = t.rotation_euler
    else:
        c = bpy.data.objects.new(tag + '_canopy', meshes['leaf'].data)
        c.location = t.location; c.scale = (s, s, s); c.rotation_euler = t.rotation_euler
    coll.objects.link(c)
    return t, c

def build_forest(coll, tag, variant='day', seed=1, clearing=3.4, n_trees=16, grass=900, motes=120, radius=24, shafts=True, fog=True):
    pal = PAL[variant]
    random.seed(seed)
    refs = dict(tag=tag, pal=pal)
    refs['ground'] = build_ground(coll, pal, tag, clearing_r=clearing, seed=seed)
    scatter_grass(coll, tag, pal, refs['ground'], count=grass, radius=15.0, h=0.30 if variant != 'night' else 0.24, seed=seed, clearing=clearing)
    tm = _tree_meshes(coll, tag, pal['leaf'], pal['trunk'])
    # trees in a ring outside clearing
    placed = []
    tries = 0
    while len(placed) < n_trees and tries < 400:
        tries += 1
        a = random.uniform(0, 2 * math.pi)
        r = random.uniform(clearing + 1.0, radius)
        x, y = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(x - px, y - py) < 2.6 for px, py in placed):
            continue
        if abs(x) < 2.6 and y > 1.5 and y < 14.0:
            continue
        placed.append((x, y))
        kind = 'pine' if random.random() < (0.45 if variant != 'night' else 0.62) else 'broad'
        s = random.uniform(0.85, 1.45) * (1.0 + max(0.0, (r - 10)) * 0.025)
        place_tree(coll, f'{tag}_tree{len(placed)}', x, y, 0.0, s, kind, tm)
    # a few hero trees near clearing edges (behind the actors)
    for (x, y, s, kind) in [(-4.6, 4.6, 1.15, 'broad'), (4.9, 4.2, 1.2, 'broad'), (-8.5, 2.4, 1.05, 'pine'), (8.2, 3.0, 1.1, 'broad')]:
        if math.hypot(x, y) > clearing:
            place_tree(coll, f'{tag}_hero{int(x*10)}', x, y, 0.0, s, kind, tm)
    # rocks and bushes
    rm1 = _rock_mesh(coll, tag + '_rock', pal['rock'], seed)
    rm2 = _rock_mesh(coll, tag + '_rock2', pal['rock'], seed + 3)
    random.seed(seed + 50)
    for i in range(9):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(clearing - 0.6, 12)
        x, y = r * math.cos(a), r * math.sin(a)
        if math.hypot(x, y) < 1.4:
            continue
        s = random.uniform(0.35, 0.95)
        ob = bpy.data.objects.new(f'{tag}_rock{i}', (rm1 if i % 2 else rm2).data)
        ob.location = (x, y, s * 0.25); ob.scale = (s * random.uniform(0.8, 1.4), s * random.uniform(0.8, 1.4), s * 0.8)
        ob.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6.28))
        coll.objects.link(ob)
    bush_m = mat(tag + '_bush', srgb(pal['bush']), 0.8, spec=0.2)
    for i in range(8):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(clearing + 0.5, 14)
        x, y = r * math.cos(a), r * math.sin(a)
        s = random.uniform(0.35, 0.7)
        ico(coll, f'{tag}_bush{i}', (x, y, s * 0.55), (s * 1.25, s * 1.25, s), bush_m, subdiv=1)
    # mountains ring
    mm = mat(tag + '_mount', srgb(pal['mount']), 0.95, spec=0.1)
    mm2 = mat(tag + '_mount2', srgb(pal['mount2']), 0.95, spec=0.1)
    random.seed(seed + 7)
    for i in range(11):
        a = -0.4 + i * (2.6 / 10) + random.uniform(-0.08, 0.08)     # mostly behind (+Y) and sides
        r = random.uniform(48, 66)
        x, y = r * math.cos(a), r * math.sin(a) + 14
        h = random.uniform(16, 30)
        rr = h * random.uniform(0.62, 0.85)
        cone(coll, f'{tag}_mount{i}', (x, y, h / 2 - 1.0), rr, rr * 0.08, h, mm if i % 2 else mm2, segs=7,
             rot=(0, 0, random.uniform(0, 1)), smooth=False)
    # light shafts
    if shafts:
        shaft_m = grad_mat(tag + '_shaft', srgb(pal['fog']), srgb(pal['fog']), emit_strength=1.0, alpha=0.06, blend=True)
        for i, (x, y, r1, r2) in enumerate([(-3.5, 4.5, 1.6, 0.4), (3.0, 6.0, 2.0, 0.5), (0.5, 9.0, 1.4, 0.3), (-7.0, 7.5, 2.2, 0.6)]):
            c = cone(coll, f'{tag}_shaft{i}', (x, y, 4.2), r1, r2, 9.0, shaft_m, segs=12, rot=(R(14), R(-12), 0), smooth=True)
            c.visible_shadow = False
    # fog cards
    if fog:
        fog_m = grad_mat(tag + '_fogcard', srgb(pal['fog']), srgb(pal['fog']), emit_strength=0.55, alpha=0.08 if variant != 'night' else 0.11, blend=True)
        for i, (x, y, w, h, z) in enumerate([(-9, 13, 22, 4.5, 2.2), (8, 15, 26, 5.0, 2.6), (0, 20, 34, 6.0, 3.0), (-14, 8, 14, 3.5, 1.8), (14, 9, 14, 3.5, 1.8)]):
            p = plane(coll, f'{tag}_fog{i}', (x, y, z), (w, h), fog_m, rot=(R(90), 0, 0))
            p.visible_shadow = False
    # floating motes (real particle system)
    if motes:
        mote_m = emat(tag + '_mote', srgb('#fff1c9' if variant != 'night' else '#bcd6ff'), 4.0)
        add_particles(coll, tag + '_motes', (0, 2, 2.2), motes, 1, 400, 260, 0.022, mote_m, vel=(0.02, 0.0, 0.10), spread=0.10, area=11.0, gravity=0.0, brownian=0.15, seed=seed)
    return refs

# ------------------------------------------------------------------ kingdom
def build_kingdom(coll, tag, variant='dawn', cx=0, cy=38, hill_top=6.8, seed=5):
    pal = PAL[variant]
    random.seed(seed)
    refs = {}
    stone = mat(tag + '_stone', srgb('#7b8496' if variant == 'dawn' else '#39465e'), 0.85, spec=0.2)
    stone2 = mat(tag + '_stone2', srgb('#616b7f' if variant == 'dawn' else '#2c3850'), 0.85, spec=0.2)
    roof = mat(tag + '_roof', srgb('#39414f' if variant == 'dawn' else '#1c2538'), 0.6, spec=0.3)
    win = emat(tag + '_win', srgb('#ffc56a'), 7.0)
    ground_m = mat(tag + '_g', srgb(pal['ground2']), 0.95)
    # big hill under kingdom
    hill = sphere(coll, tag + '_hill', (cx, cy, -hill_top * 0.55), (27, 22, hill_top * 1.55), ground_m, 36, 18)
    hill.scale = (27, 22, hill_top * 1.55)
    top = hill_top
    # helper to place in kingdom local coords (x, y forward offset from centre, z on hill)
    def kp(x, y, z):
        # approximate hill surface height near centre
        d = math.hypot(x / 27.0, y / 22.0)
        hz = -hill_top * 0.55 + hill_top * 1.55 * math.sqrt(max(0.0, 1 - d * d)) if d < 1 else 0
        return (cx + x, cy + y, hz + z)
    # curtain wall: octagon of boxes with merlons
    Rw = 11.0
    for i in range(10):
        a0 = 2 * math.pi * i / 10; a1 = 2 * math.pi * (i + 1) / 10
        x0, y0 = Rw * math.cos(a0), Rw * 0.82 * math.sin(a0)
        x1, y1 = Rw * math.cos(a1), Rw * 0.82 * math.sin(a1)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.atan2(y1 - y0, x1 - x0)
        p = kp(mx, my, 1.5)
        box(coll, f'{tag}_wall{i}', p, (L + 0.2, 1.1, 4.2), stone, rot=(0, 0, ang))
        # merlons
        for k in range(int(L / 1.5)):
            t = (k + 0.5) / max(1, int(L / 1.5))
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            p2 = kp(px, py, 3.85)
            box(coll, f'{tag}_merlon{i}_{k}', p2, (0.7, 1.2, 0.65), stone2, rot=(0, 0, ang))
        # wall towers at vertices
        px, py = x0, y0
        pt = kp(px, py, 3.2)
        cone(coll, f'{tag}_wtower{i}', pt, 1.25, 1.15, 6.4, stone, segs=10)
        cone(coll, f'{tag}_wroof{i}', kp(px, py, 7.9), 1.55, 0.05, 3.0, roof, segs=10, smooth=False)
        if i % 2 == 0:
            for wz in (5.0, 6.6):
                box(coll, f'{tag}_wwin{i}_{wz}', kp(px, py - 0.0, wz), (0.28, 1.36, 0.55), win)
    # central keep + towers
    keep = kp(0, 1.5, 5.2)
    box(coll, tag + '_keep', keep, (5.4, 5.0, 8.0), stone, bevel=0.08)
    box(coll, tag + '_keep2', kp(0, 1.5, 9.6), (3.4, 3.2, 3.0), stone2, bevel=0.06)
    for k in range(5):
        box(coll, f'{tag}_keepm{k}', kp(-2.4 + k * 1.2, 1.5 - 2.55, 9.45), (0.62, 0.35, 0.65), stone)
    cone(coll, tag + '_keeproof', kp(0, 1.5, 13.4), 2.15, 0.05, 5.2, roof, segs=10, smooth=False)
    cone(coll, tag + '_keepspire', kp(0, 1.5, 16.6), 0.09, 0.01, 1.6, mat(tag + '_spire', srgb('#d8b25a'), 0.35, metal=0.8), segs=6)
    for (tx, ty, th, tr) in [(-3.6, -0.9, 10.5, 1.35), (3.6, -0.9, 11.5, 1.45), (-2.6, 3.6, 12.5, 1.25), (2.6, 3.6, 9.8, 1.2)]:
        cone(coll, f'{tag}_tower{tx}', kp(tx, ty, th / 2 + 1.2), tr, tr * 0.92, th, stone, segs=12)
        cone(coll, f'{tag}_roof{tx}', kp(tx, ty, 1.2 + th + 1.6), tr * 1.28, 0.05, 3.6, roof, segs=12, smooth=False)
        box(coll, f'{tag}_win{tx}', kp(tx, ty - tr * 0.95, th * 0.72), (0.32, 0.25, 0.8), win)
        box(coll, f'{tag}_win2{tx}', kp(tx, ty - tr * 0.96, th * 0.46), (0.26, 0.25, 0.6), win)
    # windows on keep
    for i, wx in enumerate((-1.6, 0, 1.6)):
        for wz in (3.5, 6.4):
            box(coll, f'{tag}_kwin{i}{wz}', kp(wx, -1.05, wz), (0.45, 0.2, 1.0), win)
    # gatehouse (front, towards -y = towards the camera side)
    box(coll, tag + '_gate', kp(0, -9.9, 3.6), (3.4, 1.9, 7.4), stone2, bevel=0.06)
    box(coll, tag + '_gatedoor', kp(0, -10.9, 2.1), (1.7, 0.25, 3.4), mat(tag + '_door', srgb('#2a1f18'), 0.8))
    cone(coll, tag + '_gateroof', kp(0, -9.9, 8.4), 2.3, 0.05, 2.8, roof, segs=8, smooth=False)
    for i in range(4):
        box(coll, f'{tag}_gm{i}', kp(-1.5 + i, -9.9, 7.55), (0.55, 0.5, 0.6), stone)
    # houses inside
    for i in range(12):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(4.0, 8.6)
        hx, hy = r * math.cos(a), r * math.sin(a) * 0.8 - 2.5
        if hy < -8.0:
            hy += 3
        w = random.uniform(1.2, 2.0); hh = random.uniform(1.8, 3.2)
        box(coll, f'{tag}_house{i}', kp(hx, hy, hh / 2 + 0.3), (w, w * 0.9, hh), mat(tag + f'_hm{i%3}', srgb(['#8d8378', '#7a7f8c', '#95806d'][i % 3]), 0.85),
            rot=(0, 0, random.uniform(-0.4, 0.4)))
        cone(coll, f'{tag}_hroof{i}', kp(hx, hy, hh + 1.25), w * 0.86, 0.04, 1.9, roof, segs=4, rot=(0, 0, R(45)))
        if i % 2 == 0:
            box(coll, f'{tag}_hwin{i}', kp(hx, hy - w * 0.48, hh * 0.6 + 0.3), (0.32, 0.12, 0.42), win)
    # banners
    bany = kp(2.9, -9.3, 0)
    for i, bx in enumerate((0.25, 1.1)):
        pass
    # mountains behind
    mm = mat(tag + '_mount', srgb(pal['mount']), 0.95, spec=0.1)
    mm2 = mat(tag + '_mount2', srgb(pal['mount2']), 0.95, spec=0.1)
    random.seed(seed + 9)
    for i in range(13):
        x = -52 + i * 8.6 + random.uniform(-2, 2)
        y = 66 + random.uniform(-8, 14)
        h = random.uniform(20, 41) * (1.0 if -30 < x < 30 else 0.8)
        rr = h * random.uniform(0.7, 0.95)
        cone(coll, f'{tag}_mount{i}', (x, y, h / 2 - 2.0), rr, rr * 0.06, h, mm if i % 2 else mm2, segs=6, rot=(0, 0, random.uniform(0, 1)), smooth=False)
    # floating rocks
    rockc = mat(tag + '_frock', srgb(pal['rock']), 0.9)
    for i, (fx, fy, fz, fs) in enumerate([(-16, 30, 17, 1.9), (-7, 46, 15, 1.1), (9, 34, 19, 2.0), (19, 40, 15.5, 1.4), (-24, 42, 14, 1.2), (3, 52, 21, 1.3)]):
        ico(coll, f'{tag}_frock{i}', (fx, fy, fz), (fs, fs * 0.9, fs * 0.55), rockc, subdiv=1, smooth=False)
        ico(coll, f'{tag}_frockb{i}', (fx + 0.2, fy, fz - fs * 0.5), (fs * 0.5, fs * 0.45, fs * 0.45), rockc, subdiv=1, smooth=False)
        refs.setdefault('floating', []).append(bpy.data.objects[f'{tag}_frock{i}'])
    return refs

def build_foreground_hill(coll, tag, pal, x=0, y=0, rx=26, ry=18, h=2.6, seed=4):
    ground_m = mat(tag + '_fg', srgb(pal['ground']), 0.95, spec=0.15)
    g = sphere(coll, tag + '_fghill', (x, y, -h * 0.72), (rx, ry, h), ground_m, 36, 14)
    return g

# ------------------------------------------------------------------ castle wall close-up (night)
def build_castle_wall(coll, tag, variant='night'):
    stone = mat(tag + '_stone', srgb('#4b556d'), 0.88, spec=0.2)
    stone2 = mat(tag + '_stone2', srgb('#3a4258'), 0.88, spec=0.2)
    roof = mat(tag + '_roof', srgb('#222b3e'), 0.6, spec=0.3)
    win = emat(tag + '_win', srgb('#ffb85c'), 6.0)
    # main tower (left of centre), curtain wall, second tower (right), battlement
    cone(coll, tag + '_towerA', (-2.6, 0, 9.0), 3.2, 2.85, 18.0, stone, segs=24, smooth=True)
    cone(coll, tag + '_roofA', (-2.6, 0, 21.0), 3.6, 0.1, 7.0, roof, segs=24, smooth=False)
    for i in range(6):
        a = i * math.pi / 3
        box(coll, f'{tag}_tAwin{i}', (-2.6 + 2.92 * math.cos(a), -2.92 * math.sin(a), 12.5 + (i % 2) * 2.6), (0.55, 0.4, 1.5), win if i % 2 == 0 else stone2, rot=(0, 0, a + R(90)))
    # wall with crenellations running along X
    box(coll, tag + '_wall', (3.0, 0.6, 5.0), (14.0, 2.0, 10.0), stone2, bevel=0.08)
    for i in range(9):
        box(coll, f'{tag}_merlon{i}', (-3.2 + i * 1.55, 0.6, 10.7), (0.9, 2.1, 1.4), stone)
        box(coll, f'{tag}_merlontop{i}', (-3.2 + i * 1.55, 0.6, 11.45), (1.05, 2.25, 0.25), stone2)
    # arrow slits
    for i in range(3):
        box(coll, f'{tag}_slit{i}', (0.2 + i * 2.4, -0.45, 6.4), (0.32, 0.2, 1.7), mat(tag + '_slit', srgb('#0b0e16'), 0.9))
    # right tower
    cone(coll, tag + '_towerB', (10.6, 1.5, 8.0), 3.0, 2.6, 17.0, stone, segs=24, smooth=True)
    cone(coll, tag + '_roofB', (10.6, 1.5, 19.6), 3.4, 0.1, 8.0, roof, segs=24, smooth=False)
    box(coll, f'{tag}_tBwin0', (10.6, -1.45, 10.5), (0.5, 0.35, 1.3), win)
    # gate arch building at right bottom
    box(coll, tag + '_gate', (12.5, -1.5, 3.0), (4.5, 3.0, 6.5), stone2, bevel=0.1)
    # torches with real point lights
    for i, (x, y, z) in enumerate([(6.2, -0.7, 6.2), (-0.6, -0.7, 6.0)]):
        box(coll, f'{tag}_torcharm{i}', (x, y, z), (0.12, 0.5, 0.12), stone2)
        fl = sphere(coll, f'{tag}_flame{i}', (x, y - 0.32, z + 0.25), (0.11, 0.11, 0.19), emat(tag + f'_flame{i}', srgb('#ff9a3c'), 16.0), 10, 6)
        add_point(coll, f'{tag}_torchlight{i}', (x, y - 0.4, z + 0.3), 55.0, srgb('#ff9a3c'), 0.25)
    # ground / ledge in foreground
    box(coll, tag + '_ledge', (2.0, -1.5, -0.3), (26, 5.0, 0.6), stone2)
    # watcher standing spot (on wall top at x=4.2)
    return dict(spot=(4.3, 0.6, 11.75))

# ------------------------------------------------------------------ sky disc (sun / moon)
def sky_glow(coll, name, loc, r, color, strength=4.0):
    return sphere(coll, name, loc, (r, r * 0.35, r), emat(name + '_m', srgb(color), strength), 24, 12)

def point_camera(cam, rig, tgt, loc, target, frame=None):
    rig.location = loc
    tgt.location = target
    if frame is not None:
        rig.keyframe_insert('location', frame=frame)
        tgt.keyframe_insert('location', frame=frame)
