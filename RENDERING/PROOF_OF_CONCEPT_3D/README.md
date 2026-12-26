# 3D and VFX Proof of Concept (2026-12-26)

Status: rendered and ready for owner + ChatGPT review. Not approved. Episode production stays on hold until this is reviewed.

## What is committed here

| File | What it is |
| --- | --- |
| TECHNICAL_REPORT.md | Feasibility, engines, what is procedural / simulated / composited, render times, hardware needs, strategy update |
| NODE_SETUPS.md | Geometry Nodes and shader node setups used |
| src/build_forest.py | Script that builds and renders the procedural forest |
| src/build_fire_spell.py | Script that builds and renders the fire spell animation and stills |
| renders/fire_spell_demo_480x270_24fps.mp4 | Rendered fire spell animation (108 frames, 4.5 s, 325 KB) |

## Rendered outputs

Committed here:

- renders/fire_spell_demo_480x270_24fps.mp4 (108 frames, 4.5 s, 325 KB)

The other render files exist in the FreeBuff workspace and are too large for this chat's GitHub upload:

- out/forest.blend (4.8 MB), out/fire_spell.blend (3.2 MB)
- out/forest_still_1280x720_48spp.png
- out/fire_spell_hover_still_960x540_48spp.png
- out/anim_frames/f_0001.png ... f_0108.png

Both scripts use fixed random seeds, so running them rebuilds the same scenes, stills, frames and .blend files.

## How to rebuild on any Blender 4.2 machine

1. Install Blender 4.2 LTS.
2. `blender -b -P src/build_forest.py -- --samples 128 --res 1920x1080 --blend out/forest.blend --still out/forest.png`
3. `blender -b -P src/build_fire_spell.py -- --blend out/fire_spell.blend --still 66 --res 1920x1080 --samples 128`
4. Animation: `blender -b -P src/build_fire_spell.py -- --frames 1 108 --res 1920x1080 --samples 128 --outdir out/frames`
5. Encode with FFmpeg.

On the FreeBuff cloud workspace the scripts ran through `bpy` (Blender as a Python module) with Cycles CPU. See TECHNICAL_REPORT.md section 2 for the exact install steps.

## Honest gaps

- Fire and smoke use shader-driven geometry and volumes, not a fluid simulation.
- Heat distortion and wind motion were not implemented.
- Caster is a primitive placeholder.
