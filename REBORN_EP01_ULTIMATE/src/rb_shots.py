"""REBORN EP01 ULTIMATE - shot dispatcher."""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rb_lib
from rb_lib import reset_scene
from rb_shotlib import SHOTS, RANGES
from rb_shots_day import S01, S02, S03, S04, S05, S06, S07
from rb_shots_night import S08, S09, S10, S11, S12, S13
from rb_shots_dawn import S14, S15, S16

BUILDERS = {
    'S01': S01, 'S02': S02, 'S03': S03, 'S04': S04, 'S05': S05, 'S06': S06, 'S07': S07,
    'S08': S08, 'S09': S09, 'S10': S10, 'S11': S11, 'S12': S12, 'S13': S13,
    'S14': S14, 'S15': S15, 'S16': S16,
}

def build_one(shot, fresh=True):
    if fresh:
        reset_scene()
    t = time.time()
    BUILDERS[shot]()
    sc = bpy.data.scenes[shot] if shot in bpy.data.scenes else bpy.context.scene
    bpy.context.window.scene = sc
    print(f'BUILT {shot} frames {sc.frame_start}-{sc.frame_end} objects={len(sc.objects)} in {time.time()-t:.1f}s')
    return sc

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if not args:
        print('usage: rb_shots.py S01 [out.blend] | ALL out.blend'); sys.exit(1)
    if args[0] == 'ALL':
        reset_scene()
        for s, _, _ in SHOTS:
            build_one(s, fresh=False)
        # keep only the shot scenes (drop the default empty 'Scene')
        for scn in list(bpy.data.scenes):
            if scn.name == 'Scene' and len(bpy.data.scenes) > 1:
                bpy.data.scenes.remove(scn)
        bpy.context.window.scene = bpy.data.scenes['S01']
        out = args[1] if len(args) > 1 else 'master.blend'
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
        print('SAVED', out, len(bpy.data.scenes), 'scenes')
    else:
        shot = args[0]
        build_one(shot, fresh=True)
        out = args[1] if len(args) > 1 else os.path.abspath(f'shot_{shot}.blend')
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
        print('SAVED', out)
