# QC REPORT - Cinematic Upgrade, Test Scene S06 (Elaria's golden light)

Date: 2026-12-26 evening. Engine: Blender 4.2.0, Cycles CPU, 2 threads, no GPU. Denoiser: OpenImageDenoise (OIDN). Color management: AgX, Medium High Contrast. Location: FreeBuff cloud workspace.

## 1. First inspection of the existing project (done before any work)

| Question | Answer in the existing Episode 1 project |
| --- | --- |
| Render engine | Blender Cycles, CPU only. EEVEE fails headless in this workspace (no GL/EGL context) |
| Model format | No imported models. All geometry is built by Python (bpy) scripts at run time (`episode1/lib.py`, `characters.py`, `env.py`, `shots.py`) |
| Shaders | Simple Principled BSDF with constant colours plus a fixed emission value. No textures, no noise, no bump, no displacement, no SSS |
| VFX system | None. VFX were moving spheres with emission materials, emissive rings, and point lights with keyframed energy |
| Lighting | Flat: a sun plus 2 to 3 area lights plus a gradient world. No rim separation, no volumetrics, no contact shadow tuning |
| Post | FFmpeg encode only. No bloom, no DOF, no compositor |
| Animation | Keyframed pivots and camera moves, 12 fps, per shot |
| Known technical limits | No GPU, 2 cores, 7 GB RAM. A 1280x720 48 sample still took about 148 s in the earlier proof of concept |

## 2. What the upgraded test scene adds (all real in Cycles, checked in renders)

| Area | Implemented in the test scene | How it is built |
| --- | --- | --- |
| Character geometry | Sculpted anime head (tapered chin, flat face plane, cheek softness), neck, 26-strand swept bangs, 2 side locks per side, grooved back hair mass on a custom profile, 16 wind strands on sway pivots, tiara with gem | bmesh shaping + lathe meshes with fold functions + Bezier tube curves with per-point taper, subdivision |
| Eyes and face | Layered eyes: white, gold radial-gradient iris (own shader), pupil, two highlights (emission), upper lash arc with outer flick, lower lash, eyelid crease, brows, nose, smile line and lips | Custom nodes for the iris (spherical gradient + colour ramp), tube curves for lashes and brows |
| Clothing | Pleated skirt with 3-fold noise fold (15, 7 and 3 lobes), swirl, inner lining, shoulder mantle with pleats, bodice, collar, bell sleeves with folds, cuffs, sash tails, shoulder brooches | Surface-of-revolution meshes with radial fold functions, subdivision, bevel trims |
| Gold metal | Hem bands, collar ring, mantle trim, sash, cuffs, brooches, tiara, clasp, halo rings | Principled BSDF metallic 1.0, roughness 0.24 with noise variation, fine bump, coat |
| Materials | Skin with subsurface scattering (weight 0.7, scale 0.03), cloth with sheen and layered bump, hair with anisotropy, coat and slight emission, metal, emission gold, robe inner, lips, eye white | `pbr()` in `upg_lib.py`: noise-driven base colour variation, noise-driven roughness map, two-scale micro bump, SSS, coat, sheen, anisotropy |
| Environment | Nebula world with two noise layers (blue and gold) and three Voronoi star layers, dark polished floor disc with radial gold glow and noise bump, 3 concentric ring lines, two counter-rotating rune circles (36 ticks, 12 diamond glyphs), magic circle with rings, 6-point triangle figure and 18 ticks | World shader nodes, Principled + procedural emission falloff, curve geometry symbols on rotating pivots |
| Lighting | Area key, cool fill, two warm rim lights, top spot, animated magic point light, animated floor bounce light | Area/spot/point lights, keyframed energies (flicker + slow build) |
| Volumetrics | 3 cone volumes with Principled Volume scatter (density 0.075, anisotropy 0.55, warm colour), each lit by a spot light | Real volume scatter rendered in Cycles |
| Atmosphere / finish | AgX Medium High Contrast, exposure -0.55, compositor Fog Glow bloom (threshold 1.25, mix -0.85, high quality), camera DOF at f/2.4 with focus following the push-in | Scene compositor nodes, camera DOF |
| VFX: aura and glow | Halo double ring + 24 ray ticks spinning, gold floor glow, animated ribbon beads, dynamic magic light on the robe and floor | Emission shaders with animated noise and noise-modulated strength, keyframed pulses |
| VFX: ribbons | 4 helical energy ribbons with per-point taper and noise-modulated emission, each on an orbit pivot, plus a bright bead travelling along each | Bezier tubes with fractal-noise emission, keyframed orbit, height wobble and bead travel |
| VFX: particles | 110 particles in 3 classes: 68 fine dust, 34 mid motes with noise emission, 8 soft bokeh discs. Spiral up, varying speed, swirl, size, twinkle and fade | Keyframed spheres with emission materials |
| VFX: filaments | 6 thin energy filaments from the floor toward her hands, swaying | Tapered Bezier tubes with noise emission and swaying pivots |
| VFX: shockwave | 2 expanding ring shockwaves on the floor (frames 26 to 58), brightness fading with radius | Torus with keyframed scale and keyframed emission strength |
| Animation | Floating bob, arm lift from 0.68 to 0.90 rad plus slow raise over the shot, hand sway, head turn and tilt, halo spin, ribbon orbits, beads travel, 110 particles travel, filament sway, shockwave expansion, camera orbit push-in with focus pull, magic light flicker | Keyframes at 2 to 3 frame steps |
| Secondary motion | 16 hair wind strands on own pivots with phase-shifted sway; halo ticks; ribbons wobble | Keyframed pivot rotations |

## 3. Side-by-side check (old S06 frame 36 vs upgraded frame 36)

See `out/COMPARE_S06_before_after.png`.

| Check | Before (v0.1) | After (upgrade test) | Verdict |
| --- | --- | --- | --- |
| Model detail | Sphere head, sphere hair cap, 4 bang blobs, 3 hair blobs, cone robe, cylinder sleeves, no hands | Shaped head, 26 bangs, side locks, grooved back hair, 16 wind strands, pleated skirt, mantle, collar, bell sleeves, hands with 5 fingers, tiara, clasp, brooches | Much more detail. Face still stylised and doll-like, not production anime |
| Materials | Constant colour, flat | Noise variation, roughness maps, micro bump, SSS skin, aniso hair, metallic gold with coat, sheen cloth | Clear gain. Better under light, still reads as a clean stylised look |
| Shadows | Soft, low contrast, no floor contact | Key, rim and top lights give direction; robe casts shadow on floor near glow; AO from GI; contact shadow is weak because the figure floats and the floor is dark | Gain, but floor contact shadow is mostly hidden by framing |
| Lighting | Flat, 3 lights, no rim | 3-point setup with 2 warm rims, key/fill, animated practical lights, volumetric cones | Clear gain in separation and mood |
| VFX | ~30 plain glowing dots, static halo, flat ring | Ribbons with travelling beads, 110 varied particles with spiral motion, filaments, shock rings, rune circles, magic circle, halo rays spin, noise-modulated emission | Clear gain, but still shader-and-geometry VFX. No particle solver, no fluid sim |
| Post | None | AgX, exposure, bloom, DOF | Gain. Highlights are controlled: hero still has no clipped white areas on the robe in the frame check |
| Character consistency | Elaria: white robe, gold trim, halo, silver hair | Same colours, same silhouette family, added detail. Face is closer to anime but still not a final design | Consistent identity, face needs a real design pass |
| Animation | Present (camera orbit, head nod) | Present and richer (see list above) | Gain |
| Performance | 480x270, 8 samples, about 2 s per frame | Hero still 1280x720, 40 spp: 131.3 s. Animation test 480x270, 10 spp: 12.2 s per frame. Scene build: about 6 to 8 s | Final 1080p 24 fps needs GPU |

## 4. What is real 3D or simulated, and what is keyframed (no overclaiming)

- Real 3D geometry rendered in Cycles: all models, sets, ribbons, beads, particles, filaments, shock rings, rune symbols, volume cones.
- Real shading: procedural noise, colour ramps, roughness variation, bump, SSS, anisotropy, metallic, emission, noise-animated emission strength and colour.
- Real volume scatter: 3 cone volumes with Principled Volume, lit by spot lights. Visible as faint diagonal shafts in the background.
- Keyframed animation: root, head, arms, hands, halo spin, hair pivots, camera, lights, ribbon orbits, bead travel, particle travel, shock scale and brightness.
- Not used: no particle solver, no fluid or fire simulation, no displacement modifier on mesh geometry (only bump and shader emission), no cloth simulation, no rigged skeleton, no facial blendshapes, no lip sync, no true motion blur, no GPU raytracing.

## 5. Where it falls short of the target (honest)

1. Face and hands: still the weakest part. The head is sculpted by maths from a sphere. It reads as a stylised 3D doll. A professional anime face needs a real sculpted model with clean edge loops, eyelids, mouth interior and expression controls. Code-built primitives cannot reach that yet.
2. Hair: strand curves look like soft tubes. No hair cards, no groom, no strand shading.
3. Cloth: pleats and folds are geometric functions. No cloth sim, no wrinkle maps from a sculpt.
4. VFX depth: ribbons and particles are geometry and emission, not simulated. "Volumetric energy" is only the 3 fog cones. Shockwave is a ring, not a screen-space distortion.
5. Bloom and DOF are the only post effects. No grade LUT, no lens dirt, no chromatic aberration, no motion blur.
6. Frame rate and resolution: test anim is 480x270 at 12 fps. Hero still is 1280x720 at 40 samples. A 1080p, 24 fps, 64+ sample final is roughly 30 to 60 times the render cost of this test. A GPU (RTX 3060 12 GB class or better) is required.
7. Only 1 of 16 shots is upgraded. The dark-aura creature and blue system magic from the request are not built (see README name check).

## 6. Render log summary

| Render | Settings | Time |
| --- | --- | --- |
| Test iterations (12 low-res renders) | 320x180 to 640x360, 8 to 16 spp | 10 to 21 s each |
| Hero still | 1280x720, 40 spp, OIDN, bloom, DOF | 131.3 s |
| Animation test frame | 480x270, 10 spp, OIDN, bloom, DOF, volumes | 12.0 to 12.5 s per frame (30 frames in 2 batches, total about 370 s) |
| Scene build | each run | about 6 to 8 s |

Files: `out/UPGRADED_S06_hero_1280x720_f036.png`, `out/UPGRADED_S06_test_anim_480x270_12fps.mp4` (36 frames, 3.0 s, H.264), `out/COMPARE_S06_before_after.png`, `out/UPGRADED_S06_anim_frames_strip.png`.
