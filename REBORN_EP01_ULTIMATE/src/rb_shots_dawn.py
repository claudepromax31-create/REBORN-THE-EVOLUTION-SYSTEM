"""REBORN EP01 ULTIMATE - shots S14-S16 (dawn over Astoria, title card)."""
import bpy, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import *
from rb_env import *
from rb_env import _tree_meshes
from rb_vfx import *
from rb_shotlib import *

def _dawn_kingdom(sc, tag, cy=38, hill_top=6.9, fg=True):
    c = coll('Set'); ch = coll('Chars'); fx = coll('FX'); cc = coll('Cam')
    pal = PAL['dawn']
    set_world(sc, srgb('#5882bd'), srgb('#f9b56b'), 0.95)
    add_sun(c, (0, 40, 10), (-76, 0, 22), 2.9, srgb('#ffb070'), angle=4.0, name='DawnKey')
    add_sun(c, (6, -8, 10), (56, 0, -32), 1.15, srgb('#ffd9b8'), angle=28, shadow=False, name='DawnFill')
    add_sun(c, (-5, -9, 6), (70, 0, 150), 0.55, srgb('#8fb0e8'), angle=20, shadow=False, name='DawnRim')
    # far ground
    g = build_ground(c, pal, tag, size=150, sub=40, clearing_r=0.1, hill=0.30, seed=7)
    # sun disc at the horizon
    sky_glow(fx, tag + '_sun', (-13, 96, 8.5), 6.5, '#ffd08a', 5.0)
    refs = build_kingdom(c, tag + '_king', 'dawn', cx=0, cy=cy, hill_top=hill_top, seed=5)
    if fg:
        build_foreground_hill(c, tag + '_fg', pal, x=0, y=0.5, rx=13, ry=8.5, h=2.5, seed=4)
        scatter_grass(c, tag + '_grass', pal, g, count=650, radius=15.0, h=0.30, seed=3, clearing=0.1, hill=0.30)
        tm = _tree_meshes(c, tag + '_tree', pal['leaf'], pal['trunk'])
        random.seed(14)
        for i, (x, y, z, s, k) in enumerate([(-13.5, 1.2, 0.0, 1.05, 'broad'), (13.8, 1.0, 0.0, 1.10, 'broad'), (-15.5, 6.0, 0.1, 1.10, 'pine'),
                                              (15.8, 5.6, 0.1, 1.15, 'pine')]):
            place_tree(c, f'{tag}_ft{i}', x, y, z, s, k, tm)
    # motes
    add_particles(fx, tag + '_motes', (0, 8, 4.0), 130, 1, 400, 260, 0.030, emat(tag + '_motem', srgb('#fff0c8'), 2.4),
                  vel=(0.02, 0.0, 0.10), spread=0.10, area=13.0, gravity=0.0, brownian=0.15, seed=4)
    setup_render(sc, samples=4)
    setup_compositor(sc, bloom=0.42, threshold=1.05, saturation=1.06)
    return c, ch, fx, cc, pal, refs

# ------------------------------------------------------------------ S14
def S14():
    sc = new_scene('S14')
    c, ch, fx, cc, pal, refs = _dawn_kingdom(sc, 'S14', cy=38, hill_top=6.9)
    ren = build_human(ch, REN_CFG)
    sera = build_human(ch, SERA_CFG)
    zr = 0.66
    place(ren, (-0.62, -0.25, zr), (0, 0, math.pi - 0.10))
    place(sera, (0.48, -0.10, zr), (0, 0, math.pi - 0.16))
    arm = ren['arm']; sarm = sera['arm']
    idle_pose(ren, 854, 938, phase=0.4)
    for f in range(854, 939, 8):
        t = (f - 854) / FPS
        pose(sarm, 'chest', f, rot=(0.02 * math.sin(t * 1.8), 0, 0))
        pose(sarm, 'spine', f, rot=(0.012 * math.sin(t * 1.2), 0.025 * math.sin(t * 0.8), 0))
        pose(sarm, 'head', f, rot=(0.02 * math.sin(t * 1.5), 0.05 * math.sin(t * 0.9), 0))
        pose(sarm, 'upper_arm.R', f, rot=(0.03 * math.sin(t * 1.6), 0, 0.14))
        pose(sarm, 'forearm.R', f, rot=(-0.35, 0, 0))
    talk(sera, 855, 937, 1.0, 12)
    blink(sera, [878, 912]); blink(ren, [870, 910, 932])
    # Seraphina lifts her left arm and points toward Astoria
    for f, ua, fa, rz in [(854, -0.25, -0.45, 0.05), (872, -1.15, -0.18, -0.18), (900, -1.25, -0.10, -0.22), (922, -1.05, -0.25, -0.12), (938, -0.70, -0.55, -0.05)]:
        pose(sarm, 'upper_arm.L', f, rot=(ua, 0.0, rz))
        pose(sarm, 'forearm.L', f, rot=(fa, 0, 0))
        pose(sarm, 'hand.L', f, rot=(-0.25, 0, 0))
    head_turn(sera, [(854, 0.0, 0.0, 0.0), (878, -0.04, 0.10, 0.03), (910, 0.02, -0.06, -0.02), (938, 0.0, 0.0, 0.0)])
    head_turn(ren, [(854, -0.10, 0.0, 0.0), (880, -0.16, 0.08, 0.0), (908, -0.14, -0.04, 0.0), (938, -0.12, 0.0, 0.0)])
    look_eyes(ren, 854, 0.0, 0.006); look_eyes(ren, 900, 0.01, 0.006)
    hr = sera.get('halo')
    if hr:
        keyrot(hr, 854, (0, 0, 0)); keyrot(hr, 938, (0, 2.4, 0))
    circ = magic_circle(fx, 'S14_circle', (0.48, -0.10, zr + 0.06), 1.35, '#ffe3a0', 4.0, runes=20)
    animate_circle(circ, 854, 856, rot=1.8)
    rr = rune_ring(fx, 'S14_vring', (0.48, -0.10, zr + 1.3), 0.95, '#fff0c8', 7.0, 22, rot=(R(90), 0, 0))
    keyrot(rr, 854, (R(90), 0, 0)); keyrot(rr, 938, (R(90), 1.6, 0.5))
    sparkles(fx, 'S14_spark', (0.48, -0.10, zr + 1.4), 60, 856, 920, 42, '#fff2cc', 0.03, 1.4, 15, 3.6, 1.0)
    cam = add_camera(cc, 'Cam', lens=24)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(854, (1.45, -5.35, 2.45), (0.15, 13.0, 4.6)), (896, (1.15, -4.95, 3.35), (0.10, 16.0, 5.6)), (938, (0.85, -4.55, 4.25), (0.10, 18.5, 6.4))])
    sc.camera = cam

# ------------------------------------------------------------------ S15
def S15():
    sc = new_scene('S15')
    tag = 'S15'
    c = coll('Set'); ch = coll('Chars'); fx = coll('FX'); cc = coll('Cam')
    set_world(sc, srgb('#5a86c2'), srgb('#f9b56b'), 0.85)
    add_sun(c, (0, 40, 10), (-74, 0, 30), 2.9, srgb('#ffb070'), angle=4.0, name='DawnKey')
    add_sun(c, (6, -8, 10), (56, 0, -32), 1.25, srgb('#ffd9b8'), angle=28, shadow=False, name='DawnFill')
    add_sun(c, (-6, 8, 6), (-62, 0, 200), 1.2, srgb('#ffcf9a'), angle=6, shadow=False, name='DawnRim')
    refs = build_forest(c, tag + '_forest', 'dawn', seed=6, clearing=3.6, n_trees=15, grass=700, motes=90, shafts=True, fog=True)
    ren = build_human(ch, REN_CFG)
    sera = build_human(ch, SERA_CFG)
    place(ren, (-0.38, 0.85, 0.0), (0, 0, -0.36))
    place(sera, (1.25, 1.45, 0.0), (0, 0, math.pi - 0.35))
    rarm = ren['arm']; sarm = sera['arm']
    for f in range(939, 995, 8):
        t = (f - 939) / FPS
        pose(sarm, 'chest', f, rot=(0.02 * math.sin(t * 1.8), 0, 0))
        pose(sarm, 'head', f, rot=(0.02 * math.sin(t * 1.5), 0.05 * math.sin(t * 0.9), 0))
    idle_pose(ren, 939, 994, phase=0.7)
    talk(ren, 943, 992, 1.05, 13)
    blink(ren, [948, 978])
    head_turn(ren, [(939, 0.02, 0.34, 0.03), (952, 0.0, 0.0, 0.0), (966, -0.07, -0.04, 0.12), (980, -0.03, 0.03, -0.04), (994, 0.0, 0.02, 0.0)])
    look_eyes(ren, 939, 0.0, 0.0); look_eyes(ren, 956, 0.0, 0.004); look_eyes(ren, 980, 0.0, 0.006); look_eyes(ren, 994, 0.0, 0.006)
    brow_raise(ren, 939, 0.0); brow_raise(ren, 946, -0.010); brow_raise(ren, 960, -0.006); brow_raise(ren, 994, -0.008)
    for f, ua, fa in [(939, 0.0, -0.15), (950, -0.38, -1.25), (966, -0.42, -1.42), (994, -0.36, -1.30)]:
        pose(rarm, 'upper_arm.R', f, rot=(ua, 0, 0.22))
        pose(rarm, 'forearm.R', f, rot=(fa, -0.25, 0.0))
        pose(rarm, 'hand.R', f, rot=(-0.2, 0, 0.0))
    for fb, close in [('f_index.R', 1.05), ('f_mid.R', 1.10), ('f_ring.R', 1.05)]:
        pose(rarm, fb, 946, rot=(0.0, 0, 0)); pose(rarm, fb, 958, rot=(close, 0, 0)); pose(rarm, fb, 994, rot=(close, 0, 0))
    pose(rarm, 'thumb.R', 946, rot=(0.0, 0, 0)); pose(rarm, 'thumb.R', 958, rot=(0.55, 0, -0.35)); pose(rarm, 'thumb.R', 994, rot=(0.55, 0, -0.35))
    hr = sera.get('halo')
    if hr:
        keyrot(hr, 939, (0, 0, 0)); keyrot(hr, 994, (0, 1.2, 0))
    circ = magic_circle(fx, 'S15_circle', (1.25, 1.45, 0.04), 1.35, '#ffe3a0', 4.0, runes=20)
    animate_circle(circ, 939, 941, rot=1.4)
    add_particles(fx, tag + '_spark', (-0.5, 0.5, 1.5), 34, 950, 985, 30, 0.024, emat(tag + '_sparkm', srgb('#ffe6b0'), 3.0),
                  vel=(0, 0, 0.25), spread=0.25, area=0.35, gravity=0.0, brownian=0.35, seed=7)
    setup_render(sc, samples=4)
    sc.view_settings.exposure = -0.25
    setup_compositor(sc, bloom=0.42, threshold=1.05, saturation=1.06)
    cam = add_camera(cc, 'Cam', lens=52, fstop=2.8)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam.data.dof.focus_object = tgt
    cam_move(rig, tgt, [(939, (0.46, -2.25, 1.82), (-0.33, 0.85, 1.74)), (994, (0.34, -1.95, 1.82), (-0.33, 0.85, 1.76))])
    sc.camera = cam
    cam_shake(cam, 989, 994, 0.008, 1, 15)

# ------------------------------------------------------------------ S16
def S16():
    sc = new_scene('S16')
    c, ch, fx, cc, pal, refs = _dawn_kingdom(sc, 'S16', cy=38, hill_top=7.4, fg=True)
    # title card floats in front of the castle
    card = title_card(fx, 'S16_title', (0.0, 21.5, 11.2), 'NEXT EPISODE:', 'THE KINGDOM THAT FEARS MAGIC', rot=(R(90), 0, 0),
                      width=14.0, small_size=0.74, big_size=1.26)
    card['foot'].location = (0, -1.70, 0.008)
    card['foot'].data.materials.clear()
    card['foot'].data.materials.append(emat('S16_foot', srgb('#ffe9c8'), 1.6))
    animate_title(card, 996, 1006)
    # title glow backdrop strip
    cam = add_camera(cc, 'Cam', lens=28)
    rig, tgt = cam_rig(cc, 'Cam', cam)
    cam_move(rig, tgt, [(995, (1.25, -7.20, 2.90), (0.0, 26.0, 7.6)), (1020, (1.05, -8.30, 3.40), (0.0, 26.0, 7.6))])
    sc.camera = cam
