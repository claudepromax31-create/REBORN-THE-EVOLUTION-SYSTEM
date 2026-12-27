"""REBORN EP01 ULTIMATE - shots S08-S13 (night forest, Ember Beast, barrier, castle wall)."""
import bpy, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import *
from rb_env import *
from rb_vfx import *
from rb_shotlib import *

def _night_base(shot):
    sc = new_scene(shot)
    c = coll('Set'); ch = coll('Chars'); fx = coll('FX'); cc = coll('Cam')
    set_world(sc, srgb('#050b1c'), srgb('#182a50'), 0.42)
    night_lights(c)
    refs = build_forest(c, shot + '_forest', 'night', seed=5, clearing=3.8, n_trees=17, grass=520, motes=150, shafts=False, fog=True)
    setup_render(sc, samples=4)
    setup_compositor(sc, bloom=0.50, threshold=1.0, saturation=1.08)
    return sc, c, ch, fx, cc, refs

def beast_walk(beast, f0, f1, stride=0.42, lift=0.55, step=0.50, phase=0.0, stalk=0.0, tail=0.25):
    arm = beast['arm']
    for f in range(f0, f1 + 1, 3):
        t = (f - f0) / FPS
        w = t / (step * 2.0) * 2 * math.pi + phase
        s = math.sin(w); c = math.cos(w)
        # diagonal gait: FL with BR, FR with BL
        for side, sx in (('L', 1), ('R', -1)):
            ph = 0.0 if side == 'L' else math.pi
            a = w + ph
            pose(arm, 'fu.' + side, f, rot=(-stride * math.sin(a) - stalk, 0, 0))
            pose(arm, 'fl.' + side, f, rot=(lift * max(0.0, math.cos(a - 0.5)) + 0.12, 0, 0))
            pose(arm, 'fp.' + side, f, rot=(-0.35 * max(0.0, math.cos(a - 0.5)) + 0.05, 0, 0))
            pb = w + ph + math.pi
            pose(arm, 'bu.' + side, f, rot=(-stride * 0.95 * math.sin(pb) + stalk * 0.5, 0, 0))
            pose(arm, 'bl.' + side, f, rot=(lift * max(0.0, math.cos(pb - 0.5)) + 0.12, 0, 0))
            pose(arm, 'bp.' + side, f, rot=(-0.35 * max(0.0, math.cos(pb - 0.5)) + 0.05, 0, 0))
            pose(arm, 'ear.' + side, f, rot=(0.06 * math.sin(w * 2), 0, 0.05 * math.sin(w)))
        pose(arm, 'spine', f, loc=(0, 0, 0.035 * math.sin(w * 2 + 0.6)), rot=(0.025 * math.sin(w * 2), 0.05 * math.sin(w), 0))
        pose(arm, 'chest', f, rot=(-0.03 * math.sin(w * 2 + 0.4), -0.04 * math.sin(w), 0))
        pose(arm, 'neck', f, rot=(0.06 * math.sin(w * 2 + 0.9) + stalk * 0.2, 0.05 * math.sin(w + 0.5), 0))
        pose(arm, 'head', f, rot=(0.05 * math.sin(w * 2 + 1.3), 0.06 * math.sin(w + 0.7), 0))
        pose(arm, 'tail1', f, rot=(0.06 * math.sin(w * 2), 0, tail * math.sin(w * 0.5)))
        pose(arm, 'tail2', f, rot=(0.10 * math.sin(w * 2 + 1.0), 0, tail * 1.4 * math.sin(w * 0.5 - 0.6)))

def beast_idle(beast, f0, f1, phase=0.0, amp=1.0, jaw_open=None, head_pitch=0.0):
    arm = beast['arm']
    for f in range(f0, f1 + 1, 6):
        t = (f - f0) / FPS
        pose(arm, 'chest', f, rot=(0.035 * amp * math.sin(t * 1.9 + phase), 0, 0))
        pose(arm, 'spine', f, rot=(0.02 * amp * math.sin(t * 1.4 + phase), 0, 0))
        pose(arm, 'neck', f, rot=(head_pitch * 0.5 + 0.04 * amp * math.sin(t * 1.3 + 0.5), 0.06 * amp * math.sin(t * 0.7), 0))
        pose(arm, 'head', f, rot=(head_pitch * 0.5 + 0.035 * amp * math.sin(t * 1.7 + 1.0), 0.08 * amp * math.sin(t * 0.8 + phase), 0.03 * amp * math.sin(t * 0.9)))
        pose(arm, 'tail1', f, rot=(0.03 * math.sin(t * 1.6), 0, 0.28 * math.sin(t * 1.1 + phase)))
        pose(arm, 'tail2', f, rot=(0.05 * math.sin(t * 1.8 + 0.5), 0, 0.38 * math.sin(t * 1.1 + phase - 0.7)))
    if jaw_open is not None:
        for f, j in jaw_open:
            pose(arm, 'jaw', f, rot=(j, 0, 0))

def _eye_pulse(beast, frames, s=1.18):
    for e in beast['eyes']:
        b = tuple(e.scale)
        for f in frames:
            keyscale(e, f - 4, b); keyscale(e, f, tuple(v * s for v in b)); keyscale(e, f + 6, b)

# ------------------------------------------------------------------ S08
def S08():
    sc, c, ch, fx, cc, refs = _night_base('S08')
    ren = build_human(ch, REN_CFG)
    beast = build_beast(ch)
    place(ren, (-0.15, 0.0, 0.0), (0, 0, math.pi))
    barm = beast['arm']
    # beast stalks out of the dark trees toward Ren
    place(beast, (0.55, 8.6, 0.0), (0, 0, 0.10), 497)
    place(beast, (0.55, 8.6, 0.0), (0, 0, 0.10), 505)
    place(beast, (0.18, 2.85, 0.0), (0, 0, 0.0), 562)
    place(beast, (0.18, 2.85, 0.0), (0, 0, 0.0), 574)
    beast_walk(beast, 505, 560, stride=0.34, lift=0.40, step=0.62, stalk=0.06)
    beast_idle(beast, 560, 574, phase=0.4, amp=1.2)
    pose(barm, 'jaw', 556, rot=(0.0, 0, 0)); pose(barm, 'jaw', 566, rot=(0.22, 0, 0)); pose(barm, 'jaw', 574, rot=(0.30, 0, 0))
    _eye_pulse(beast, [548, 560, 570], 1.22)
    embers(fx, 'S08_embers', (0.2, 2.9, 1.15), 90, 500, 574, 34, '#ff6a22', 0.038, 0.85, 3)
    embers(fx, 'S08_embers_b', (0.4, 5.6, 1.15), 60, 502, 540, 34, '#ff7a2a', 0.034, 0.8, 5)
    ring = magic_circle(fx, 'S08_ring', (0.18, 2.85, 0.05), 1.35, '#ff5230', 4.0, runes=14)
    animate_circle(ring, 548, 562, rot=1.4)
    add_point(c, 'BeastGlow', (0.18, 2.55, 1.05), 9.0, srgb('#ff6a2a'), 0.4)
    # Ren reacts
    idle_pose(ren, 497, 538, phase=0.2)
    talk(ren, 546, 573, 1.05, 8)
    blink(ren, [528, 562])
    head_turn(ren, [(497, 0.0, 0.10, 0.0), (512, 0.0, -0.20, 0.0), (530, -0.06, 0.02, 0.0), (546, -0.10, 0.0, 0.0), (574, -0.08, 0.04, 0.02)])
    look_eyes(ren, 497, 0.0, 0.0); look_eyes(ren, 512, -0.012, 0.0); look_eyes(ren, 530, 0.0, 0.0)
    for f, ua, fa, lean in [(534, 0.0, -0.12, 0.0), (544, -0.95, -1.25, -0.14), (560, -1.05, -1.40, -0.18), (574, -0.95, -1.30, -0.16)]:
        for s in ('L', 'R'):
            pose(ren['arm'], 'upper_arm.' + s, f, rot=(ua, 0, -0.30 if s == 'L' else 0.30))
            pose(ren['arm'], 'forearm.' + s, f, rot=(fa, 0, 0))
        pose(ren['arm'], 'spine', f, rot=(lean, 0, 0)); pose(ren['arm'], 'chest', f, rot=(lean * 0.6, 0, 0))
    cam = add_camera(cc, 'Cam', lens=30)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(497, (1.65, -3.85, 1.32), (0.10, 1.45, 1.25)), (574, (0.95, -2.95, 1.52), (0.14, 2.35, 1.30))])
    sc.camera = cam
    cam_shake(cam, 541, 562, 0.022, 2, 8)

# ------------------------------------------------------------------ S09
def S09():
    sc, c, ch, fx, cc, refs = _night_base('S09')
    beast = build_beast(ch)
    ren = build_human(ch, REN_CFG)
    place(ren, (0.0, -0.6, 0.0), (0, 0, math.pi))
    barm = beast['arm']
    place(beast, (0.15, 2.75, 0.0), (0, 0, 0.0), 575)
    place(beast, (0.15, 2.45, 0.0), (0, 0, 0.0), 620)
    place(beast, (0.15, 2.42, 0.0), (0, 0, 0.0), 634)
    beast_walk(beast, 575, 616, stride=0.26, lift=0.34, step=0.72, stalk=0.08)
    beast_idle(beast, 616, 634, phase=0.8, amp=1.3, head_pitch=0.10)
    for f, j in [(580, 0.05), (592, 0.16), (600, 0.46), (606, 0.22), (610, 0.48), (616, 0.30), (624, 0.10), (632, 0.28), (634, 0.30)]:
        pose(barm, 'jaw', f, rot=(j, 0, 0))
    for f, r in [(575, 0.0), (592, 0.12), (600, 0.05), (610, 0.14), (620, 0.08), (634, 0.10)]:
        pose(barm, 'neck', f, rot=(r, 0, 0))
        pose(barm, 'head', f, rot=(r, 0.04 * math.sin(f * 0.2), 0))
    _eye_pulse(beast, [586, 600, 612, 628], 1.25)
    embers(fx, 'S09_embers', (0.15, 2.3, 1.25), 100, 575, 634, 30, '#ff6a22', 0.036, 0.95, 4)
    add_point(c, 'BeastGlow', (0.15, 2.25, 1.1), 10.0, srgb('#ff6a2a'), 0.4)
    add_point(c, 'EyeGlow', (0.15, 1.62, 1.32), 3.0, srgb('#ff3b1f'), 0.2)
    ring = magic_circle(fx, 'S09_ring', (0.15, 2.45, 0.05), 1.35, '#ff5230', 4.0, runes=14)
    animate_circle(ring, 575, 577, rot=1.0)
    cam = add_camera(cc, 'Cam', lens=35, fstop=2.6)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam.data.dof.focus_object = tgt
    cam_move(rig, tgt, [(575, (2.15, -0.55, 0.62), (0.10, 2.55, 1.18)), (600, (1.80, 0.05, 0.72), (0.12, 2.50, 1.26)), (634, (1.30, 0.95, 0.90), (0.14, 2.42, 1.32))])
    sc.camera = cam
    cam_shake(cam, 594, 618, 0.02, 2, 9)

# ------------------------------------------------------------------ S10
def S10():
    sc, c, ch, fx, cc, refs = _night_base('S10')
    ren = build_human(ch, REN_CFG)
    beast = build_beast(ch)
    place(ren, (0.0, 0.0, 0.0), (0, 0, math.pi))
    barm = beast['arm']; rarm = ren['arm']
    place(beast, (0.20, 3.05, 0.0), (0, 0, 0.0), 635)
    place(beast, (0.20, 3.05, 0.0), (0, 0, 0.0), 640)
    place(beast, (0.32, 3.70, 0.0), (0, 0, 0.12), 656)
    place(beast, (0.32, 3.70, 0.0), (0, 0, 0.12), 694)
    beast_walk(beast, 640, 656, stride=0.40, lift=0.50, step=0.42, phase=0.8)
    beast_idle(beast, 658, 694, phase=0.2, amp=1.1)
    for f, j in [(640, 0.30), (646, 0.44), (658, 0.10), (672, 0.04), (694, 0.08)]:
        pose(barm, 'jaw', f, rot=(j, 0, 0))
    for f, nr in [(640, 0.10), (654, -0.12), (668, -0.05), (694, 0.0)]:
        pose(barm, 'neck', f, rot=(nr, 0.22, 0)); pose(barm, 'head', f, rot=(nr, 0.26, 0.08))
    _eye_pulse(beast, [646, 664, 682], 1.2)
    # barrier
    bar = barrier(fx, 'S10_barrier', (0.0, 0.0, 0.98), radius=1.28)
    animate_barrier(bar, 640, 656, None, 694, spin=0.05)
    flash = sphere(fx, 'S10_flash', (0.0, 0.0, 0.98), 1.0, emat('S10_flashm', srgb('#bfe6ff'), 5.5, alpha=0.55, blend=True), 24, 12)
    flash.visible_shadow = False
    keyscale(flash, 638, 0.02); keyscale(flash, 646, 2.4); keyscale(flash, 660, 0.02)
    shockwave(fx, 'S10_shock', (0.0, 0.0, 0.10), '#9fd8ff', 4.5, 1.0, 11.0, 644, 666)
    sparkles(fx, 'S10_spark', (0.0, 0.0, 1.0), 140, 642, 668, 30, '#bfe6ff', 0.036, 2.4, 12, 4.2, 0.9)
    add_point(c, 'BarrierLight', (0.0, -0.2, 1.4), 16.0, srgb('#4f9bff'), 0.5)
    # Ren braces, then relaxes a little
    idle_pose(ren, 635, 640, phase=0.0)
    for f, ua, fa, lean in [(635, -0.55, -1.15, -0.08), (640, -0.95, -1.35, -0.14), (658, -0.80, -1.10, -0.06), (678, -0.25, -0.55, 0.0), (694, -0.15, -0.40, 0.0)]:
        for s in ('L', 'R'):
            pose(rarm, 'upper_arm.' + s, f, rot=(ua, 0, -0.35 if s == 'L' else 0.35))
            pose(rarm, 'forearm.' + s, f, rot=(fa, 0, 0))
        pose(rarm, 'spine', f, rot=(lean, 0, 0)); pose(rarm, 'chest', f, rot=(lean * 0.6, 0, 0))
    head_turn(ren, [(635, -0.05, 0.0, 0.0), (648, -0.12, 0.05, -0.04), (664, -0.08, 0.0, 0.0), (694, -0.06, -0.05, 0.0)])
    blink(ren, [650, 676])
    embers(fx, 'S10_embers', (0.32, 3.4, 1.15), 70, 640, 694, 32, '#ff6a22', 0.034, 0.8, 6)
    cam = add_camera(cc, 'Cam', lens=32)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(635, (2.90, -3.30, 1.78), (0.05, 0.35, 1.20)), (656, (2.55, -2.95, 1.68), (0.02, 0.25, 1.25)), (694, (2.15, -2.60, 1.62), (0.02, 0.22, 1.30))])
    sc.camera = cam
    cam_shake(cam, 640, 658, 0.03, 2, 10)

# ------------------------------------------------------------------ S11
def S11():
    sc, c, ch, fx, cc, refs = _night_base('S11')
    ren = build_human(ch, REN_CFG)
    beast = build_beast(ch)
    place(ren, (0.0, 0.0, 0.0), (0, 0, math.pi))
    barm = beast['arm']; rarm = ren['arm']
    place(beast, (0.32, 3.70, 0.0), (0, 0, 0.12), 695)
    place(beast, (0.32, 3.70, 0.0), (0, 0, 0.14), 708)
    place(beast, (0.45, 3.95, 0.0), (0, 0, 2.80), 726)
    place(beast, (1.65, 8.60, 0.0), (0, 0, 2.88), 752)
    place(beast, (1.85, 10.2, 0.0), (0, 0, 2.92), 765)
    beast_idle(beast, 695, 708, phase=0.5, amp=1.4)
    for f, j in [(695, 0.30), (702, 0.42), (712, 0.14), (726, 0.06), (765, 0.06)]:
        pose(barm, 'jaw', f, rot=(j, 0, 0))
    for f, nr in [(695, -0.02), (702, -0.22), (718, -0.10), (765, -0.06)]:
        pose(barm, 'neck', f, rot=(nr, 0.10 if f < 710 else 0.0, 0)); pose(barm, 'head', f, rot=(nr, 0.12 if f < 710 else 0.0, 0.06 if f < 710 else 0.0))
    for s in ('L', 'R'):
        for b in ('fu', 'fl', 'fp', 'bu', 'bl', 'bp'):
            pose(barm, b + '.' + s, 708, rot=(0, 0, 0))
            pose(barm, b + '.' + s, 726, rot=(0, 0, 0))
    beast_walk(beast, 726, 765, stride=0.62, lift=0.72, step=0.36, phase=0.2)
    _eye_pulse(beast, [704, 730], 1.2)
    bar = barrier(fx, 'S11_barrier', (0.0, 0.0, 0.98), radius=1.28)
    animate_barrier(bar, 650, 652, 762, 765, spin=0.07)
    # keep barrier fully grown through the shot
    bs = bar['base_shell']
    keyscale(bar['shell'], 695, bs); keyscale(bar['shell'], 761, bs)
    for rg, _spd in bar['rings']:
        keyscale(rg, 695, rg['base_scale']); keyscale(rg, 761, rg['base_scale'])
    keyscale(bar['gcircle'], 695, bar['base_g']); keyscale(bar['gcircle'], 761, bar['base_g'])
    for f in (702, 712, 728, 738):
        keyscale(bar['shell'], f - 2, bs); keyscale(bar['shell'], f + 2, tuple(v * 1.12 for v in bs)); keyscale(bar['shell'], f + 6, bs)
    shockwave(fx, 'S11_shock1', (0.0, 0.0, 0.10), '#9fd8ff', 4.5, 1.0, 15.0, 700, 728)
    shockwave(fx, 'S11_shock2', (0.0, 0.0, 0.10), '#cfe6ff', 3.8, 0.8, 18.0, 724, 756)
    sparkles(fx, 'S11_spark', (0.0, 0.0, 1.0), 160, 700, 760, 32, '#bfe6ff', 0.036, 2.8, 13, 4.2, 1.0)
    embers(fx, 'S11_embers', (0.5, 4.0, 1.15), 80, 700, 765, 32, '#ff6a22', 0.034, 0.8, 7)
    add_point(c, 'BarrierLight', (0.0, -0.2, 1.4), 16.0, srgb('#4f9bff'), 0.5)
    add_point(c, 'BeastGlow', (0.45, 3.7, 1.1), 8.0, srgb('#ff6a2a'), 0.4)
    # Ren: lowers his guard, looks down at his hands, then watches the beast flee
    idle_pose(ren, 695, 700, phase=0.3)
    for f, ua, fa in [(695, -0.15, -0.40), (706, -0.70, -1.10), (722, -0.30, -0.80), (742, 0.0, -0.20), (765, 0.0, -0.18)]:
        for s in ('L', 'R'):
            pose(rarm, 'upper_arm.' + s, f, rot=(ua, 0, -0.30 if s == 'L' else 0.30))
            pose(rarm, 'forearm.' + s, f, rot=(fa, 0, 0))
    head_turn(ren, [(695, -0.08, 0.0, 0.0), (708, -0.12, 0.0, -0.03), (722, -0.02, 0.0, 0.0), (736, 0.02, 0.22, 0.03), (750, 0.06, 0.42, 0.05), (765, 0.06, 0.48, 0.04)])
    look_eyes(ren, 695, 0.0, 0.0); look_eyes(ren, 722, 0.0, -0.012); look_eyes(ren, 742, 0.012, 0.0)
    blink(ren, [712, 746])
    cam = add_camera(cc, 'Cam', lens=34)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(695, (1.05, -3.25, 1.48), (0.0, 0.10, 1.34)), (730, (1.42, -3.05, 1.56), (0.05, 0.15, 1.36)), (765, (1.70, -2.80, 1.66), (0.10, 0.15, 1.38))])
    sc.camera = cam
    cam_shake(cam, 699, 712, 0.028, 2, 11)

# ------------------------------------------------------------------ S12
def S12():
    sc = new_scene('S12')
    c = coll('Set'); ch = coll('Chars'); fx = coll('FX'); cc = coll('Cam')
    set_world(sc, srgb('#040814'), srgb('#14223f'), 0.55)
    night_lights(c, moon=1.25, fill=0.42, rim=1.8)
    spots = build_castle_wall(c, 'S12_wall')
    watcher = build_human(ch, HOOD_CFG)
    place(watcher, spots['spot'], (0, 0, 0.12))
    watcher['arm'].scale = (1.65, 1.65, 1.65)
    # recompute feet after scale: scale is about the armature origin at feet, so spot stays valid
    warm = watcher['arm']
    for f in range(766, 814, 6):
        t = (f - 766) / FPS
        pose(warm, 'chest', f, rot=(0.035 * math.sin(t * 1.5), 0, 0.02 * math.sin(t * 1.1)))
        pose(warm, 'spine', f, rot=(0.02 * math.sin(t * 1.2), 0.03 * math.sin(t * 0.8), 0))
        pose(warm, 'head', f, rot=(0.10 + 0.04 * math.sin(t * 1.3), 0.10 * math.sin(t * 0.7), 0.03 * math.sin(t)))
        pose(warm, 'upper_arm.L', f, rot=(0.05 * math.sin(t * 1.4), 0, -0.12))
        pose(warm, 'upper_arm.R', f, rot=(-0.05 * math.sin(t * 1.4), 0, 0.12))
        pose(warm, 'forearm.L', f, rot=(-0.45, 0, 0)); pose(warm, 'forearm.R', f, rot=(-0.45, 0, 0))
    blink(watcher, [786, 804])
    # cloth sway: a flag / cloak strip on the wall
    flag_m = mat('S12_flag', srgb('#5a2130'), 0.8)
    flag = plane(c, 'S12_banner', (8.2, 3.4, 15.2), (1.5, 4.2), flag_m, rot=(R(90), 0, R(90)))
    for f in range(766, 814, 5):
        t = (f - 766) / FPS
        keyrot(flag, f, (R(90), 0.14 * math.sin(t * 2.6), R(90)))
    # moon, stars, fog, light shafts
    sky_glow(fx, 'S12_moon', (-22, 60, 38), 5.5, '#dfe8ff', 5.0)
    add_particles(c, 'S12_stars', (2, 40, 30), 90, 1, 5, 600, 0.10, emat('S12_starm', srgb('#dbe8ff'), 6.0), vel=(0, 0, 0), spread=0.0, area=26.0, brownian=0.0, seed=4)
    streak_m = grad_mat('S12_moonbeam', srgb('#9db9ff'), srgb('#9db9ff'), 2.0, 0.11, blend=True)
    for i, (x, y) in enumerate([(-4.5, 1.5), (3.5, 2.0), (12.0, 2.0), (6.5, 4.0)]):
        s = cone(fx, f'S12_beam{i}', (x, y, 11.0), 2.2, 0.7, 22.0, streak_m, segs=14, rot=(R(24), R(16), 0), smooth=True)
        s.visible_shadow = False
    fog_m = grad_mat('S12_fog', srgb('#6b86b8'), srgb('#6b86b8'), 1.2, 0.16, blend=True)
    for i, (x, y, z, w, h) in enumerate([(2, 5, 2.2, 30, 6), (-8, 4, 3.0, 16, 7), (14, 5, 3.4, 18, 8), (4, 8, 15.5, 26, 3.5)]):
        p = plane(fx, f'S12_fog{i}', (x, y, z), (w, h), fog_m, rot=(R(90), 0, 0)); p.visible_shadow = False
    add_particles(fx, 'S12_mist', (2, 2, 9), 60, 1, 300, 180, 0.05, emat('S12_mistm', srgb('#9fb7e6'), 2.0), vel=(0.04, 0, 0.03), spread=0.06, area=10.0, brownian=0.2, seed=6)
    # torch flicker
    random.seed(12)
    for nm in ('S12_wall_torchlight0', 'S12_wall_torchlight1'):
        lt = bpy.data.objects[nm]
        for f in range(766, 814, 2):
            lt.data.energy = 14.0 + random.uniform(-4, 4)
            lt.data.keyframe_insert('energy', frame=f)
    for nm in ('S12_wall_flame0', 'S12_wall_flame1'):
        fl = bpy.data.objects[nm]
        for f in range(766, 814, 2):
            keyscale(fl, f, (1.0, 1.0, 0.85 + random.uniform(0, 0.5)))
    setup_render(sc, samples=4)
    setup_compositor(sc, bloom=0.55, threshold=0.95, saturation=1.04, lift=(0.96, 0.98, 1.04))
    cam = add_camera(cc, 'Cam', lens=30)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(766, (5.9, -16.5, 6.2), (3.0, 0.6, 10.2)), (790, (5.3, -13.2, 8.0), (3.3, 0.6, 11.5)), (813, (4.9, -10.4, 9.0), (3.9, 0.6, 12.4))])
    sc.camera = cam
    cam_shake(cam, 782, 796, 0.03, 2, 12)

# ------------------------------------------------------------------ S13
def S13():
    sc, c, ch, fx, cc, refs = _night_base('S13')
    ren = build_human(ch, REN_CFG)
    beast = build_beast(ch)
    place(ren, (-0.55, -0.15, 0.0), (0, 0, math.pi - 0.35))
    barm = beast['arm']; rarm = ren['arm']
    place(beast, (0.30, 3.55, 0.0), (0, 0, 0.10), 814)
    place(beast, (0.40, 3.70, 0.0), (0, 0, 2.70), 828)
    place(beast, (1.35, 7.60, 0.0), (0, 0, 2.86), 844)
    place(beast, (1.70, 10.4, 0.0), (0, 0, 2.92), 853)
    beast_idle(beast, 814, 822, phase=0.2, amp=1.2)
    for f, j in [(814, 0.28), (822, 0.10), (853, 0.06)]:
        pose(barm, 'jaw', f, rot=(j, 0, 0))
    for s in ('L', 'R'):
        for b in ('fu', 'fl', 'fp', 'bu', 'bl', 'bp'):
            pose(barm, b + '.' + s, 822, rot=(0, 0, 0))
    beast_walk(beast, 828, 853, stride=0.62, lift=0.70, step=0.34, phase=0.4)
    embers(fx, 'S13_embers', (0.6, 4.2, 1.15), 70, 814, 853, 30, '#ff6a22', 0.034, 0.8, 9)
    embers(fx, 'S13_embers2', (1.2, 7.0, 1.15), 40, 830, 853, 26, '#ff8a3a', 0.03, 0.8, 10)
    bar = barrier(fx, 'S13_barrier', (-0.55, -0.15, 0.98), radius=1.18)
    animate_barrier(bar, 650, 652, 834, 848, spin=0.05)
    keyscale(bar['shell'], 814, bar['base_shell']); keyscale(bar['shell'], 834, bar['base_shell'])
    for rg, _ in bar['rings']:
        keyscale(rg, 814, rg['base_scale']); keyscale(rg, 834, rg['base_scale'])
    keyscale(bar['gcircle'], 814, bar['base_g']); keyscale(bar['gcircle'], 834, bar['base_g'])
    shockwave(fx, 'S13_shock', (-0.55, -0.15, 0.10), '#9fd8ff', 3.2, 1.0, 7.0, 836, 850)
    sparkles(fx, 'S13_spark', (-0.55, -0.15, 1.0), 50, 832, 846, 20, '#bfe6ff', 0.03, 1.8, 14, 3.6, 0.7)
    idle_pose(ren, 814, 853, phase=0.5)
    head_turn(ren, [(814, -0.04, 0.10, 0.0), (830, -0.02, 0.25, 0.02), (853, 0.0, 0.32, 0.03)])
    blink(ren, [836])
    add_point(c, 'BarrierLight', (-0.55, -0.3, 1.4), 10.0, srgb('#4f9bff'), 0.5)
    cam = add_camera(cc, 'Cam', lens=30)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(814, (2.85, -3.50, 1.05), (-0.25, 3.3, 1.05)), (853, (2.45, -3.05, 1.28), (-0.15, 3.7, 1.05))])
    sc.camera = cam
