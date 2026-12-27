"""REBORN EP01 ULTIMATE - shot helpers and timeline."""
import bpy, math, random
from mathutils import Vector
from rb_lib import *
from rb_chars import R

SHOTS = [
    ('S01', 1, 90), ('S02', 91, 138), ('S03', 139, 198), ('S04', 199, 270),
    ('S05', 271, 356), ('S06', 357, 441), ('S07', 442, 496), ('S08', 497, 574),
    ('S09', 575, 634), ('S10', 635, 694), ('S11', 695, 765), ('S12', 766, 813),
    ('S13', 814, 853), ('S14', 854, 938), ('S15', 939, 994), ('S16', 995, 1020),
]
RANGES = {s: (a, b) for s, a, b in SHOTS}

SRT = [
    (1, 1858, 3728, 'Ren: Where... am I?'),
    (2, 3788, 5645, 'Ren: This is not my world.'),
    (3, 5875, 8228, 'Seraphina: Do not be afraid, Ren Takahashi.'),
    (4, 8308, 11228, 'Seraphina: I am Seraphina, Guardian of Rebirth.'),
    (5, 11258, 14812, 'Seraphina: You have entered another world. This is Elarion.'),
    (6, 14892, 18395, 'Seraphina: This is your status. Your unique skill is Evolution.'),
    (7, 18475, 20603, 'Ren: Evolution? What does that do?'),
    (8, 22750, 23903, 'Ren: What is that?!'),
    (9, 26475, 28728, 'System: Skill unlocked: Barrier.'),
    (10, 28958, 31312, 'System: Skill unlocked: Mana Sense.'),
    (11, 31942, 33213, 'Hooded: Let him evolve.'),
    (12, 35580, 39103, 'Seraphina: Travel to Astoria. The kingdom that fears magic.'),
    (13, 39283, 41410, "Ren: Astoria... I'm coming."),
]

def new_scene(shot):
    sc = bpy.data.scenes.new(shot)
    bpy.context.window.scene = sc
    a, b = RANGES[shot]
    sc.frame_start = a
    sc.frame_end = b
    sc.frame_set(a)
    return sc

def cam_move(rig, tgt, keys, interp='BEZIER'):
    """keys: [(frame, (x,y,z), (tx,ty,tz)), ...]"""
    for f, loc, target in keys:
        rig.location = loc; rig.keyframe_insert('location', frame=f)
        tgt.location = target; tgt.keyframe_insert('location', frame=f)
    for o in (rig, tgt):
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp
                    kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'

def cam_shake(cam, f0, f1, amp=0.03, step=2, seed=1):
    random.seed(seed)
    key(cam, 'location', f0 - 1, (0, 0, 0))
    for f in range(f0, f1 + 1, step):
        k = 1.0 - (f - f0) / max(1.0, (f1 - f0))
        key(cam, 'location', f, (random.uniform(-amp, amp) * (0.35 + k), random.uniform(-amp, amp) * (0.35 + k), random.uniform(-amp, amp) * (0.35 + k)))
    key(cam, 'location', f1 + 1, (0, 0, 0))

def day_lights(c, energy=3.4, fill=0.9, color='#fff0d6', fill_color='#9db8e8', rim=1.2):
    s = add_sun(c, (6, -8, 12), (52, 0, -38), energy, srgb(color), angle=2.5, name='SunKey')
    f = add_sun(c, (-6, -6, 8), (62, 0, 60), fill, srgb(fill_color), angle=25, shadow=False, name='SunFill')
    r = add_sun(c, (-4, 9, 7), (-58, 0, 200), rim, srgb('#ffe2b0'), angle=6, shadow=False, name='SunRim')
    return s, f, r

def night_lights(c, moon=1.0, fill=0.30, rim=1.4):
    s = add_sun(c, (-7, 6, 11), (-48, 0, -140), moon, srgb('#8fb2ff'), angle=3.0, name='MoonKey')
    f = add_sun(c, (6, -7, 6), (58, 0, 28), fill, srgb('#4f6fae'), angle=30, shadow=False, name='MoonFill')
    r = add_sun(c, (5, 9, 6), (-62, 0, 150), rim, srgb('#bcd4ff'), angle=5, shadow=False, name='MoonRim')
    return s, f, r

def place(info, loc, rot=(0, 0, 0), frame=None):
    arm = info['arm']
    arm.location = loc
    arm.rotation_euler = rot
    if frame is not None:
        arm.keyframe_insert('location', frame=frame)
        arm.keyframe_insert('rotation_euler', frame=frame)

def hold_anim(arm, bones, f0, f1, step=6, keys=None):
    """Keep specified bones at constant values across [f0,f1] so edits elsewhere do not leak."""
    for f in (f0, f1):
        for b, v in (keys or {}).items():
            pose(arm, b, f, rot=v)
