# REBORN EP01 ULTIMATE

Full rebuild of Episode 1 of *The Goddess's Gift: A Second Life* (Ren Takahashi, Elarion, Astoria).
Built from scratch in Blender 4.2.9 (EEVEE Next). Original models, animation, VFX, audio and music.

## Deliverables

| What | Path |
|---|---|
| Final video | `final/reborn_ep01_ultimate.mp4` (1920x1080, 24 fps, 1020 frames, 42.5 s, H.264 + AAC, subtitles burned in) |
| Subtitles | `final/reborn_ep01.srt` (13 cues, exact text and timing from the reference SRT) |
| Master Blender file | `out/REBORN_EP01_ULTIMATE.blend` (16 scenes, S01-S16) |
| Per-shot Blender files | `out/blend/S01.blend ... S16.blend` |
| Preview sheet | `final/contact_sheet.jpg` (22 frames from the final MP4) |
| QC report | `docs/QC_REPORT.md` |
| Assets and audio | `docs/ASSETS_AND_AUDIO.md` |
| Audio mix | `audio/reborn_ep01_audio.wav` (+ `audio/voices/voice_01.wav ... voice_13.wav`) |
| Frames | `frames/<SHOT>/f_####.jpg` (global frame number 1-1020) |
| Scripts | `src/` (see `docs/ASSETS_AND_AUDIO.md`) |

## Story order (same as the reference video)

| Shot | Frames | Time | Content | Dialogue cue |
|---|---|---|---|---|
| S01 | 1-90 | 0.0-3.7 s | Ren wakes on the forest floor and stands up | "Where... am I?" |
| S02 | 91-138 | 3.8-5.7 s | Ren close-up, he lifts his hand | "This is not my world." |
| S03 | 139-198 | 5.8-8.2 s | Seraphina descends in a pillar of light with a magic circle | "Do not be afraid, Ren Takahashi." |
| S04 | 199-270 | 8.3-11.2 s | Seraphina close-up | "I am Seraphina, Guardian of Rebirth." |
| S05 | 271-356 | 11.3-14.8 s | Two-shot, Ren and Seraphina | "You have entered another world. This is Elarion." |
| S06 | 357-441 | 14.9-18.4 s | Status window opens and fills row by row | "This is your status. Your unique skill is Evolution." |
| S07 | 442-496 | 18.4-20.6 s | Ren close-up, hand to chin, status window at left | "Evolution? What does that do?" |
| S08 | 497-574 | 20.7-23.9 s | Night forest. Ren sees the Ember Beast and embers | "What is that?!" |
| S09 | 575-634 | 24.0-26.4 s | Ember Beast advances and growls | - |
| S10 | 635-694 | 26.5-28.9 s | Barrier sphere rises: rune rings, ground circle, glyphs | "Skill unlocked: Barrier." |
| S11 | 695-765 | 29.0-31.9 s | Mana Sense pulses wave out; the beast recoils | "Skill unlocked: Mana Sense." |
| S12 | 766-813 | 31.9-33.9 s | Night castle wall, towers, torch, hooded watcher | "Let him evolve." |
| S13 | 814-853 | 33.9-35.5 s | Barrier holds, the beast flees into the dark | - |
| S14 | 854-938 | 35.6-39.1 s | Dawn. Ren and Seraphina look at Astoria castle on the hill | "Travel to Astoria. The kingdom that fears magic." |
| S15 | 939-994 | 39.1-41.4 s | Ren close-up, warm sunrise | "Astoria... I'm coming." |
| S16 | 995-1020 | 41.4-42.5 s | Title card over the kingdom: NEXT EPISODE | - |

## Watch and download (public links)

| File | Direct link | Backup |
|---|---|---|
| Final video (MP4, 38.7 MB) | https://temp.sh/YZWKS/reborn_ep01_ultimate.mp4 | https://gofile.io/d/9doHN1uQ |
| Subtitles (SRT) | https://envs.sh/KWtSq0Ov.srt | https://temp.sh/KMmJE/reborn_ep01.srt |
| Contact sheet (JPG) | https://envs.sh/YEXTxHJA.jpg | https://temp.sh/ofkGa/contact_sheet.jpg |

The temp.sh pages play the MP4 inline in a browser (use the download button to save the file). The gofile link is a second copy of the film. The envs.sh links return the raw file. temp.sh keeps files for 3 days.

## How to rebuild and render

```bash
# 1. build one shot or all 16 scenes (Blender 4.2)
blender -b --python src/rb_shots.py -- S05 out/blend/S05.blend
blender -b --python src/rb_shots.py -- ALL out/REBORN_EP01_ULTIMATE.blend

# 2. render frames (EEVEE Next needs an OpenGL display; on this VM it ran under Xvfb software GL)
blender -b out/blend/S05.blend -P src/rb_render.py -- S05 frames/S05 all

# 3. build audio (numpy + espeak-ng TTS) and assemble the MP4 with burned subtitles
python3 src/audio_build.py
python3 src/assemble.py
python3 src/qc_check.py
```

## Limits and notes

- The look is stylised low-poly with fairly simple armatures and faces. It is a clear step up from the blocky prototype (real rig, hair, faces, clothing trim, scenery, barrier, particles), but it is not film-studio character art.
- Dialogue is espeak-ng synthetic speech (one voice per character), not recorded actors.
- Music and sound effects are synthesised from code, original, no samples.
- EEVEE Next ran on software OpenGL (no GPU on this machine). One 1080p frame took about 8-10 s solo, 20-60 s when several frames rendered in parallel. The full 1020-frame render took place in this session and finished.
- All 1020 frames are real renders at 1920x1080. Nothing is upscaled, interpolated or duplicated.
