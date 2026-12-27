"""REBORN EP01 ULTIMATE - VFX: magic circles, runes, barrier, status window, shockwaves, embers, titles."""
import bpy, bmesh, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import R

# ---------------------------------------------------------------- rune glyph strips
def _rune_glyph(coll, name, parent, m, x, y, z, s, rotz=0.0, seed=0):
    """A small angular glyph made of 3 thin emissive boxes."""
    random.seed(seed)
    root = bpy.data.objects.new(name, None)
    root.location = (x, y, z); root.rotation_euler = (0, 0, rotz)
    coll.objects.link(root)
    root.parent = parent
    for k in range(3):
        ang = random.choice([0, 0.5, 1.0, 1.57, 2.2, 2.7]) + random.uniform(-0.2, 0.2)
        ox = random.uniform(-0.25, 0.25) * s; oy = random.uniform(-0.25, 0.25) * s
        L = random.uniform(0.35, 0.7) * s
        b = box(coll, f'{name}_{k}', (ox + math.cos(ang) * L / 2, oy + math.sin(ang) * L / 2, 0), (L, 0.035 * s, 0.035 * s), m,
                rot=(0, 0, ang))
        b.parent = root
    return root

def magic_circle(coll, name, loc, radius=2.2, color='#59b8ff', strength=10.0, runes=20, plane='XY', parent=None, core='#e8f6ff'):
    """Flat magic circle with concentric rings, spokes, glyph runes and a rune ring.
    Returns root empty (rotate around local Z, scale to activate)."""
    cm = emat(name + '_m', srgb(color), strength)
    cm2 = emat(name + '_m2', srgb(core), strength * 1.3)
    root = bpy.data.objects.new(name, None)
    root.location = loc
    if plane == 'XZ':
        root.rotation_euler = (R(90), 0, 0)
    coll.objects.link(root)
    if parent is not None:
        root.parent = parent
    R0 = radius
    parts = []
    parts.append(torus(coll, name + '_r1', (0, 0, 0), R0, 0.035, cm2, major=64, minor=8))
    parts.append(torus(coll, name + '_r2', (0, 0, 0), R0 * 0.93, 0.014, cm, major=64, minor=6))
    parts.append(torus(coll, name + '_r3', (0, 0, 0), R0 * 0.74, 0.022, cm, major=56, minor=8))
    parts.append(torus(coll, name + '_r4', (0, 0, 0), R0 * 0.52, 0.014, cm2, major=48, minor=6))
    parts.append(torus(coll, name + '_r5', (0, 0, 0), R0 * 0.22, 0.018, cm2, major=32, minor=6))
    # radial spokes between r3 and r4, and ticks in outer band
    for i in range(12):
        a = 2 * math.pi * i / 12
        r = R0 * 0.80
        parts.append(box(coll, f'{name}_sp{i}', (r * math.cos(a), r * math.sin(a), 0), (R0 * 0.10, 0.025, 0.025), cm, rot=(0, 0, a)))
    for i in range(36):
        a = 2 * math.pi * i / 36
        r = R0 * (0.845 + (0.035 if i % 3 == 0 else 0.0))
        parts.append(box(coll, f'{name}_tk{i}', (r * math.cos(a), r * math.sin(a), 0), (0.10 if i % 3 == 0 else 0.055, 0.018, 0.018), cm, rot=(0, 0, a)))
    # triangle / hexagram
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        r = R0 * 0.74
        parts.append(box(coll, f'{name}_tri{i}', (r * 0.5 * math.cos(a + 1.05), r * 0.5 * math.sin(a + 1.05), 0), (r * 0.92, 0.022, 0.022), cm,
                         rot=(0, 0, a + 1.05 + math.pi / 2)))
    # runes in outer band
    for i in range(runes):
        a = 2 * math.pi * i / runes
        r = R0 * 0.83
        g = _rune_glyph(coll, f'{name}_g{i}', root, cm2, r * math.cos(a), r * math.sin(a), 0.01, R0 * 0.105, rotz=a + math.pi / 2, seed=i)
    for p in parts:
        p.parent = root
    return root

def rune_ring(coll, name, loc, radius, color='#8fd4ff', strength=9.0, count=28, thickness=0.022, rot=(0, 0, 0), parent=None):
    """A ring of small glyphs/arcs orbiting (for barriers and halos)."""
    m = emat(name + '_m', srgb(color), strength)
    root = bpy.data.objects.new(name, None)
    root.location = loc; root.rotation_euler = rot
    coll.objects.link(root)
    if parent is not None:
        root.parent = parent
    for i in range(count):
        a = 2 * math.pi * i / count
        if i % 2 == 0:
            b = box(coll, f'{name}_a{i}', (radius * math.cos(a), radius * math.sin(a), 0), (radius * 0.09, thickness, thickness), m, rot=(0, 0, a + math.pi / 2))
            b.parent = root
        else:
            g = _rune_glyph(coll, f'{name}_g{i}', root, m, radius * math.cos(a), radius * math.sin(a), 0.01, 0.075, rotz=a + math.pi / 2, seed=i)
    return root

def barrier(coll, name, center, radius=1.5, color='#2f86ff', core='#bfe6ff'):
    """Blue mana barrier: transparent emissive shell + orbiting rune rings + ground circle."""
    root = bpy.data.objects.new(name + '_root', None)
    root.location = center
    coll.objects.link(root)
    shell_m = mat(name + '_shell', srgb(color), rough=0.1, metal=0.0, emit=srgb(color), emit_strength=1.1, alpha=0.30, blend=True, backface=True)
    shell = sphere(coll, name + '_shell', (0, 0, 0), radius, shell_m, 40, 24)
    shell.parent = root
    shell.visible_shadow = False
    rim_m = emat(name + '_rim', srgb(core), 3.6, alpha=0.75, blend=True)
    rings = []
    for i, (ax, ay, r_mul, spd) in enumerate([(0, 0, 1.00, 0.9), (R(60), 0, 1.02, -1.3), (R(-55), R(40), 0.99, 1.7), (R(25), R(-65), 1.01, -2.1)]):
        rg = rune_ring(coll, f'{name}_ring{i}', (0, 0, 0), radius * r_mul, core, 4.0, count=22, rot=(ax, ay, 0), parent=root)
        rings.append((rg, spd))
        t = torus(coll, f'{name}_torus{i}', (0, 0, 0), radius * r_mul, 0.018, rim_m, rot=(ax, ay, 0), major=56, minor=6)
        t.parent = root
        t.visible_shadow = False
    gc = magic_circle(coll, name + '_gcirc', (center[0], center[1], 0.04), radius * 1.75, color, 4.8, runes=24)
    for rg, _spd in rings:
        rg['base_scale'] = tuple(rg.scale)
    return dict(root=root, shell=shell, rings=rings, gcircle=gc, radius=radius, base_shell=tuple(shell.scale), base_g=tuple(gc.scale))

def _mul(base, k):
    return (base[0] * k, base[1] * k, base[2] * k)

def animate_barrier(bar, f_in, f_full, f_out, f_end, rise=0.0, spin=0.06):
    """Grow the barrier in from f_in to f_full; if f_out is given, collapse it to f_end."""
    shell = bar['shell']; bs = bar['base_shell']; bg = bar['base_g']
    keyscale(shell, f_in - 1, _mul(bs, 0.02))
    keyscale(shell, f_full, bs)
    if f_out is not None:
        keyscale(shell, f_out, bs); keyscale(shell, f_end, _mul(bs, 0.02))
    for i, (rg, spd) in enumerate(bar['rings']):
        br = rg['base_scale']
        keyrot(rg, f_in, (rg.rotation_euler.x, rg.rotation_euler.y, 0.0))
        keyrot(rg, f_end, (rg.rotation_euler.x + 0.5 * spd, rg.rotation_euler.y + 0.4 * spd, spin * spd * 40))
        keyscale(rg, f_in - 1, _mul(br, 0.02)); keyscale(rg, f_full, br)
        if f_out is not None:
            keyscale(rg, f_out, br); keyscale(rg, f_end, _mul(br, 0.02))
    g = bar['gcircle']
    keyscale(g, f_in - 1, _mul(bg, 0.02)); keyscale(g, f_full, bg)
    if f_out is not None:
        keyscale(g, f_out, bg); keyscale(g, f_end, _mul(bg, 0.02))
    keyrot(g, f_in, (0, 0, 0)); keyrot(g, f_end, (0, 0, spin * 40 * 2))

def animate_circle(root, f_in, f_full, f_out=None, f_end=None, rot=2.0, wobble=0.0):
    keyscale(root, f_in - 1, 0.02)
    keyscale(root, f_full, 1.0)
    keyrot(root, f_in, (root.rotation_euler.x, root.rotation_euler.y, root.rotation_euler.z))
    if f_out:
        keyscale(root, f_out, 1.0)
        keyscale(root, f_end, 0.02)
        keyrot(root, f_end, (root.rotation_euler.x, root.rotation_euler.y, root.rotation_euler.z + rot))
    else:
        keyrot(root, f_full + 200, (root.rotation_euler.x, root.rotation_euler.y, root.rotation_euler.z + rot))

def shockwave(coll, name, loc, color='#bfe6ff', strength=10.0, r0=1.0, r1=9.0, f0=1, f1=20, z=0.08):
    m = emat(name + '_m', srgb(color), strength)
    t = torus(coll, name, loc, r0, 0.06 * r0, m, major=56, minor=8)
    keyscale(t, f0 - 1, 0.02); keyscale(t, f0, 0.35); keyscale(t, f1, r1 / r0)
    t.location.z = z
    return t

# ---------------------------------------------------------------- status window
def status_window(coll, name, loc, rot=(0, 0, 0), width=2.5, height=2.05):
    """Semi-transparent blue status panel with glowing 3D text (root local: X right, Y up, Z toward viewer)."""
    root = bpy.data.objects.new(name, None)
    root.location = loc; root.rotation_euler = rot
    coll.objects.link(root)
    panel_m = mat(name + '_panel', srgb('#0c2752'), rough=0.3, emit=srgb('#16408a'), emit_strength=0.5, alpha=0.78, blend=True)
    line_m = emat(name + '_line', srgb('#bfe3ff'), 3.2)
    txt_m = emat(name + '_txt', srgb('#f4faff'), 2.8)
    dim_m = emat(name + '_dim', srgb('#9cc7f2'), 2.0)
    gold_m = emat(name + '_gold', srgb('#ffd98a'), 3.2)
    p = plane(coll, name + '_bg', (0, 0, 0), (width, height), panel_m)
    p.parent = root
    p.visible_shadow = False
    for sx in (-1, 1):
        b = box(coll, f'{name}_frv{sx}', (sx * width / 2, 0, 0.01), (0.035, height, 0.012), line_m); b.parent = root
    for sy in (-1, 1):
        b = box(coll, f'{name}_frh{sy}', (0, sy * height / 2, 0.01), (width, 0.035, 0.012), line_m); b.parent = root
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = box(coll, f'{name}_ca{sx}{sy}', (sx * (width / 2 - 0.14), sy * height / 2, 0.02), (0.34, 0.05, 0.016), line_m); a.parent = root
            c = box(coll, f'{name}_cb{sx}{sy}', (sx * width / 2, sy * (height / 2 - 0.14), 0.02), (0.05, 0.34, 0.016), line_m); c.parent = root
    # sun icon above the panel
    sun = torus(coll, name + '_sun', (0, height / 2 + 0.30, 0.02), 0.10, 0.016, line_m, rot=(R(90), 0, 0), major=24, minor=6)
    sun.parent = root
    for i in range(8):
        a = 2 * math.pi * i / 8
        r = box(coll, f'{name}_ray{i}', (0.165 * math.cos(a), height / 2 + 0.30 + 0.165 * math.sin(a), 0.02), (0.07, 0.018, 0.012), line_m, rot=(0, 0, a))
        r.parent = root
    hdr = text_mesh(coll, name + '_hdr', 'STATUS', (-width / 2 + 0.16, height / 2 - 0.20, 0.02), 0.21, txt_m, align='LEFT', extrude=0.006, local=True)
    hdr.parent = root
    sub = text_mesh(coll, name + '_sub', 'ELARION // SOUL RECORD', (width / 2 - 0.16, height / 2 - 0.215, 0.02), 0.072, dim_m, align='RIGHT', extrude=0.004, local=True)
    sub.parent = root
    hl = box(coll, name + '_hline', (0, height / 2 - 0.355, 0.018), (width - 0.30, 0.022, 0.014), gold_m); hl.parent = root
    rows = ['Name : Ren Takahashi', 'Race : Human', 'Level : 1', 'Class : Unassigned', 'Magic : Unawakened', 'Unique Skill : Evolution']
    row_objs = []
    top = height / 2 - 0.56
    for i, txt in enumerate(rows):
        y = top - i * 0.255
        rl = box(coll, f'{name}_rowline{i}', (0, y - 0.095, 0.012), (width - 0.32, 0.012, 0.010), dim_m); rl.parent = root
        t = text_mesh(coll, f'{name}_row{i}', txt, (-width / 2 + 0.17, y, 0.022), 0.125 if i < 5 else 0.136, gold_m if i == 5 else txt_m, align='LEFT', extrude=0.005, local=True)
        t.parent = root
        row_objs.append((rl, t))
    return dict(root=root, rows=row_objs, hdr=hdr, sun=sun)

def reveal_status(win, f0, step=7, dur=8):
    keyscale(win['root'], f0 - 1, (0.02, 0.02, 0.02))
    keyscale(win['root'], f0 + 8, (1.04, 1.04, 1.04)); keyscale(win['root'], f0 + 12, (1, 1, 1))
    keyscale(win['hdr'], f0 + 4, (1, 0.001, 1)); keyscale(win['hdr'], f0 + 9, (1, 1.08, 1)); keyscale(win['hdr'], f0 + 12, (1, 1, 1))
    for i, (rl, t) in enumerate(win['rows']):
        f = f0 + 11 + i * step
        keyscale(rl, f - 1, (1, 0.001, 1)); keyscale(t, f - 1, (1, 0.001, 1))
        keyscale(rl, f + 5, (1, 1.10, 1)); keyscale(t, f + 5, (1, 1.10, 1))
        keyscale(rl, f + 8, (1, 1, 1)); keyscale(t, f + 8, (1, 1, 1))

# ---------------------------------------------------------------- title cards
def title_card(coll, name, loc, small, big, rot=(R(90), 0, 0), width=7.2, small_size=0.40, big_size=0.66):
    root = bpy.data.objects.new(name, None)
    root.location = loc; root.rotation_euler = rot
    coll.objects.link(root)
    tm = emat(name + '_tm', srgb('#fff6e2'), 2.4)
    lm = emat(name + '_lm', srgb('#ffe3b0'), 2.0)
    dm = emat(name + '_dm', srgb('#e8dcc6'), 1.4)
    a = text_mesh(coll, name + '_small', small, (0, 1.02, 0.01), small_size, tm, align='CENTER', extrude=0.004, local=True); a.parent = root
    b = text_mesh(coll, name + '_big', big, (0, 0.0, 0.01), big_size, tm, align='CENTER', extrude=0.006, local=True); b.parent = root
    l1 = box(coll, name + '_l1', (0, 0.50, 0.008), (width, 0.022, 0.012), lm); l1.parent = root
    l2 = box(coll, name + '_l2', (0, -0.68, 0.008), (width, 0.022, 0.012), lm); l2.parent = root
    d = text_mesh(coll, name + '_foot', "THE GODDESS'S GIFT: A SECOND LIFE  -  EPISODE 1", (0, -1.70, 0.008), 0.16, dm, align='CENTER', extrude=0.003, local=True); d.parent = root
    return dict(root=root, small=a, big=b, lines=[l1, l2], foot=d)

def animate_title(card, f_in, f_full, f_hold_end=None):
    r = card['root']
    keyscale(r, f_in - 1, (0.01, 1, 1)); keyscale(r, f_full, (1, 1, 1))
    for o in card['lines']:
        keyscale(o, f_in, (0.01, 1, 1)); keyscale(o, f_full, (1, 1, 1))
    for o in (card['small'], card['big'], card['foot']):
        keyscale(o, f_in, (0.01, 1, 1)); keyscale(o, f_full + 2, (1, 1, 1))

# ---------------------------------------------------------------- particle presets
def embers(coll, name, loc, count=90, f0=1, f1=200, life=40, color='#ff6a22', size=0.035, area=0.7, seed=3, strength=9.0):
    m = emat(name + '_m', srgb(color), strength)
    return add_particles(coll, name, loc, count, f0, f1, life, size, m, vel=(0, 0, 0.35), spread=0.35, area=area, gravity=0.0, brownian=0.4, seed=seed)

def sparkles(coll, name, loc, count=80, f0=1, f1=60, life=28, color='#cfe6ff', size=0.03, spread=1.2, seed=5, strength=10.0, area=0.25):
    m = emat(name + '_m', srgb(color), strength)
    return add_particles(coll, name, loc, count, f0, f1, life, size, m, vel=(0, 0, 0.5), spread=spread, area=area, gravity=0.0, brownian=0.5, seed=seed)

def orbit_sparkles(coll, name, center, radius, count, f0, f1, life, color='#ffffff', size=0.035, seed=2, strength=6.0):
    """Sparkles emitted from a torus-shaped shell around a point (magic circle / halo dust)."""
    m = emat(name + '_m', srgb(color), strength)
    em = add_particles(coll, name, center, count, f0, f1, life, size, m, vel=(0, 0, 0.25), spread=0.25, area=radius, gravity=0.0, brownian=0.35, seed=seed)
    s = em.particle_systems[0].settings
    s.emit_from = 'FACE'
    s.distribution = 'RAND'
    return em
