# Procedural 3D and VFX Proof of Concept - Technical Report

Date: 2026-12-26. Author: FreeBuff (Production Agent). Status: proof of concept for review. Not an episode render.

## 1. Summary

Blender 4.2.0 was installed in the FreeBuff cloud workspace and ran headless. Two scenes were built by Python scripts and rendered with Cycles on the CPU:

1. A procedural fantasy forest (terrain, trees, rocks, grass, mist, fireflies, golden-hour lighting, 24 mm camera with depth of field).
2. An animated fire spell: a real magic circle made of geometry, gathering energy particles, a forming fireball with animated noise flames and embers, a launch, and an impact explosion with sparks, debris, smoke, a shock ring and real scene illumination.

What this proves: a genuine 3D and VFX pipeline runs in this cloud workspace.

What it does not prove: final episode quality. The trees are low-poly, the caster is a placeholder built from primitives, and the fire uses shader-driven geometry instead of a fluid simulation. See section 7.

## 2. Feasibility investigation

### 2.1 Blender installation in the cloud workspace

The workspace has Python 3.11, Node.js 24, ImageMagick and git. It has no apt install rights that persist, no pip at first, and no GPU.

Steps that worked:
1. Bootstrap pip with `get-pip.py --user --break-system-packages` into the home folder.
2. `pip install --user --break-system-packages bpy==4.2.0 numpy pillow` installs Blender as a Python module (bpy wheel, about 300 MB).
3. The bpy module needed system libraries that were missing. Debian 12 package files were downloaded and extracted into the home folder, not installed system-wide: libgl1, libglvnd0, libglx0, libxfixes3, libxi6, libxxf86vm1, libxkbcommon0.
4. Run with `LD_LIBRARY_PATH=$HOME/blender_libs/root/usr/lib/x86_64-linux-gnu python3 script.py`.

Result: `import bpy` works and Cycles renders on the CPU. The bpy wheel gives the full Blender API, node editors and render engines. It does not give the Blender desktop app, but the scripts can save .blend files that open in the normal Blender 4.2 app on any computer.

FFmpeg: installed as a static binary through `npm i ffmpeg-static` (FFmpeg 7.0.2). It encodes PNG frames to H.264 MP4.

### 2.2 Render engines checked

| Engine | Status in this workspace | Notes |
| --- | --- | --- |
| Cycles (CPU) | WORKS | Path tracer. Volumes, emission, transparency, depth of field, adaptive sampling, OpenImageDenoise all work. |
| Cycles (GPU / OptiX / CUDA / HIP) | NOT AVAILABLE | No GPU device present. |
| EEVEE Next | FAILS headless | Needs a GL/EGL context and display. Could not start (missing libEGL and no display). |
| Workbench | Not usable headless in the same way | Viewer-style engine, not needed. |

Hardware seen by Blender: 2 CPU threads, 7 GB RAM, no GPU.

### 2.3 Geometry Nodes

Geometry Nodes work in bpy 4.2 and are used in the forest scene. See `NODE_SETUPS.md` for the node lists.

- `GN_ForestScatter`: Distribute Points on Faces, Delete Geometry with a Math/Compare/Boolean mask (keeps trees off the path corridor and away from the camera), Instance on Points with Collection Info (3 tree variants, 2 rocks, grass tuft, bush), Random Value for scale and rotation, Join Geometry with the terrain.
- `GN_GroundCover`: separate terrain copy, denser random grass instances only.
- `GN_Fireflies`: instanced small emissive spheres inside a box volume.

Procedural meshes generated in Python with bmesh and mathutils noise: terrain shape (valley + path + Perlin detail), a Displace modifier with a procedural Clouds texture for fine ground detail, 4 tree layouts with tapered tube branches and low-poly leaf clusters, rocks, grass blades and bushes.

### 2.4 Particle systems, shaders, volumetrics, compositing

- Shader node effects: Noise Texture (4D, animated via the W input) drives fire colour ramps, flame shell transparency masks, smoke density masks and bark/leaf/rock/ground surface detail. All keyframes are on shader inputs or object transforms.
- Particle-style motion was built with keyframed geometry, not Blender's particle system solver: 44 gathering particles, 34 orbiting embers, 84 sparks, 10 debris chunks. Every path is computed in Python and stored as keyframes, so it is deterministic and renders without a bake. This is procedural animation, not a physics simulation.
- Volumetrics: Principled Volume with noise-driven density for the forest mist, the fireball smoke and the explosion smoke. Cycles transports light through these volumes, so the explosion light really illuminates the smoke and the ground.
- Compositing: only bloom and fades, added in FFmpeg (blurred copy blended in screen mode). Heat distortion was NOT implemented in this pass. See section 7.

## 3. Scene A - procedural forest

Script: `src/build_forest.py`. Deliverables: `out/forest.blend` (workspace), `out/forest_still_1280x720_48spp.png`.

Contents: displaced terrain grid (140 x 140), 3 tree variants generated procedurally, hero trees placed for composition, rocks, grass via Geometry Nodes, procedural materials (moss/earth ground with bump, bark, leaves with subsurface, rock), Nishita sky at 13 degrees sun elevation, warm sun key at 6.0 with tree-cast shadows, cool area fill, warm bounce area light, 70 m mist volume, firefly instancing, 24 mm camera at 1.55 m height with f/2.8 depth of field for anime-style framing.

Render: 1280 x 720, 48 samples, adaptive, OIDN denoise, AgX view transform, 2 threads. Time: 148.2 s on CPU.

## 4. Scene B - fire spell VFX

Script: `src/build_fire_spell.py`. Deliverables: `out/fire_spell.blend` (workspace), `out/fire_spell_hover_still_960x540_48spp.png`, `out/fire_spell_demo_480x270_24fps.mp4`, frames in `out/anim_frames/`.

Timeline at 24 fps, 108 frames (4.5 s):

| Frames | Beat | Real 3D content |
| --- | --- | --- |
| 1-10 | Magic circle forms | 3 torus rings, 24 rune blocks, hexagram bars, ground glow disc. Emissive materials with keyframed strength, root scale-up, rune and star rotation. Real pink point light. |
| 12-60 | Energy particles gather | 44 emissive spheres on keyframed spiral paths toward the staff crystal, scale in and out. |
| 46-74 | Fireball forms and hovers | Emissive noise core sphere, 3 displaced flame shells with noise-masked transparency, 34 orbiting embers, smoke volume, flickering point light. |
| 75-90 | Launch | Fireball root follows an arc to the target rock. Shells stretch along the path. Light follows. |
| 90-108 | Impact | Expanding flash sphere, shock-ring torus, 84 ballistic sparks, 10 debris chunks, expanding smoke volume with emissive glow, explosion point light up to 12,000 W lighting the forest for real. |

Caster: placeholder mage built from primitives in Ereya's approved colours (pink hair, rose-white robe) holding a staff with a glowing crystal. It is a stand-in, not an approved character model.

Render: animation at 480 x 270, 12 samples + OIDN, 2 threads. Frame times 4.3 s to 8.0 s. Total about 10 minutes for 108 frames. Hero still: 960 x 540, 48 samples, 96.2 s.

## 5. What is procedural, what is simulated, what is composited

| Element | Type | Detail |
| --- | --- | --- |
| Terrain, trees, rocks, grass, bushes | PROCEDURAL | Generated by Python + bmesh + Displace modifier; scattered with Geometry Nodes. |
| Magic circle, runes, hexagram | PROCEDURAL GEOMETRY | Torus, cubes, glow disc; real meshes, not a texture or overlay. |
| Fireball core and flame shells | PROCEDURAL GEOMETRY + ANIMATED SHADER | Displaced low-poly shells; colour and licking transparency from animated 4D noise. No fluid simulation. |
| Gathering particles, embers, sparks, debris | KEYFRAMED GEOMETRY (PROCEDURAL ANIMATION) | Computed paths, not a physics solver. |
| Mist, fireball smoke, explosion smoke | VOLUMETRIC RENDERING | Real Cycles participating media with noise density and emission. Smoke shape is a coarse sphere, so its outline is round. |
| Lighting and shadows | REAL RENDERED LIGHT | Sun, fill, bounce, circle light, fireball light and explosion light all light the 3D scene in Cycles. |
| Bloom, fades, video encode | COMPOSITED | FFmpeg blurred screen blend and fades. |
| Heat distortion | NOT DELIVERED | Not implemented in this pass. Needs compositor displacement or a refractive pass. |
| Wind / tree motion | NOT DELIVERED | Trees and grass are static. |

## 6. Measured results

| Render | Resolution | Samples | Time | Hardware |
| --- | --- | --- | --- | --- |
| Forest still | 1280 x 720 | 48 + OIDN | 148.2 s | 2 CPU threads, 7 GB RAM, no GPU |
| Fire hero still (frame 66) | 960 x 540 | 48 + OIDN | 96.2 s | same |
| Fire animation, 108 frames | 480 x 270 | 12 + OIDN | 4.3 to 8.0 s per frame, about 10 min total | same |
| Geometry build (both scenes) | n/a | n/a | under 1 s | same |

Project file sizes: forest.blend 4.8 MB, fire_spell.blend 3.2 MB.

## 7. Honest limitations of this pass

- Low-poly look: trees use icosphere leaf clusters, the forest is small (about 15 trees), rock shapes are simple. This is a pipeline test, not a finished background painting.
- Caster is a primitive placeholder, not an approved character model. No face, no rig.
- Fire has no true simulation: no Mantaflow fire/smoke domain, no fluid solver, no particle system. Flames are animated noise on displaced emissive shells. On a GPU workstation, a Mantaflow fire + smoke simulation or an imported VDB bake should replace the fireball and explosion smoke.
- Smoke silhouette is a sphere. Needs a real smoke simulation for believable shape.
- No heat distortion pass was built.
- No wind animation on trees or grass.
- Animation is 480 x 270 preview quality. Final delivery needs 1080p or higher and more samples.
- .blend files and full-resolution renders exist in the FreeBuff workspace; the text and small preview files are committed here. Large binaries could not be pushed through this chat's GitHub file size limit. Rerun the two scripts to regenerate every .blend, frame and still byte for byte (fixed seeds).

## 8. Hardware and software for a full-quality workstation

Minimum for serious production (1080p, heavy volumetrics, fluid sims):
- GPU: NVIDIA RTX 3060 12 GB or better; RTX 4070 / 4080 or RTX 3090 preferred. 12 GB VRAM is the practical floor for Cycles volumes and VDB caches.
- CPU: 8 cores or more for simulation bakes (Mantaflow is CPU-bound).
- RAM: 32 GB, 64 GB recommended for smoke caches and large scenes.
- Storage: 1 TB NVMe SSD.
- Software (all free): Blender 4.2 LTS or newer with Cycles GPU (OptiX), FFmpeg, and optionally DaVinci Resolve for grading.

What changes on that machine: Cycles GPU is roughly 10 to 40 times faster than 2 CPU threads here. That allows 1920 x 1080 at 128 to 256 samples with denoise, real fire/smoke sims, and 3 to 5 second shots rendered in minutes.

External GPU options if no local machine: rent a cloud GPU by the hour (RunPod, Vast.ai, Lambda, or Shadow PC) or a dedicated GPU server. The .blend files and scripts are portable. Install Blender on the rented machine, run the scripts or open the .blend, render frames, encode with FFmpeg.

## 9. Production strategy update

- Final visual target stays cinematic 3D with real rendered VFX. It is not downgraded to 2.5D compositing.
- Cloud preview workflow (this workspace): kickoff screenshots and motion tests at 480 x 270, 12 samples, Cycles CPU, about 5 to 8 s per frame; still frame checks at 960 x 540, 48 samples, about 1.5 min each. Used for blocking, camera, timing and lighting checks.
- GPU workstation workflow (final): open the .blend files from the repo script output, switch to Cycles GPU, raise to 1080p and 128+ samples, add Mantaflow fire/smoke sims and cloth/hair where needed.
- Assets prepared for the GPU workstation: the scene scripts and .blend files are portable; materials and Geometry Nodes are pure Blender, no external textures.
- Episode production stays on hold until this proof of concept is reviewed and approved.

## 10. Recommended next step

1. Owner and ChatGPT review this proof of concept and the forest still.
2. Approve the look direction and the fire spell as the VFX base.
3. Decide the render route: owner GPU machine, or rented cloud GPU.
4. Then build the first real character model reference (Ereya) and a 10-second Episode 1 test shot.
