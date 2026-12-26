# REBORN: THE EVOLUTION SYSTEM - CINEMATIC 3D UPGRADE (Ep01)

This folder is a separate upgrade project. It does not overwrite the original Episode 1 preview (`episode1/`, `EPISODES/EPISODE_001/`). The original story, dialogue, voices, music, sound effects, scene order and character identities stay the same.

Status: one upgraded test scene is built, rendered and checked (shot S06, Elaria's golden light in the space between). The remaining 15 shots are not upgraded yet.

## What is in this folder

| Path | What it is |
| --- | --- |
| `out/UPGRADED_S06_hero_1280x720_f036.png` | Upgraded hero still, frame 36, 1280x720, 40 samples, denoised |
| `out/UPGRADED_S06_test_anim_480x270_12fps.mp4` | 3 second animation test, frames 1 to 36 at 12 fps, 480x270, 10 samples |
| `out/COMPARE_S06_before_after.png` | Side by side: old shot S06 frame 36 and upgraded frame 36 |
| `out/UPGRADED_S06_anim_frames_strip.png` | 4 frames from the animation test (1, 12, 24, 36) |
| `src/upg_lib.py` | Upgrade library: procedural PBR material builder, emission shaders, lights, camera, compositor bloom |
| `src/upg_elaria.py` | Upgraded Elaria model and her animation |
| `src/upg_scene_elaria.py` | The upgraded S06 scene: world, floor, golden magic VFX, lighting, camera |
| `docs/QC_REPORT.md` | Quality control: what was checked, what is real, what is still short |

## Rebuild

Needs Blender 4.2 `bpy` module (Cycles CPU), Python 3 and the libraries the module needs.

```
export LD_LIBRARY_PATH=$HOME/blender_libs/root/usr/lib/x86_64-linux-gnu
cd src
python3 upg_scene_elaria.py --still 36 --res 1280x720 --samples 40 --out ../out/hero.png
python3 upg_scene_elaria.py --anim 1 36 --res 480x270 --samples 10 --outdir ../out/anim --prefix U06
```

Useful flags: `--no-bloom`, `--no-beams`, `--no-fx`, `--blend path.blend`.

## Name check (read this first)

The request named Seraphina, Shadowfang and "Ren's Evolution System". None of these names exist in the approved repository canon or in the Episode 1 preview.

| Name in the request | Status in this project | What the test scene did |
| --- | --- | --- |
| Seraphina (golden-white magic) | No Seraphina in canon. The golden-white divine magic belongs to Elaria, Supreme Goddess of Astoria | Built the golden-white magic for Elaria (ribbons, dust, halo, rune circles, shock ring, beams) |
| Shadowfang (dark aura, red eyes, mist) | Not in canon. The nearest element is the Episode 1 forest beast (dark fur, amber eyes) | Not built yet. It belongs to shot S10 and needs a separate test |
| Ren's Evolution System (blue aura) | Not in the approved Episode 1 story. Episode 1 has no system activation | Not built. Adding it would change the approved story and canon, so it waits for the owner's explicit approval |

## Next steps

1. Owner and ChatGPT check the S06 comparison and the 3 second clip.
2. Fix what the review finds (face detail is the weakest part, see QC report).
3. Apply the same upgrade library to the forest beast scene (S10, dark aura) and to the other character scenes (S01 to S04 modern Japan, S08 to S16 Astoria).
4. Full upgraded episode render needs a GPU workstation for 1080p 24 fps.
