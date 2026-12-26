# 3D and VFX Proof of Concept (2026-12-26)

Status: rendered and ready for owner + ChatGPT review. Not approved. Episode production stays on hold until this is reviewed.

## What is here

| File | What it is |
| --- | --- |
| TECHNICAL_REPORT.md | Feasibility, engines, what is procedural / simulated / composited, render times, hardware needs, strategy update |
| NODE_SETUPS.md | Geometry Nodes and shader node setups used |
| src/build_forest.py | Script that builds and renders the procedural forest |
| src/build_fire_spell.py | Script that builds and renders the fire spell animation and stills |
| stills/ | Preview images (small JPEG). Full-resolution PNG stills exist in the FreeBuff workspace |
| fire_spell_preview.mp4 | Short preview video (if present). Full 480x270 24 fps clip exists in the FreeBuff workspace |

## How to rebuild on any Blender 4.2 machine

1. Install Blender 4.2 LTS (with its Python).
2. Run `blender -b -P src/build_forest.py -- --samples 128 --res 1920x1080 --blend out/forest.blend --still out/forest.png`
3. Run `blender -b -P src/build_fire_spell.py -- --blend out/fire_spell.blend --still 66 --res 1920x1080 --samples 128`
4. For the animation: `blender -b -P src/build_fire_spell.py -- --frames 1 108 --res 1920x1080 --samples 128 --outdir out/frames`
5. Encode with FFmpeg.

On the FreeBuff cloud workspace the scripts ran through `bpy` (Blender as a Python module) with Cycles CPU.

## Honest gaps

- Fire and smoke use shader-driven geometry and volumes, not a fluid simulation.
- Heat distortion and wind motion were not implemented.
- Caster is a primitive placeholder.
- Big binaries (.blend, full-res renders, video) could not be uploaded through this chat's GitHub file limit; rerun the scripts to produce them exactly.
