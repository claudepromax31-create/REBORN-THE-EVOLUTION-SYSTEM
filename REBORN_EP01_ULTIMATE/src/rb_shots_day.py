"""REBORN EP01 ULTIMATE - shots S01-S07 (Elarion forest, day)."""
import bpy, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import *
from rb_env import *
from rb_vfx import *
from rb_shotlib import *

def _day_base(shot, sun=3.4):
    sc = new_scene(shot)
    c = coll('Set'); ch = coll('Chars'); fx = coll('FX'); cc = coll('Cam')
    set_world(sc, srgb('#4a86c9'), srgb('#f3d7ab'), 0.80)
    day_lights(c, energy=sun)
    refs = build_forest(c, shot + '_forest', 'day', seed=3, clearing=3.6)
    ren = build_human(ch, REN_CFG)
    sera = build_human(ch, SERA_CFG)
    setup_render(sc, samples=4)
    sc.view_settings.exposure = -0.28
    setup_compositor(sc, bloom=0.42, threshold=1.15)
    return sc, c, ch, fx, cc, ren, sera, refs

def _sera_idle(sera, f0, f1, phase=0.0, amp=1.0):
    arm = sera['arm']
    for f in range(f0, f1 + 1, 8):
        t = (f - f0) / FPS
        pose(arm, 'chest', f, rot=(0.022 * amp * math.sin(t * 1.8 + phase), 0, 0))
        pose(arm, 'spine', f, rot=(0.012 * amp * math.sin(t * 1.2 + phase), 0.03 * amp * math.sin(t * 0.8), 0))
        pose(arm, 'head', f, rot=(0.025 * amp * math.sin(t * 1.5 + 1), 0.06 * amp * math.sin(t * 0.9 + phase), 0.025 * amp * math.sin(t * 1.1)))

def _halo_spin(sera, f0, f1, turns=1.0):
    h = sera.get('halo')
    if h is None:
        return
    keyrot(h, f0, (0, 0, 0)); keyrot(h, f1, (0, turns * 2 * math.pi, 0))

# ------------------------------------------------------------------ S01
def S01():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S01', sun=3.2)
    # Seraphina hidden in this shot
    place(sera, (6.0, 12.0, 0))
    arm = ren['arm']
    # lying on his back, head away from camera, then sitting up and standing
    place(ren, (0.35, -0.75, 0.22), (R(-90), 0, 0), 1)
    place(ren, (0.35, -0.75, 0.22), (R(-90), 0, 0), 26)
    place(ren, (0.35, -0.72, 0.04), (R(-18), 0, 0), 56)
    place(ren, (0.35, -0.72, 0.0), (0, 0, 0), 80)
    place(ren, (0.35, -0.72, 0.0), (0, 0, 0), 90)
    for f, th, sh, ft in [(1, 0.0, 0.0, 0.0), (26, -0.35, 0.45, -0.1), (40, -1.25, 0.9, -0.1), (56, -1.45, 0.35, 0.0), (68, -0.6, 0.7, 0.0), (80, 0.0, 0.0, 0.0), (90, 0.0, 0.0, 0.0)]:
        for s in ('L', 'R'):
            pose(arm, 'thigh.' + s, f, rot=(th, 0, 0))
            pose(arm, 'shin.' + s, f, rot=(sh, 0, 0))
            pose(arm, 'foot.' + s, f, rot=(ft, 0, 0))
            pose(arm, 'upper_arm.' + s, f, rot=(-0.35 if 26 <= f <= 56 else 0.0, 0, -0.10 if s == 'L' else 0.10))
            pose(arm, 'forearm.' + s, f, rot=(-0.9 if 26 <= f <= 56 else -0.15, 0, 0))
    for f, sp, hd in [(1, 0.0, 0.25), (26, 0.25, 0.0), (42, 0.55, -0.25), (56, 0.25, -0.15), (70, 0.05, 0.0), (90, 0.0, 0.0)]:
        pose(arm, 'spine', f, rot=(sp, 0, 0))
        pose(arm, 'chest', f, rot=(sp * 0.5, 0, 0))
        pose(arm, 'head', f, rot=(hd, 0.1, 0))
        pose(arm, 'neck', f, rot=(hd * 0.5, 0, 0))
    idle_pose(ren, 80, 90, phase=0.3)
    blink(ren, [62])
    head_turn(ren, [(80, 0.0, 0.0, 0.0), (90, 0.02, 0.25, 0.03)])
    look_eyes(ren, 80, 0.0, 0.0); look_eyes(ren, 90, 0.015, 0.0)
    cam = add_camera(cc, 'Cam', lens=32)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(1, (5.6, -9.2, 5.2), (0.2, 0.2, 0.8)), (40, (4.4, -7.4, 3.4), (0.25, 0.0, 0.65)), (90, (2.5, -4.9, 1.55), (0.3, -0.6, 0.95))])
    sc.camera = cam
    # a few extra motes near Ren
    sparkles(fx, 'S01_motes', (0.3, -0.4, 0.9), 40, 1, 90, 70, '#fff0c8', 0.028, 1.4, 4, 3.5, 1.6)

# ------------------------------------------------------------------ S02
def S02():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S02', sun=3.5)
    place(sera, (6.0, 12.0, 0))
    place(ren, (0.30, -1.10, 0.0), (0, 0, 0))
    arm = ren['arm']
    idle_pose(ren, 91, 138, phase=0.5)
    talk(ren, 92, 134, 0.95, 2)
    blink(ren, [100, 128])
    head_turn(ren, [(91, 0.0, 0.0, 0.0), (100, 0.05, 0.38, 0.04), (112, 0.02, -0.30, -0.04), (126, -0.02, 0.05, 0.0), (138, 0.0, 0.0, 0.0)])
    look_eyes(ren, 91, 0.0, 0.0); look_eyes(ren, 100, 0.014, 0.002); look_eyes(ren, 112, -0.013, -0.002); look_eyes(ren, 126, 0.0, 0.0)
    # he lifts his hand and looks at it
    for f, ua, fa in [(91, 0.0, -0.15), (98, -0.55, -1.45), (130, -0.55, -1.45), (138, -0.1, -0.3)]:
        pose(arm, 'upper_arm.R', f, rot=(ua, 0.0, 0.22))
        pose(arm, 'forearm.R', f, rot=(fa, -0.25, 0.0))
        pose(arm, 'hand.R', f, rot=(-0.35, 0, 0.25))
    cam = add_camera(cc, 'Cam', lens=55, fstop=2.8)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam.data.dof.focus_object = tgt
    cam_move(rig, tgt, [(91, (0.68, -2.95, 1.86), (0.30, -1.10, 1.72)), (138, (0.44, -2.62, 1.84), (0.30, -1.10, 1.74))])
    sc.camera = cam
    sparkles(fx, 'S02_motes', (0.3, -0.6, 1.5), 26, 91, 138, 40, '#fff3d0', 0.022, 1.0, 6, 3.0, 1.0)

# ------------------------------------------------------------------ S03
def S03():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S03', sun=3.3)
    place(ren, (0.20, -0.35, 0.0), (0, 0, math.pi))         # back to camera, facing +Y
    sarm = sera['arm']
    sx, sy = 0.05, 3.45
    # Seraphina descends in a pillar of light
    place(sera, (sx, sy, -2.8), (0, 0, 0), 139)
    place(sera, (sx, sy, -2.8), (0, 0, 0), 141)
    place(sera, (sx, sy, 0.0), (0, 0, 0), 163)
    place(sera, (sx, sy, 0.0), (0, 0, 0), 198)
    # magic circle + pillar
    circ = magic_circle(fx, 'S03_circle', (sx, sy, 0.04), 2.0, '#ffe3a0', 5.0, runes=24)
    animate_circle(circ, 143, 168, rot=2.4)
    rr = rune_ring(fx, 'S03_vring', (sx, sy, 1.25), 1.15, '#fff0c8', 3.8, 26, rot=(R(90), 0, 0))
    keyscale(rr, 143, 0.02); keyscale(rr, 170, 1.0); keyscale(rr, 198, 1.05)
    keyrot(rr, 143, (R(90), 0, 0)); keyrot(rr, 198, (R(90), 1.6, 0.5))
    pillar_m = grad_mat('S03_pillar', srgb('#fff1c8'), srgb('#fff1c8'), 3.0, 0.22, blend=True)
    pil = cone(fx, 'S03_pillar', (sx, sy, 3.2), 1.15, 0.55, 6.6, pillar_m, segs=20, smooth=True)
    pil.visible_shadow = False
    keyscale(pil, 142, (0.02, 0.02, 1)); keyscale(pil, 158, (1, 1, 1)); keyscale(pil, 176, (1, 1, 1)); keyscale(pil, 198, (0.03, 0.03, 1))
    sparkles(fx, 'S03_spark', (sx, sy, 1.4), 110, 146, 190, 34, '#fff2cc', 0.031, 6, 7, 3.8, 0.9)
    _sera_idle(sera, 165, 198)
    talk(sera, 142, 196, 0.8, 3)
    blink(sera, [176])
    for f, ua, fa in [(160, 0.0, -0.1), (174, -0.75, -0.45), (190, -0.55, -0.55), (198, -0.45, -0.60)]:
        pose(sarm, 'upper_arm.R', f, rot=(ua, 0.0, 0.30))
        pose(sarm, 'forearm.R', f, rot=(fa, 0, 0))
        pose(sarm, 'hand.R', f, rot=(-0.3, 0, 0))
    _halo_spin(sera, 160, 198, 0.6)
    idle_pose(ren, 139, 198, phase=1.2)
    head_turn(ren, [(139, 0.10, 0.0, 0.0), (158, -0.16, 0.0, 0.0), (174, -0.10, 0.05, 0.02), (198, -0.12, 0.0, 0.0)])
    blink(ren, [168])
    cam = add_camera(cc, 'Cam', lens=32)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(139, (1.65, -3.95, 1.30), (0.15, 1.7, 1.25)), (198, (1.10, -3.15, 1.48), (0.10, 2.2, 1.42))])
    sc.camera = cam
    cam_shake(cam, 150, 170, 0.018, 2, 3)

# ------------------------------------------------------------------ S04
def S04():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S04', sun=3.4)
    place(ren, (0.1, 0.2, 0.0), (0, 0, math.pi))
    sx, sy = 0.1, 3.35
    place(sera, (sx, sy, 0.0), (0, 0, 0))
    sarm = sera['arm']
    _sera_idle(sera, 199, 270)
    talk(sera, 200, 268, 1.0, 4)
    blink(sera, [215, 252])
    head_turn(sera, [(199, 0.0, 0.0, 0.0), (212, 0.04, -0.10, 0.03), (240, 0.02, 0.08, -0.03), (270, 0.0, 0.0, 0.0)])
    look_eyes(sera, 199, 0.0, 0.0); look_eyes(sera, 216, 0.006, 0.0); look_eyes(sera, 240, -0.006, 0.0); look_eyes(sera, 268, 0.0, 0.0)
    # right hand rises to her chest, palm open; left arm opens outward
    for f, ua, fa, hz in [(199, 0.0, -0.12, 0.0), (214, -0.55, -1.25, 0.15), (238, -0.42, -1.10, 0.10), (262, -0.62, -1.35, 0.2), (270, -0.55, -1.2, 0.15)]:
        pose(sarm, 'upper_arm.R', f, rot=(ua, 0, 0.25))
        pose(sarm, 'forearm.R', f, rot=(fa, -0.3, 0))
        pose(sarm, 'hand.R', f, rot=(-0.5, 0, hz * 3))
    for f, rz in [(199, 0.08), (222, -0.38), (245, -0.30), (270, -0.36)]:
        pose(sarm, 'upper_arm.L', f, rot=(-0.12, 0, rz))
        pose(sarm, 'forearm.L', f, rot=(-0.35, 0, 0))
    _halo_spin(sera, 199, 270, 0.8)
    circ = magic_circle(fx, 'S04_circle', (sx, sy, 0.04), 1.85, '#ffe3a0', 4.5, runes=24)
    animate_circle(circ, 199, 202, rot=1.8)
    rr = rune_ring(fx, 'S04_vring', (sx, sy, 1.3), 1.05, '#fff0c8', 3.5, 26, rot=(R(90), 0, 0))
    keyrot(rr, 199, (R(90), 0, 0)); keyrot(rr, 270, (R(90), 1.4, 0.4))
    sparkles(fx, 'S04_spark', (sx, sy, 1.5), 70, 199, 260, 40, '#fff2cc', 0.03, 1.3, 8, 3.6, 1.0)
    cam = add_camera(cc, 'Cam', lens=50, fstop=2.4)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam.data.dof.focus_object = tgt
    keys = []
    for i in range(6):
        f = 199 + i * (71 / 5)
        a = -0.44 + i * (0.88 / 5)
        keys.append((f, (sx + 2.55 * math.sin(a), sy - 2.55 * math.cos(a), 1.66), (sx, sy, 1.50)))
    cam_move(rig, tgt, keys)
    sc.camera = cam

# ------------------------------------------------------------------ S05
def S05():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S05', sun=3.4)
    place(ren, (0.0, 0.0, 0.0), (0, 0, 1.95))
    sx, sy = 1.62, 0.62
    place(sera, (sx, sy, 0.0), (0, 0, -1.20))
    sarm = sera['arm']; rarm = ren['arm']
    idle_pose(ren, 271, 356, phase=0.9)
    _sera_idle(sera, 271, 356, phase=0.4)
    talk(sera, 272, 354, 1.0, 5)
    blink(sera, [292, 332]); blink(ren, [286, 340])
    # Seraphina opens both arms toward the world, then toward Ren
    for f, lz, rz, ua in [(271, 0.08, -0.08, 0.0), (290, -0.85, 0.85, -0.25), (318, -0.70, 0.70, -0.20), (340, -0.45, 0.55, -0.35), (356, -0.55, 0.50, -0.30)]:
        pose(sarm, 'upper_arm.L', f, rot=(ua, 0, lz)); pose(sarm, 'upper_arm.R', f, rot=(ua, 0, -rz))
        pose(sarm, 'forearm.L', f, rot=(-0.35, 0, 0)); pose(sarm, 'forearm.R', f, rot=(-0.35, 0, 0))
        pose(sarm, 'hand.L', f, rot=(-0.3, 0, 0)); pose(sarm, 'hand.R', f, rot=(-0.3, 0, 0))
    head_turn(sera, [(271, 0.0, 0.0, 0.0), (288, 0.03, 0.18, 0.02), (316, 0.05, 0.32, 0.04), (340, 0.02, 0.26, 0.0), (356, 0.0, 0.28, 0.02)])
    # Ren looks around the forest, then at her
    head_turn(ren, [(271, 0.0, 0.0, 0.0), (284, -0.05, -0.55, -0.05), (300, 0.02, 0.45, 0.05), (318, 0.0, 0.10, 0.0), (338, 0.0, 0.05, 0.0), (356, 0.02, 0.02, 0.0)])
    look_eyes(ren, 271, 0.0, 0.0); look_eyes(ren, 288, -0.012, 0.0); look_eyes(ren, 304, 0.012, 0.0); look_eyes(ren, 322, 0.0, 0.0)
    _halo_spin(sera, 271, 356, 0.8)
    circ = magic_circle(fx, 'S05_circle', (sx, sy, 0.04), 1.75, '#ffe3a0', 4.5, runes=22)
    animate_circle(circ, 271, 274, rot=1.8)
    rr = rune_ring(fx, 'S05_vring', (sx, sy, 1.3), 1.0, '#fff0c8', 3.5, 24, rot=(R(90), 0, R(-30)))
    keyrot(rr, 271, (R(90), 0, R(-30))); keyrot(rr, 356, (R(90), 1.5, R(-10)))
    sparkles(fx, 'S05_spark', (sx, sy, 1.4), 70, 271, 340, 40, '#fff2cc', 0.03, 1.3, 9, 3.6, 1.0)
    cam = add_camera(cc, 'Cam', lens=34)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(271, (0.25, -4.55, 1.50), (0.78, 0.30, 1.20)), (356, (2.75, -3.95, 1.66), (0.82, 0.34, 1.28))])
    sc.camera = cam

# ------------------------------------------------------------------ S06
def S06():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S06', sun=3.3)
    place(ren, (0.35, -1.05, 0.0), (0, 0, 0.06))
    place(sera, (2.0, -0.45, 0.0), (0, 0, -0.28))
    sarm = sera['arm']; rarm = ren['arm']
    idle_pose(ren, 357, 441, phase=1.1)
    _sera_idle(sera, 357, 441, phase=0.2)
    talk(sera, 358, 440, 1.0, 6)
    blink(sera, [378, 420]); blink(ren, [372, 405, 436])
    # Seraphina presents the status window with her left hand
    for f, ua, fa in [(357, 0.0, -0.12), (374, -1.05, -0.30), (410, -1.15, -0.42), (426, -0.55, -0.75), (441, -0.45, -0.85)]:
        pose(sarm, 'upper_arm.L', f, rot=(ua, 0, -0.28))
        pose(sarm, 'forearm.L', f, rot=(fa, 0, -0.1))
        pose(sarm, 'hand.L', f, rot=(-0.25, 0, -0.2))
    pose(sarm, 'upper_arm.R', 357, rot=(-0.05, 0, 0.25)); pose(sarm, 'forearm.R', 357, rot=(-0.55, 0, 0))
    pose(sarm, 'upper_arm.R', 441, rot=(-0.05, 0, 0.25)); pose(sarm, 'forearm.R', 441, rot=(-0.55, 0, 0))
    # Ren turns his head toward the window
    head_turn(ren, [(357, 0.0, 0.0, 0.0), (368, -0.05, 0.55, -0.04), (392, -0.02, 0.42, -0.02), (416, 0.04, 0.52, 0.03), (441, 0.0, 0.45, 0.0)])
    look_eyes(ren, 357, 0.0, 0.0); look_eyes(ren, 370, 0.02, 0.004); look_eyes(ren, 400, 0.02, -0.004); look_eyes(ren, 430, 0.02, 0.004)
    head_turn(sera, [(357, 0.0, 0.0, 0.0), (380, 0.02, 0.30, 0.03), (412, 0.0, 0.18, 0.0), (441, 0.02, 0.24, 0.02)])
    _halo_spin(sera, 357, 441, 0.8)
    win = status_window(fx, 'S06_status', (-1.05, 0.62, 1.62), rot=(R(90), 0, 0))
    reveal_status(win, 360, step=7)
    sparkles(fx, 'S06_winspark', (-1.05, 0.45, 1.62), 60, 362, 420, 40, '#bfe3ff', 0.026, 1.0, 11, 4.0, 1.15)
    circ = magic_circle(fx, 'S06_circle', (2.0, -0.45, 0.04), 1.45, '#ffe3a0', 4.0, runes=20)
    animate_circle(circ, 357, 360, rot=1.6)
    cam = add_camera(cc, 'Cam', lens=38)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(357, (0.10, -5.15, 1.62), (-0.25, 0.3, 1.55)), (441, (-0.25, -4.05, 1.62), (-0.38, 0.3, 1.58))])
    sc.camera = cam

# ------------------------------------------------------------------ S07
def S07():
    sc, c, ch, fx, cc, ren, sera, refs = _day_base('S07', sun=3.2)
    place(ren, (0.10, -0.95, 0.0), (0, 0, 0.0))
    place(sera, (2.0, -0.30, 0.0), (0, 0, -0.28))
    sarm = sera['arm']; rarm = ren['arm']
    idle_pose(ren, 442, 496, phase=1.4)
    _sera_idle(sera, 442, 496)
    pose(sarm, 'upper_arm.R', 442, rot=(-0.05, 0, 0.25)); pose(sarm, 'forearm.R', 442, rot=(-0.55, 0, 0))
    talk(ren, 443, 494, 1.05, 7)
    blink(ren, [449, 484])
    head_turn(ren, [(442, 0.0, 0.0, 0.0), (452, -0.07, 0.10, 0.03), (470, -0.04, -0.06, 0.09), (486, 0.03, 0.02, -0.04), (496, 0.0, 0.05, 0.0)])
    look_eyes(ren, 442, 0.0, 0.0); look_eyes(ren, 455, 0.006, 0.006); look_eyes(ren, 478, -0.006, 0.002); look_eyes(ren, 494, 0.0, 0.004)
    brow_raise(ren, 442, 0.0); brow_raise(ren, 454, 0.018); brow_raise(ren, 476, 0.004); brow_raise(ren, 496, 0.010)
    # hand to chin, thinking
    for f, ua, fa in [(442, 0.0, -0.15), (450, -0.62, -1.75), (480, -0.58, -1.70), (496, -0.50, -1.55)]:
        pose(rarm, 'upper_arm.R', f, rot=(ua, 0.0, 0.36))
        pose(rarm, 'forearm.R', f, rot=(fa, -0.45, 0.0))
        pose(rarm, 'hand.R', f, rot=(-0.4, 0, 0.2))
    win = status_window(fx, 'S07_status', (-1.55, 0.62, 1.62), rot=(R(90), 0, 0))
    win['root'].scale = (1, 1, 1)
    circ = magic_circle(fx, 'S07_circle', (2.0, -0.30, 0.04), 1.45, '#ffe3a0', 4.0, runes=20)
    animate_circle(circ, 442, 445, rot=1.2)
    cam = add_camera(cc, 'Cam', lens=58, fstop=2.0)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam.data.dof.focus_object = tgt
    cam_move(rig, tgt, [(442, (0.52, -2.72, 1.82), (0.10, -0.95, 1.775)), (496, (0.40, -2.38, 1.80), (0.10, -0.95, 1.78))])
    sc.camera = cam
    cam_shake(cam, 491, 495, 0.01, 1, 5)
