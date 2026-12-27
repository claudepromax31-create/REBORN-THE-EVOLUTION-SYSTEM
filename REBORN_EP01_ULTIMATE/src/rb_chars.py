"""REBORN EP01 ULTIMATE - characters: rigged stylised humans, Ember Beast, Hooded Watcher."""
import bpy, math
from mathutils import Vector
from rb_lib import *

R = math.radians

# ============================================================ HUMAN RIG
def human_bones():
    b = [
        ('root', (0, 0, 0), (0, 0, 0.25), None),
        ('hips', (0, 0, 0.95), (0, 0, 1.12), 'root'),
        ('spine', (0, 0, 1.12), (0, 0, 1.32), 'hips'),
        ('chest', (0, 0, 1.32), (0, 0, 1.52), 'spine'),
        ('neck', (0, 0, 1.52), (0, 0, 1.62), 'chest'),
        ('head', (0, 0, 1.62), (0, 0, 1.95), 'neck'),
    ]
    for s, sx in (('L', 1), ('R', -1)):
        b += [
            ('shoulder.' + s, (0.06 * sx, 0, 1.48), (0.24 * sx, 0, 1.48), 'chest'),
            ('upper_arm.' + s, (0.24 * sx, 0, 1.48), (0.30 * sx, 0, 1.16), 'shoulder.' + s),
            ('forearm.' + s, (0.30 * sx, 0, 1.16), (0.34 * sx, 0, 0.88), 'upper_arm.' + s),
            ('hand.' + s, (0.34 * sx, 0, 0.88), (0.36 * sx, 0, 0.76), 'forearm.' + s),
            ('thumb.' + s, (0.31 * sx, -0.04, 0.84), (0.285 * sx, -0.075, 0.77), 'hand.' + s),
            ('f_index.' + s, (0.325 * sx, -0.04, 0.79), (0.325 * sx, -0.045, 0.675), 'hand.' + s),
            ('f_mid.' + s, (0.355 * sx, -0.005, 0.79), (0.358 * sx, -0.005, 0.665), 'hand.' + s),
            ('f_ring.' + s, (0.385 * sx, 0.03, 0.79), (0.39 * sx, 0.035, 0.68), 'hand.' + s),
            ('thigh.' + s, (0.11 * sx, 0, 0.95), (0.12 * sx, 0, 0.52), 'hips'),
            ('shin.' + s, (0.12 * sx, 0, 0.52), (0.12 * sx, 0, 0.10), 'thigh.' + s),
            ('foot.' + s, (0.12 * sx, 0, 0.10), (0.12 * sx, -0.16, 0.03), 'shin.' + s),
        ]
    return b

BONES = [b[0] for b in human_bones()]

REN_CFG = dict(
    name='Ren', style='ren',
    skin='#f0c8a6', skin_dark='#d9a988', hair='#14161d', hair_hi='#2a2f3d',
    eye_white='#f4f6fa', iris='#2f6fd6', iris_dark='#12306e', pupil='#06080f',
    top='#15233f', top2='#0c1528', trim='#d6ad55', pants='#0e1220', boot='#1a1614',
    belt='#2a1d14', sleeve='#15233f', glove='#161b2a', robe=False, halo=False,
    hair_len='short', build=1.0, eye_rx=0.048, eye_rz=0.060,
)
SERA_CFG = dict(
    name='Seraphina', style='sera',
    skin='#f6dfd0', skin_dark='#e5c4b2', hair='#e3e6ee', hair_hi='#ffffff',
    eye_white='#fffaf0', iris='#f2c14e', iris_dark='#a8761c', pupil='#2a1a05',
    top='#f1efe8', top2='#dfe3ea', trim='#e6c05a', pants='#e9e7e0', boot='#e6c05a',
    belt='#e6c05a', sleeve='#f4f2ec', glove='#fdfbf5', robe=True, halo=True,
    hair_len='long', build=0.94, eye_rx=0.046, eye_rz=0.058,
)
HOOD_CFG = dict(
    name='Watcher', style='hood',
    skin='#2a2e3a', skin_dark='#1c1f29', hair='#0c0e14', hair_hi='#1a1e2a',
    eye_white='#ffe9b0', iris='#ffd257', iris_dark='#b07a10', pupil='#1a1200',
    top='#1b1e2b', top2='#11131c', trim='#5c6274', pants='#13151f', boot='#0e1018',
    belt='#2b2f40', sleeve='#1b1e2b', glove='#141722', robe=True, halo=False,
    hair_len='hood', build=1.02, eye_rx=0.034, eye_rz=0.042, eye_glow=8.0,
)

def _M(c, key, rough=0.6, metal=0.0, emit=None, es=0.0, spec=0.5, coat=0.0):
    return mat(f"{c['name']}_{key}", srgb(c[key]), rough=rough, metal=metal,
               emit=srgb(emit) if emit else None, emit_strength=es, spec=spec, coat=coat)

def _lid(coll, arm, name, loc, size, m, offset_z, bone='head'):
    """Eye lid: sphere whose pivot is at the top so Z scale sweeps it down over the eye."""
    ob = sphere(coll, name, loc, size, m, segs=16, rings=10)
    for v in ob.data.vertices:
        v.co.z -= 1.0
    ob.location = (loc[0], loc[1], loc[2] + size[2] * offset_z)
    attach(ob, arm, bone)
    return ob

def build_human(coll, cfg):
    name = cfg['name']
    arm = make_armature(coll, name, human_bones())
    info = dict(arm=arm, cfg=cfg, eyes={}, lids={}, brows={}, mouth=None, parts=[])
    def P(ob, bone):
        attach(ob, arm, bone)
        info['parts'].append(ob)
        return ob

    skin = _M(cfg, 'skin', 0.55, spec=0.35, coat=0.1)
    skin_d = _M(cfg, 'skin_dark', 0.6)
    top = _M(cfg, 'top', 0.62)
    top2 = _M(cfg, 'top2', 0.55)
    trim = _M(cfg, 'trim', 0.28, metal=0.9)
    pants = _M(cfg, 'pants', 0.7)
    boot = _M(cfg, 'boot', 0.5, coat=0.2)
    belt = _M(cfg, 'belt', 0.5, coat=0.2)
    sleeve = _M(cfg, 'sleeve', 0.6)
    glove = _M(cfg, 'glove', 0.5)
    hair = mat(name + '_hair', srgb(cfg['hair']), rough=0.38, spec=0.6, coat=0.25)
    hair_hi = mat(name + '_hairhi', srgb(cfg['hair_hi']), rough=0.3, spec=0.7)
    eye_w = mat(name + '_eyew', srgb(cfg['eye_white']), rough=0.2, emit=srgb(cfg['eye_white']), emit_strength=0.25)
    glow = cfg.get('eye_glow', 0.0)
    iris = mat(name + '_iris', srgb(cfg['iris']), rough=0.15, emit=srgb(cfg['iris']), emit_strength=0.6 + glow)
    iris_d = mat(name + '_irisd', srgb(cfg['iris_dark']), rough=0.2, emit=srgb(cfg['iris_dark']), emit_strength=0.2 + glow * 0.6)
    pupil = mat(name + '_pupil', srgb(cfg['pupil']), rough=0.1)
    hl = emat(name + '_eyehl', (1, 1, 1, 1), 2.5)
    brow_m = mat(name + '_brow', srgb(cfg['hair']), rough=0.5)
    mouth_m = mat(name + '_mouth', srgb('#7a2f38'), rough=0.5)
    gold_e = emat(name + '_goldglow', srgb('#ffd98a'), 2.4)

    # ---------------- torso
    if cfg['robe']:
        P(sphere(coll, name + '_chest', (0, 0, 1.40), (0.215, 0.155, 0.185), top, 20, 12), 'chest')
        P(sphere(coll, name + '_waist', (0, 0, 1.20), (0.185, 0.135, 0.16), top, 20, 12), 'spine')
        P(cone(coll, name + '_skirt', (0, 0, 0.52), 0.44, 0.20, 1.02, top, segs=28), 'hips')
        P(torus(coll, name + '_skirt_trim', (0, 0, 0.055), 0.435, 0.022, trim, major=40, minor=8), 'hips')
        P(torus(coll, name + '_skirt_trim2', (0, 0, 0.30), 0.375, 0.012, trim, major=40, minor=8), 'hips')
        P(torus(coll, name + '_sash', (0, 0, 1.07), 0.20, 0.035, trim, major=28, minor=8, scale=(1, 0.78, 1)), 'hips')
        if cfg['style'] == 'sera':
            # robe front panel + gold collar + chest gem
            P(box(coll, name + '_panel', (0, -0.145, 0.55), (0.16, 0.03, 0.95), top2, bevel=0.012), 'hips')
            P(box(coll, name + '_panel_trim', (0, -0.165, 0.55), (0.025, 0.012, 0.95), trim), 'hips')
            P(torus(coll, name + '_collar', (0, -0.01, 1.55), 0.115, 0.03, top2, major=24, minor=8), 'chest')
            P(sphere(coll, name + '_gem', (0, -0.155, 1.43), (0.045, 0.02, 0.06), gold_e), 'chest')
            P(torus(coll, name + '_gemd', (0, -0.150, 1.43), 0.07, 0.014, trim, rot=(R(90), 0, 0), major=24, minor=8), 'chest')
            P(sphere(coll, name + '_stole', (0.10, -0.12, 1.35), (0.03, 0.03, 0.22), top2, 12, 8), 'chest')
        else:
            # dark cloak for the hooded watcher
            P(cone(coll, name + '_cloak', (0, 0.04, 0.95), 0.44, 0.24, 1.15, top2, segs=24), 'chest')
            P(torus(coll, name + '_cloak_trim', (0, 0.04, 0.42), 0.435, 0.02, trim, major=32, minor=6), 'chest')
    else:
        P(box(coll, name + '_chest', (0, 0, 1.40), (0.31, 0.20, 0.27), top, bevel=0.055, segs=2, smooth=True), 'chest')
        P(box(coll, name + '_waist', (0, 0, 1.21), (0.255, 0.175, 0.20), top2, bevel=0.045, segs=2, smooth=True), 'spine')
        P(box(coll, name + '_shirt', (0, -0.098, 1.41), (0.105, 0.03, 0.24), top2, bevel=0.01), 'chest')
        for i, z in enumerate((1.50, 1.41, 1.32)):
            P(box(coll, name + f'_clasp{i}', (0.045, -0.115, z), (0.035, 0.015, 0.035), trim, rot=(0, R(45), 0)), 'chest' if z > 1.25 else 'spine')
        P(torus(coll, name + '_collar', (0, 0, 1.545), 0.105, 0.03, top, major=24, minor=8), 'chest')
        P(box(coll, name + '_buckle', (0, -0.095, 1.075), (0.065, 0.02, 0.055), trim, bevel=0.008), 'hips')
        # cape strip behind
        P(box(coll, name + '_cape', (0, 0.115, 1.15), (0.26, 0.03, 0.62), top2, rot=(R(-6), 0, 0), bevel=0.012), 'chest')
        P(box(coll, name + '_cape_trim', (0, 0.14, 0.845), (0.27, 0.02, 0.025), trim), 'chest')

    P(box(coll, name + '_belt', (0, 0, 1.075), (0.275, 0.19, 0.055), belt, bevel=0.02), 'hips')
    if not cfg['robe']:
        P(box(coll, name + '_beltpouch', (0.155, 0.02, 1.0), (0.06, 0.08, 0.09), boot, bevel=0.015), 'hips')

    # ---------------- neck + head
    P(cone(coll, name + '_neck', (0, 0, 1.565), 0.062, 0.055, 0.11, skin, segs=14), 'neck')
    C = Vector((0, 0, 1.77))
    P(sphere(coll, name + '_head', C, (0.176, 0.166, 0.192), skin, 24, 16), 'head')
    # ears
    for s, sx in (('L', 1), ('R', -1)):
        P(sphere(coll, name + '_ear' + s, (0.168 * sx, 0.012, 1.765), (0.022, 0.036, 0.052), skin_d, 12, 8), 'head')
    # nose
    P(sphere(coll, name + '_nose', (0, -0.170, 1.742), (0.018, 0.022, 0.024), skin_d, 12, 8), 'head')
    # mouth
    mo = sphere(coll, name + '_mouth', (0, -0.158, 1.697), (0.040, 0.014, 0.013), mouth_m, 16, 8)
    info['mouth'] = P(mo, 'head')
    # eyes
    for s, sx in (('L', 1), ('R', -1)):
        ex, ey, ez = 0.070 * sx, -0.146, 1.782
        P(sphere(coll, name + '_sclera' + s, (ex, ey, ez), (cfg['eye_rx'], 0.024, cfg['eye_rz']), eye_w, 20, 12), 'head')
        ir = sphere(coll, name + '_iris' + s, (ex - 0.004 * sx, ey - 0.019, ez - 0.002), (cfg['eye_rx'] * 0.72, 0.012, cfg['eye_rz'] * 0.76), iris, 18, 10)
        pu = sphere(coll, name + '_pupil' + s, (ex - 0.004 * sx, ey - 0.027, ez - 0.002), (cfg['eye_rx'] * 0.34, 0.008, cfg['eye_rz'] * 0.42), pupil, 14, 8)
        h = sphere(coll, name + '_hl' + s, (ex - 0.016 * sx, ey - 0.031, ez + 0.022), (cfg['eye_rx'] * 0.22, 0.006, cfg['eye_rz'] * 0.20), hl, 10, 6)
        info['eyes'][s] = [P(ir, 'head'), P(pu, 'head'), P(h, 'head')]
        # upper eyelid (skin), pivoted at top of eye
        lid = sphere(coll, name + '_lid' + s, (ex, ey - 0.004, ez), (cfg['eye_rx'] * 1.16, 0.032, cfg['eye_rz'] * 1.16), skin, 16, 10)
        for v in lid.data.vertices:
            v.co.z -= 1.0
        lid.location = (ex, ey - 0.004, ez + cfg['eye_rz'] * 1.16)
        lid.scale = (cfg['eye_rx'] * 1.16, 0.032, 0.004)        # open: a thin sliver at the top of the eye
        lid['z_closed'] = cfg['eye_rz'] * 1.16
        info['lids'][s] = P(lid, 'head')
        # brow
        br = box(coll, name + '_brow' + s, (ex, -0.163, 1.862), (0.082, 0.014, 0.015), brow_m, rot=(0, R(-6 * sx), R(-6 * sx)), bevel=0.005)
        info['brows'][s] = P(br, 'head')

    # ---------------- hair
    hl_len = cfg['hair_len']
    if hl_len != 'hood':
        P(sphere(coll, name + '_haircap', (0, 0.030, 1.812), (0.190, 0.184, 0.190), hair, 24, 14), 'head')
        n_fr = 9 if hl_len == 'short' else 7
        random.seed(7 if hl_len == 'short' else 11)
        for i in range(n_fr):
            fx = (i - (n_fr - 1) / 2) / ((n_fr - 1) / 2) * 0.132
            ln = 0.205 + random.uniform(-0.02, 0.03) + (0.07 if hl_len == 'long' else 0.0)
            ob = cone(coll, name + f'_fringe{i}', (fx, -0.158 + abs(fx) * 0.20, 1.868), 0.032, 0.006, ln,
                      hair if i % 2 == 0 else hair_hi, segs=8, rot=(R(196 + random.uniform(-7, 7)), 0, R(fx * 70)))
            P(ob, 'head')
        # side locks
        for s, sx in (('L', 1), ('R', -1)):
            P(cone(coll, name + '_lock' + s, (0.165 * sx, -0.06, 1.86), 0.048, 0.010, 0.27 if hl_len == 'short' else 0.42, hair, segs=8,
                   rot=(R(192), R(-6 * sx), 0)), 'head')
            if hl_len == 'long':
                P(capsule(coll, name + '_sidelong' + s, (0.180 * sx, 0.0, 1.74), (0.205 * sx, -0.03, 1.36), 0.048, 0.024, hair, segs=10), 'head')
        # back layers
        random.seed(3)
        for i in range(6):
            bx = (i - 2.5) / 2.5 * 0.14
            if hl_len == 'short':
                P(cone(coll, name + f'_back{i}', (bx, 0.125 + abs(bx) * 0.1, 1.86), 0.048, 0.012, 0.19, hair if i % 2 else hair_hi,
                       segs=8, rot=(R(168), R(bx * 40), 0)), 'head')
            else:
                P(capsule(coll, name + f'_back{i}', (bx, 0.12 + abs(bx) * 0.1, 1.78), (bx * 1.15, 0.165 + abs(bx) * 0.15, 1.12 - abs(bx) * 0.5),
                          0.060, 0.032, hair if i % 2 else hair_hi, segs=10), 'head')
        # crown strands (layering)
        for i in range(4):
            a = (i - 1.5) * 0.55
            P(cone(coll, name + f'_crown{i}', (0.065 * a, 0.045, 1.975), 0.04, 0.006, 0.075, hair_hi, segs=8,
                   rot=(R(-38 + abs(a) * 6), R(24 * a), 0)), 'head')
        if hl_len == 'short':
            # small tied tuft at back (Ren's silhouette)
            P(cone(coll, name + '_tuft', (0.0, 0.175, 1.92), 0.05, 0.008, 0.22, hair, segs=8, rot=(R(120), 0, 0)), 'head')
            P(torus(coll, name + '_tuftband', (0.0, 0.165, 1.905), 0.036, 0.012, trim, rot=(R(30), 0, 0), major=16, minor=6), 'head')
    else:
        # hood
        P(sphere(coll, name + '_hood', (0, 0.035, 1.80), (0.225, 0.225, 0.26), top, 22, 14), 'head')
        P(cone(coll, name + '_hoodtip', (0, 0.12, 2.03), 0.12, 0.015, 0.30, top2, segs=14, rot=(R(-40), 0, 0)), 'head')
        P(sphere(coll, name + '_void', (0, -0.135, 1.775), (0.135, 0.075, 0.155), mat(name + '_void', srgb('#05060a'), rough=0.9), 16, 10), 'head')
        P(torus(coll, name + '_hoodrim', (0, -0.13, 1.775), 0.155, 0.022, top2, rot=(R(90), 0, 0), major=24, minor=6), 'head')

    # halo (Seraphina)
    info['halo'] = None
    if cfg['halo']:
        halo_root = bpy.data.objects.new(name + '_halo_root', None)
        coll.objects.link(halo_root)
        halo_root.location = (0, 0.14, 1.97)
        parts = [
            torus(coll, name + '_halo1', (0, 0, 0), 0.27, 0.012, gold_e, rot=(R(90), 0, 0), major=48, minor=8),
            torus(coll, name + '_halo2', (0, 0.03, 0), 0.315, 0.007, gold_e, rot=(R(90), 0, 0), major=48, minor=6),
            torus(coll, name + '_halo3', (0, -0.03, 0), 0.215, 0.006, gold_e, rot=(R(90), 0, 0), major=40, minor=6),
        ]
        for i in range(16):
            a = 2 * math.pi * i / 16
            sp = cone(coll, name + f'_halospike{i}', (0.30 * math.cos(a), 0.02, 0.30 * math.sin(a)), 0.014, 0.002, 0.08,
                      gold_e, segs=6, rot=(0, R(90) - a, 0))
            parts.append(sp)
        # sun-arc at bottom of halo (like the reference)
        for i in range(7):
            a = math.pi + (i - 3) * 0.20
            parts.append(box(coll, name + f'_haloarc{i}', (0.25 * math.cos(a), 0.0, 0.25 * math.sin(a) - 0.10), (0.012, 0.012, 0.075), gold_e, rot=(0, -(a) + R(90), 0)))
        for p in parts:
            p.parent = halo_root
            attach(p, arm, 'head')
        halo_root.parent = arm
        info['halo'] = halo_root

    # ---------------- arms
    for s, sx in (('L', 1), ('R', -1)):
        P(sphere(coll, name + '_shoulder' + s, (0.235 * sx, 0, 1.475), (0.095 if not cfg['robe'] else 0.10,) * 3, top, 16, 10), 'shoulder.' + s)
        if cfg['robe']:
            P(sphere(coll, name + '_shdisc' + s, (0.245 * sx, -0.02, 1.53), (0.07, 0.07, 0.035), trim, 16, 8, rot=(0, R(35 * sx), 0)), 'shoulder.' + s)
            P(capsule(coll, name + '_uarm' + s, (0.255 * sx, 0, 1.45), (0.30 * sx, 0, 1.17), 0.080, 0.072, sleeve, 14), 'upper_arm.' + s)
            P(capsule(coll, name + '_farm' + s, (0.30 * sx, 0, 1.16), (0.345 * sx, 0, 0.89), 0.075, 0.115, sleeve, 14), 'forearm.' + s)
            P(torus(coll, name + '_cuff' + s, (0.342 * sx, 0, 0.905), 0.105, 0.02, trim, major=20, minor=6), 'forearm.' + s)
            P(torus(coll, name + '_uarmtrim' + s, (0.272 * sx, 0, 1.36), 0.078, 0.012, trim, major=20, minor=6), 'upper_arm.' + s)
        else:
            P(box(coll, name + '_pad' + s, (0.255 * sx, 0, 1.505), (0.15, 0.175, 0.085), top2, rot=(0, R(-10 * sx), 0), bevel=0.03, segs=2, smooth=True), 'shoulder.' + s)
            P(box(coll, name + '_padtrim' + s, (0.275 * sx, 0, 1.475), (0.13, 0.185, 0.022), trim, rot=(0, R(-10 * sx), 0), bevel=0.006), 'shoulder.' + s)
            P(capsule(coll, name + '_uarm' + s, (0.255 * sx, 0, 1.45), (0.30 * sx, 0, 1.17), 0.078, 0.068, sleeve, 14), 'upper_arm.' + s)
            P(torus(coll, name + '_armring' + s, (0.285 * sx, 0, 1.235), 0.070, 0.013, trim, major=20, minor=6), 'upper_arm.' + s)
            P(capsule(coll, name + '_farm' + s, (0.30 * sx, 0, 1.16), (0.34 * sx, 0, 0.90), 0.066, 0.058, sleeve, 14), 'forearm.' + s)
            P(torus(coll, name + '_bracer1' + s, (0.318 * sx, 0, 1.04), 0.064, 0.014, trim, major=20, minor=6), 'forearm.' + s)
            P(torus(coll, name + '_bracer2' + s, (0.332 * sx, 0, 0.93), 0.060, 0.012, trim, major=20, minor=6), 'forearm.' + s)
        P(sphere(coll, name + '_hand' + s, (0.35 * sx, 0, 0.845), (0.052, 0.038, 0.060), glove if not cfg['robe'] else skin, 14, 10), 'hand.' + s)
        # fingers
        fcol = glove if not cfg['robe'] else skin
        for fn, a, b in (
            ('thumb', (0.315 * sx, -0.04, 0.84), (0.288 * sx, -0.075, 0.775)),
            ('f_index', (0.327 * sx, -0.038, 0.80), (0.327 * sx, -0.043, 0.695)),
            ('f_mid', (0.355 * sx, -0.005, 0.80), (0.358 * sx, -0.005, 0.682)),
            ('f_ring', (0.383 * sx, 0.028, 0.80), (0.388 * sx, 0.033, 0.695)),
        ):
            P(capsule(coll, name + '_' + fn + s, a, b, 0.019, 0.015, fcol, 8), fn + '.' + s)

    # ---------------- legs
    for s, sx in (('L', 1), ('R', -1)):
        if cfg['robe']:
            P(sphere(coll, name + '_boot' + s, (0.115 * sx, -0.055, 0.055), (0.085, 0.15, 0.055), boot, 16, 8), 'foot.' + s)
        else:
            P(capsule(coll, name + '_thigh' + s, (0.11 * sx, 0, 0.955), (0.12 * sx, 0, 0.53), 0.098, 0.082, pants, 14), 'thigh.' + s)
            P(sphere(coll, name + '_knee' + s, (0.12 * sx, 0, 0.535), (0.082, 0.082, 0.082), pants, 14, 8), 'shin.' + s)
            P(capsule(coll, name + '_shin' + s, (0.12 * sx, 0, 0.52), (0.12 * sx, 0, 0.11), 0.082, 0.072, boot, 14), 'shin.' + s)
            P(torus(coll, name + '_bootcuff' + s, (0.12 * sx, 0, 0.245), 0.078, 0.016, trim, major=20, minor=6), 'shin.' + s)
            P(sphere(coll, name + '_foot' + s, (0.12 * sx, -0.055, 0.062), (0.085, 0.155, 0.070), boot, 16, 10), 'foot.' + s)
            P(box(coll, name + '_sole' + s, (0.12 * sx, -0.05, 0.022), (0.165, 0.29, 0.035), mat(name + '_sole', srgb('#0a0a0c'), 0.8), bevel=0.012), 'foot.' + s)

    arm.scale = (cfg['build'],) * 3
    return info

# ============================================================ BEAST
BEAST_BONES = [
    ('root', (0, 0, 0), (0, 0.3, 0.3), None),
    ('spine', (0, 0.58, 0.95), (0, 0.08, 1.00), 'root'),
    ('chest', (0, 0.08, 1.00), (0, -0.42, 1.03), 'spine'),
    ('neck', (0, -0.42, 1.04), (0, -0.70, 1.22), 'chest'),
    ('head', (0, -0.70, 1.22), (0, -1.06, 1.16), 'neck'),
    ('jaw', (0, -0.84, 1.07), (0, -1.10, 0.97), 'head'),
    ('tail1', (0, 0.60, 0.97), (0, 0.95, 1.06), 'spine'),
    ('tail2', (0, 0.95, 1.06), (0, 1.28, 1.30), 'tail1'),
]
for s, sx in (('L', 1), ('R', -1)):
    BEAST_BONES += [
        ('ear.' + s, (0.12 * sx, -0.68, 1.36), (0.18 * sx, -0.64, 1.60), 'head'),
        ('fu.' + s, (0.25 * sx, -0.40, 0.90), (0.25 * sx, -0.42, 0.50), 'chest'),
        ('fl.' + s, (0.25 * sx, -0.42, 0.50), (0.25 * sx, -0.40, 0.11), 'fu.' + s),
        ('fp.' + s, (0.25 * sx, -0.40, 0.11), (0.25 * sx, -0.60, 0.06), 'fl.' + s),
        ('bu.' + s, (0.25 * sx, 0.48, 0.90), (0.25 * sx, 0.54, 0.50), 'spine'),
        ('bl.' + s, (0.25 * sx, 0.54, 0.50), (0.25 * sx, 0.58, 0.11), 'bu.' + s),
        ('bp.' + s, (0.25 * sx, 0.58, 0.11), (0.25 * sx, 0.38, 0.06), 'bl.' + s),
    ]

def build_beast(coll, name='Beast'):
    arm = make_armature(coll, name, BEAST_BONES)
    info = dict(arm=arm, parts=[], eyes=[])
    def P(ob, bone):
        attach(ob, arm, bone); info['parts'].append(ob); return ob
    fur = mat(name + '_fur', srgb('#221e28'), rough=0.85, spec=0.2)
    fur2 = mat(name + '_fur2', srgb('#35272e'), rough=0.8, spec=0.25)
    fur3 = mat(name + '_fur3', srgb('#4a2a2c'), rough=0.8)
    claw = mat(name + '_claw', srgb('#d9d2c2'), rough=0.3, coat=0.3)
    tooth = mat(name + '_tooth', srgb('#f2ecdc'), rough=0.25)
    ember = emat(name + '_ember', srgb('#ff5a1e'), 3.2)
    ember2 = emat(name + '_ember2', srgb('#ffb347'), 4.0)
    eyem = emat(name + '_eye', srgb('#ff3b1f'), 7.0)
    eyec = emat(name + '_eyecore', (1.0, 0.85, 0.45, 1.0), 13.0)
    nose = mat(name + '_nose', srgb('#08080b'), rough=0.3, coat=0.4)

    # torso
    P(sphere(coll, name + '_body', (0, 0.12, 0.97), (0.30, 0.62, 0.34), fur, 24, 14), 'spine')
    P(sphere(coll, name + '_hips', (0, 0.52, 0.96), (0.27, 0.30, 0.30), fur, 20, 12), 'spine')
    P(sphere(coll, name + '_chest', (0, -0.32, 1.02), (0.35, 0.38, 0.40), fur2, 24, 14), 'chest')
    P(sphere(coll, name + '_ruff', (0, -0.46, 1.20), (0.33, 0.24, 0.30), fur3, 22, 12), 'chest')
    # chest ember core (glowing cracks)
    P(sphere(coll, name + '_core', (0, -0.665, 1.00), (0.075, 0.03, 0.09), ember, 14, 8), 'chest')
    for i in range(6):
        a = i * 1.05
        P(box(coll, name + f'_crack{i}', (0.31 * math.cos(a) * (1 if i % 2 else -1), -0.10 + 0.17 * i, 0.97 + 0.07 * math.sin(a)),
              (0.035, 0.11, 0.045), ember, rot=(R(20 * i), R(15 * i), R(40 * i)), bevel=0.01), 'spine')
    # back spikes
    for i in range(6):
        y = -0.42 + i * 0.17
        h = 0.30 - abs(i - 2) * 0.03
        P(cone(coll, name + f'_spike{i}', (0, y, 1.26 + 0.04 * math.sin(i)), 0.055, 0.006, h, fur2, segs=8, rot=(R(-22), 0, 0)), 'chest' if i < 3 else 'spine')
        P(sphere(coll, name + f'_spiketip{i}', (0, y + 0.07, 1.26 + h * 0.42), 0.022, ember, 8, 6), 'chest' if i < 3 else 'spine')
    # fur tufts along sides
    random.seed(21)
    for i in range(10):
        y = -0.35 + i * 0.10
        sx = 1 if i % 2 else -1
        P(cone(coll, name + f'_tuft{i}', (0.29 * sx, y, 0.90 + random.uniform(-0.1, 0.1)), 0.085, 0.01, 0.24, fur3, segs=7,
               rot=(R(150), R(60 * sx), 0)), 'chest' if y < 0.05 else 'spine')

    # neck + head
    P(capsule(coll, name + '_neck', (0, -0.46, 1.10), (0, -0.72, 1.22), 0.25, 0.21, fur2, 16), 'neck')
    P(sphere(coll, name + '_skull', (0, -0.86, 1.23), (0.235, 0.25, 0.215), fur, 24, 14), 'head')
    P(sphere(coll, name + '_snout', (0, -1.08, 1.15), (0.135, 0.20, 0.110), fur2, 20, 12), 'head')
    P(sphere(coll, name + '_noseb', (0, -1.265, 1.175), (0.055, 0.035, 0.042), nose, 12, 8), 'head')
    P(sphere(coll, name + '_browridge', (0, -1.02, 1.33), (0.20, 0.11, 0.06), fur2, 16, 8, rot=(R(-15), 0, 0)), 'head')
    # eyes (glowing, slanted)
    for s, sx in (('L', 1), ('R', -1)):
        e1 = P(sphere(coll, name + '_eyeS' + s, (0.115 * sx, -1.045, 1.285), (0.060, 0.030, 0.036), eyem, 16, 8, rot=(0, R(-18 * sx), R(12 * sx))), 'head')
        e2 = P(sphere(coll, name + '_eyeC' + s, (0.112 * sx, -1.068, 1.285), (0.028, 0.016, 0.018), eyec, 12, 6), 'head')
        P(cone(coll, name + '_brow' + s, (0.125 * sx, -1.06, 1.335), 0.045, 0.008, 0.16, fur, segs=7, rot=(R(78), 0, R(28 * sx))), 'head')
        info['eyes'] += [e1, e2]
    # ears
    for s, sx in (('L', 1), ('R', -1)):
        P(cone(coll, name + '_ear' + s, (0.15 * sx, -0.68, 1.46), 0.085, 0.008, 0.30, fur, segs=8, rot=(R(-14), R(16 * sx), 0)), 'ear.' + s)
        P(cone(coll, name + '_earin' + s, (0.145 * sx, -0.71, 1.45), 0.045, 0.004, 0.22, fur3, segs=6, rot=(R(-14), R(16 * sx), 0)), 'ear.' + s)
    # jaw + teeth
    P(sphere(coll, name + '_jaw', (0, -1.03, 1.035), (0.125, 0.20, 0.055), fur2, 18, 10), 'jaw')
    P(box(coll, name + '_jawglow', (0, -1.02, 1.075), (0.09, 0.22, 0.02), ember, bevel=0.008), 'jaw')
    for sx in (-1, 1):
        P(cone(coll, name + f'_ftooth{sx}a', (0.075 * sx, -1.235, 1.10), 0.020, 0.002, 0.085, tooth, segs=6, rot=(R(180), 0, 0)), 'head')
        P(cone(coll, name + f'_ftooth{sx}b', (0.090 * sx, -1.15, 1.10), 0.018, 0.002, 0.065, tooth, segs=6, rot=(R(180), 0, 0)), 'head')
        P(cone(coll, name + f'_ltooth{sx}a', (0.070 * sx, -1.215, 1.075), 0.018, 0.002, 0.070, tooth, segs=6), 'jaw')
        P(cone(coll, name + f'_ltusk{sx}', (0.095 * sx, -1.10, 1.065), 0.020, 0.003, 0.10, tooth, segs=6, rot=(R(10), 0, 0)), 'jaw')
    P(sphere(coll, name + '_cheekL', (0.13, -0.95, 1.15), (0.09, 0.13, 0.12), fur3, 14, 8), 'head')
    P(sphere(coll, name + '_cheekR', (-0.13, -0.95, 1.15), (0.09, 0.13, 0.12), fur3, 14, 8), 'head')

    # legs
    for s, sx in (('L', 1), ('R', -1)):
        P(capsule(coll, name + '_fu' + s, (0.25 * sx, -0.40, 0.92), (0.25 * sx, -0.42, 0.50), 0.15, 0.10, fur, 14), 'fu.' + s)
        P(sphere(coll, name + '_shoulder' + s, (0.27 * sx, -0.40, 0.90), (0.16, 0.18, 0.19), fur2, 16, 10), 'fu.' + s)
        P(capsule(coll, name + '_fl' + s, (0.25 * sx, -0.42, 0.52), (0.25 * sx, -0.40, 0.13), 0.10, 0.075, fur2, 14), 'fl.' + s)
        P(sphere(coll, name + '_fp' + s, (0.25 * sx, -0.50, 0.075), (0.115, 0.17, 0.085), fur, 16, 10), 'fp.' + s)
        for k in (-1, 0, 1):
            P(cone(coll, name + f'_fclaw{s}{k}', (0.25 * sx + k * 0.065, -0.635, 0.065), 0.028, 0.003, 0.11, claw, segs=6, rot=(R(100), 0, 0)), 'fp.' + s)
        P(capsule(coll, name + '_bu' + s, (0.25 * sx, 0.48, 0.92), (0.25 * sx, 0.54, 0.50), 0.17, 0.10, fur, 14), 'bu.' + s)
        P(sphere(coll, name + '_haunch' + s, (0.26 * sx, 0.48, 0.92), (0.15, 0.22, 0.24), fur2, 16, 10), 'bu.' + s)
        P(capsule(coll, name + '_bl' + s, (0.25 * sx, 0.54, 0.52), (0.25 * sx, 0.58, 0.13), 0.10, 0.07, fur2, 14), 'bl.' + s)
        P(sphere(coll, name + '_bp' + s, (0.25 * sx, 0.48, 0.075), (0.115, 0.17, 0.085), fur, 16, 10), 'bp.' + s)
        for k in (-1, 0, 1):
            P(cone(coll, name + f'_bclaw{s}{k}', (0.25 * sx + k * 0.065, 0.335, 0.065), 0.028, 0.003, 0.11, claw, segs=6, rot=(R(-100), 0, 0)), 'bp.' + s)
        # leg ember bands
        P(torus(coll, name + '_flband' + s, (0.25 * sx, -0.41, 0.36), 0.092, 0.012, ember, major=16, minor=6), 'fl.' + s)
        P(torus(coll, name + '_blband' + s, (0.25 * sx, 0.555, 0.34), 0.090, 0.012, ember, major=16, minor=6), 'bl.' + s)
    # tail
    P(capsule(coll, name + '_tail1', (0, 0.60, 0.97), (0, 0.96, 1.05), 0.085, 0.07, fur, 12), 'tail1')
    P(capsule(coll, name + '_tail2', (0, 0.96, 1.05), (0, 1.24, 1.24), 0.07, 0.03, fur2, 12), 'tail2')
    P(cone(coll, name + '_tailtip', (0, 1.24, 1.24), 0.075, 0.004, 0.28, fur3, segs=8, rot=(R(-52), 0, 0)), 'tail2')
    P(torus(coll, name + '_tailband', (0, 0.80, 1.02), 0.082, 0.012, ember, major=16, minor=6), 'tail1')
    return info

# ============================================================ ANIMATION HELPERS
def blink(info, frames):
    """Close the upper eyelids for a few frames (only the Z scale of the lid changes)."""
    for s in ('L', 'R'):
        lid = info['lids'][s]
        z_open = lid.scale.z
        z_closed = lid['z_closed']
        for f in frames:
            key(lid, 'scale', f - 2, z_open, index=2)
            key(lid, 'scale', f, z_closed, index=2)
            key(lid, 'scale', f + 3, z_open, index=2)

def look_eyes(info, frame, dx=0.0, dz=0.0):
    """Shift irises/pupils/highlights. dx > 0 = character's left (+X world); dz up."""
    for s, sx in (('L', 1), ('R', -1)):
        base = (0.070 * sx, -0.146, 1.782)
        for ob, off in zip(info['eyes'][s], ((0.004, 0.0, 0.0), (0.004, 0.0, 0.0), (0.008, 0.0, -0.004))):
            loc = ob.location.copy()
            loc.x += dx
            loc.z += dz
            ob.location = loc
            ob.keyframe_insert('location', frame=frame)

def talk(info, f0, f1, amp=1.0, seed=0):
    """Animate the mouth for a dialogue line."""
    random.seed(seed + int(f0))
    mo = info['mouth']
    z0 = mo.scale.z
    key(mo, 'scale', f0 - 1, z0 * 0.6, index=2)
    f = f0
    while f <= f1:
        o = random.uniform(0.35, 1.0) * amp
        key(mo, 'scale', f, z0 * (0.55 + 1.6 * o), index=2)
        f += random.choice((3, 4, 5))
    key(mo, 'scale', f1 + 2, z0 * 0.6, index=2)

def brow_raise(info, frame, dz=0.015):
    for s in ('L', 'R'):
        b = info['brows'][s]
        b.location.z += dz
        b.keyframe_insert('location', frame=frame)

def idle_pose(info, f0, f1, breath=0.025, sway=0.015, phase=0.0):
    arm = info['arm']
    for f in range(f0, f1 + 1, 8):
        t = (f - f0) / FPS
        pose(arm, 'chest', f, rot=(breath * math.sin(t * 1.9 + phase), 0, 0))
        pose(arm, 'spine', f, rot=(sway * math.sin(t * 1.3 + phase), 0.02 * math.sin(t * 0.9), 0))
        pose(arm, 'head', f, rot=(0.03 * math.sin(t * 1.1 + 1), 0.05 * math.sin(t * 0.7 + phase), 0.02 * math.sin(t * 0.8)))
        pose(arm, 'upper_arm.L', f, rot=(0.04 * math.sin(t * 1.9), 0, -0.06))
        pose(arm, 'upper_arm.R', f, rot=(-0.04 * math.sin(t * 1.9), 0, 0.06))
        pose(arm, 'forearm.L', f, rot=(-0.12 + 0.03 * math.sin(t * 1.9 + 0.5), 0, 0))
        pose(arm, 'forearm.R', f, rot=(-0.12 + 0.03 * math.sin(t * 1.9 + 0.5), 0, 0))

def head_turn(info, keys):
    """keys: list of (frame, rx, ry, rz) in radians for the head bone."""
    for f, rx, ry, rz in keys:
        pose(info['arm'], 'head', f, rot=(rx, ry, rz))

def arm_pose(info, side, frame, upper=None, fore=None, hand=None):
    if upper is not None:
        pose(info['arm'], 'upper_arm.' + side, frame, rot=upper)
    if fore is not None:
        pose(info['arm'], 'forearm.' + side, frame, rot=fore)
    if hand is not None:
        pose(info['arm'], 'hand.' + side, frame, rot=hand)

def walk_cycle(info, f0, f1, stride=0.50, arm_swing=0.40, bob=0.035, step=0.52, lean=0.06, phase=0.0):
    """Walk in place (root motion is applied to the armature object separately). Keys every 3 frames."""
    arm = info['arm']
    for f in range(f0, f1 + 1, 3):
        t = (f - f0) / FPS
        w = t / (step * 2.0) * 2 * math.pi + phase
        sL = math.sin(w); sR = -sL
        # legs: negative rx = forward
        pose(arm, 'thigh.L', f, rot=(-stride * sL, 0, 0))
        pose(arm, 'thigh.R', f, rot=(-stride * sR, 0, 0))
        pose(arm, 'shin.L', f, rot=(max(0.0, 0.75 * math.cos(w - 0.6) + 0.15), 0, 0))
        pose(arm, 'shin.R', f, rot=(max(0.0, 0.75 * math.cos(w + math.pi - 0.6) + 0.15), 0, 0))
        pose(arm, 'foot.L', f, rot=(0.15 * math.sin(w - 0.3), 0, 0))
        pose(arm, 'foot.R', f, rot=(0.15 * math.sin(w + math.pi - 0.3), 0, 0))
        # arms swing opposite to legs
        pose(arm, 'upper_arm.L', f, rot=(arm_swing * sL, 0, -0.07))
        pose(arm, 'upper_arm.R', f, rot=(arm_swing * sR, 0, 0.07))
        pose(arm, 'forearm.L', f, rot=(-0.28 - 0.18 * sL, 0, 0))
        pose(arm, 'forearm.R', f, rot=(-0.28 - 0.18 * sR, 0, 0))
        # torso
        pose(arm, 'hips', f, loc=(0.0, 0.0, bob * abs(math.cos(w)) - bob * 0.5), rot=(lean * 0.4, 0.07 * sL, 0))
        pose(arm, 'spine', f, rot=(lean, -0.08 * sL, 0))
        pose(arm, 'chest', f, rot=(lean * 0.5, -0.10 * sL, 0))
        pose(arm, 'head', f, rot=(-lean * 0.8, 0.05 * sL, 0))

def set_pose(arm, frame, poses):
    """poses: {bone: dict(rot=(..), loc=(..))}"""
    for b, p in poses.items():
        pose(arm, b, frame, rot=p.get('rot'), loc=p.get('loc'))
