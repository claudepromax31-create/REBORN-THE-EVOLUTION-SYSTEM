"""REBORN EP01 ULTIMATE - frame renderer.
usage: blender -b <shot>.blend -P rb_render.py -- <SHOT> <out_dir> [frames: all | 1-90 | 45,60,75]
Renders JPEG frames f_0001.jpg ... (global frame numbers) with resume support.
"""
import bpy, sys, os, time

args = sys.argv[sys.argv.index('--') + 1:]
shot = args[0]
outdir = os.path.abspath(args[1])
spec = args[2] if len(args) > 2 else 'all'
os.makedirs(outdir, exist_ok=True)
sc = bpy.data.scenes[shot]
bpy.context.window.scene = sc
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 95
sc.render.image_settings.color_mode = 'RGB'
if spec == 'all':
    frames = list(range(sc.frame_start, sc.frame_end + 1))
elif '-' in spec:
    a, b = spec.split('-'); frames = list(range(int(a), int(b) + 1))
else:
    frames = [int(x) for x in spec.split(',')]
print(f'RENDER START {shot} frames={len(frames)} engine={sc.render.engine} {sc.render.resolution_x}x{sc.render.resolution_y} samples={sc.eevee.taa_render_samples}', flush=True)
done = 0
for f in frames:
    path = os.path.join(outdir, f'f_{f:04d}.jpg')
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    if False:
        continue
    sc.frame_set(f)
    sc.render.filepath = path[:-4]
    t = time.time()
    bpy.ops.render.render(write_still=True)
    done += 1
    print(f'RENDERED {shot} {f} {time.time()-t:.2f}s size={os.path.getsize(path) if os.path.exists(path) else 0}', flush=True)
print(f'RENDER DONE {shot} rendered={done}', flush=True)
