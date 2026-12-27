# REBORN EP01 ULTIMATE - assets, scripts and audio

All content in this folder is original and built here. No third-party models, textures, music or sound libraries are used.
Reference material for story, look and timing: `../../_ref/` (copy of `REBORN_EP01_FINAL/final/reborn_ep01.mp4`, its SRT and the repo docs).

## Folder map

| Path | Content |
|---|---|
| `out/REBORN_EP01_ULTIMATE.blend` | Master Blender file, 16 scenes (S01-S16), one camera per scene |
| `out/blend/S01.blend ... S16.blend` | One .blend per shot (what the renderer used) |
| `final/reborn_ep01_ultimate.mp4` | Final video, 1920x1080, 24 fps, 1020 frames, H.264 + AAC, burned subtitles |
| `final/reborn_ep01.srt` | Subtitles, 13 cues (exact text from the reference SRT) |
| `final/contact_sheet.jpg` | 22 frames from the final MP4 |
| `frames/<SHOT>/f_####.jpg` | Rendered frames, global frame number (1-1020), JPEG q95 |
| `audio/reborn_ep01_audio.wav` | Full mix, 48 kHz stereo, 42.5 s |
| `audio/voices/voice_01.wav ... voice_13.wav` | Dialogue lines (espeak-ng TTS, one voice per character) |
| `src/` | All generator scripts (below) |
| `docs/` | QC report and this file |
| `out/logs/` | Build and render logs per shot |

## Scripts (`src/`)

| File | Role |
|---|---|
| `rb_lib.py` | Primitives, materials (Principled + emissive + gradient), armature helpers, camera rig, world, render settings (EEVEE Next, 4 TAA samples, AgX, JPEG q95), compositor (Glare fog glow + colour balance), particle helper |
| `rb_chars.py` | Stylised characters: `build_human` (Ren, Seraphina, Hooded Watcher) with armature (root, hips, spine, chest, neck, head, shoulders, arms, hands, fingers, legs, feet), face (eyes with pupils, brows, mouth), hair meshes, clothing; `build_beast` (Ember Beast); animation helpers `idle_pose`, `walk_cycle`, `talk`, `blink`, `look_eyes`, `head_turn`, `brow_raise` |
| `rb_env.py` | Forest (trees, grass, rocks, mountains, god-ray shafts, fog cards, motes), Astoria kingdom (castle walls, towers, gate, flags, hill, floating rocks), foreground hill, night castle wall, sky glow |
| `rb_vfx.py` | Magic circle + rune ring, barrier sphere + orbiting runes + `animate_barrier`, `shockwave`, `status_window` + `reveal_status`, `title_card` + `animate_title`, embers, sparkles |
| `rb_shotlib.py` | Shot timeline (`SHOTS`), SRT cues, scene setup, camera move/shake, day/night lights, placement |
| `rb_shots_day.py` | Shots S01-S07 (forest day: awakening, Seraphina, status window) |
| `rb_shots_night.py` | Shots S08-S13 (night forest, Ember Beast, barrier, Mana Sense, hooded watcher, castle wall) |
| `rb_shots_dawn.py` | Shots S14-S16 (dawn, Astoria reveal, title card) |
| `rb_shots.py` | Builder: `blender -b --python rb_shots.py -- S05 out/blend/S05.blend` or `ALL out/REBORN_EP01_ULTIMATE.blend` |
| `rb_render.py` | Frame renderer with resume: `blender -b shot.blend -P rb_render.py -- S05 <frames_dir> all` |
| `audio_build.py` | Builds all audio (TTS dialogue, procedural music and SFX) into `audio/` |
| `assemble.py` | Links frames, burns subtitles, muxes audio, runs ffprobe/black/loudness checks |

## How it was rendered

- Blender 4.2.9 (EEVEE Next), software OpenGL (llvmpipe under Xvfb, no GPU on this machine).
- 1920x1080, 24 fps, 4 TAA render samples, AgX view transform, shadows (1 ray, 4 steps), depth of field on close-ups, compositor fog-glow bloom and colour balance.
- Four parallel headless workers rendered the shots in `frames/<SHOT>/`; frames are real renders, no interpolation or upscaling.

## Audio (`audio/`, built by `src/audio_build.py`)

Original audio, synthesised from code (numpy) plus TTS. Nothing is downloaded or sampled.

| Layer | How | Where in the mix |
|---|---|---|
| Dialogue, 13 lines | espeak-ng TTS, voices: Ren (en-us+m3), Seraphina (en-gb+f3), System (en-us+m7, doubled), Hooded (en-gb+m7). Speed is fitted to each SRT cue and each line starts at its SRT time | 1.86 s - 41.4 s, matches `final/reborn_ep01.srt` |
| Music | Procedural pads, bells, bass, heartbeat kick: D minor forest theme (0-20.6 s), F minor tension drone (20.6-31.9 s), high chord for the watcher (31.9-35.5 s), D major dawn theme (35.5-42.5 s). Music ducks under dialogue | Whole film |
| Forest ambience, birds, breeze | Filtered noise beds + random sine chirps | 0-20.9 s, 35.4-42.5 s |
| Night wind, ember crackle, torch crackle | Filtered noise + click bursts | 20.5-35.4 s |
| Magic (Seraphina descent, circle hum, status window chimes, sparkles) | Sine sweeps, bell partials, shimmer clusters | 5.85 s, 8.35 s, 15.0 s, 35.6 s |
| Ember Beast (steps, growls, recoil, flee) | FM/additive growl synthesis (60 Hz range, roughness AM) + low thuds | 21.1-23.9 s, 24.7 s, 30.3 s, 34.0 s |
| Barrier + Mana Sense (charge, impact, shield hum, 3 pulses) | Charge sweep, thud, shimmer, low hum, whoosh | 25.75 s, 26.6 s, 29.15 s, 30.2 s, 30.85 s |
| Transitions | Short whooshes on cut points | 3.5 s, 20.4 s, 23.7 s, 31.6 s, 35.3 s, 41.2 s |
| Title stinger | Low thud + three bell partials | 41.5 s |

Levels: peak -0.7 dBFS, voice leads the mix, music sits about -14 dB under dialogue. Mix is 48 kHz stereo, exactly 42.5 s.

## Published links (2026-12-27)

| File | Link |
|---|---|
| Final MP4 | https://temp.sh/YZWKS/reborn_ep01_ultimate.mp4 (backup https://gofile.io/d/9doHN1uQ) |
| SRT | https://envs.sh/KWtSq0Ov.srt |
| Contact sheet | https://envs.sh/YEXTxHJA.jpg |
