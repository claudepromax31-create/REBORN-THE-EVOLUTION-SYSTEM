# REBORN EP01 ULTIMATE - QC report

Date: 2026-12-27. Machine: 4 CPU cores, 8 GB RAM, no GPU (Blender 4.2.9, EEVEE Next on software OpenGL).

## 1. What was delivered

| Item | Value |
|---|---|
| Final video | `final/reborn_ep01_ultimate.mp4`, 38.7 MB |
| Video stream | H.264 High, yuv420p, 1920x1080, 24/1 fps, 1020 frames, 42.500 s |
| Audio stream | AAC LC, 48 kHz, stereo, 42.500 s |
| Subtitles | `final/reborn_ep01.srt`, 13 cues, exact copy of the reference SRT; the same text is burned into the picture |
| Master .blend | `out/REBORN_EP01_ULTIMATE.blend`, 16 scenes (S01-S16), 76 MB |
| Per-shot .blend | `out/blend/S01.blend ... S16.blend` |
| Frames | `frames/<SHOT>/f_####.jpg`, 1020 files, JPEG q95, 1920x1080 |
| Audio | `audio/reborn_ep01_audio.wav` + `audio/voices/voice_01..13.wav` |

All 16 shots were rendered at full 1920x1080. No frame is upscaled, interpolated, duplicated or reused from the reference.

## 2. Shots

| Shot | Frames | Frames rendered | Mean luma (0-255) | Luma min-max | Dark frames (<24) | Blown frames (>235) |
|---|---|---|---|---|---|---|
| S01 | 1-90 | 90/90 | 104.9 | 91.4-115.3 | 0 | 0 |
| S02 | 91-138 | 48/48 | 126.1 | 123.5-129.3 | 0 | 0 |
| S03 | 139-198 | 60/60 | 132.1 | 122.5-137.4 | 0 | 0 |
| S04 | 199-270 | 72/72 | 155.3 | 149.7-158.0 | 0 | 0 |
| S05 | 271-356 | 86/86 | 137.4 | 132.5-142.4 | 0 | 0 |
| S06 | 357-441 | 85/85 | 125.6 | 123.7-132.5 | 0 | 0 |
| S07 | 442-496 | 55/55 | 121.6 | 119.5-123.5 | 0 | 0 |
| S08 | 497-574 | 78/78 | 41.8 | 38.6-48.1 | 0 | 0 |
| S09 | 575-634 | 60/60 | 37.7 | 34.0-41.2 | 0 | 0 |
| S10 | 635-694 | 60/60 | 113.4 | 50.7-224.9 | 0 | 0 |
| S11 | 695-765 | 71/71 | 108.5 | 85.1-120.0 | 0 | 0 |
| S12 | 766-813 | 48/48 | 57.8 | 55.5-60.8 | 0 | 0 |
| S13 | 814-853 | 40/40 | 70.7 | 65.8-77.3 | 0 | 0 |
| S14 | 854-938 | 85/85 | 117.7 | 116.4-119.3 | 0 | 0 |
| S15 | 939-994 | 56/56 | 110.9 | 109.3-112.0 | 0 | 0 |
| S16 | 995-1020 | 26/26 | 116.9 | 115.8-117.4 | 0 | 0 |
| **Total** | **1-1020** | **1020/1020** | **106.5** | **34.0-224.9** | **0** | **0** |

- S08, S09 and S12 are night scenes and are dark by design (mean luma 38-58); no frame drops to black.
- S10 peaks at luma 225 for about 10 frames: that is the barrier activation flash (frames 642-651), intended and not clipped.
- Source of luma figures: ffmpeg `signalstats` YAVG on the final MP4 (`out/yavg.txt`, `out/qc_luma.json`).

## 3. Checks that passed

| Check | Result |
|---|---|
| All 16 shot scripts build | 16/16 `SAVED` in `out/logs/build_*.log`, 0 errors |
| Master .blend | rebuilds with 16 scenes, includes the final S02 camera and S06 status-window animation |
| Frames complete | 1020/1020 files, none missing, none under 2 KB |
| Video stream | 1920x1080, 24 fps, 1020 frames counted by ffprobe (`nb_read_frames=1020`), duration 42.500 s |
| Audio stream | AAC stereo 48 kHz, duration 42.500 s, mean -14.0 dB, peak -0.6 dB |
| Black frames | ffmpeg `blackdetect=d=0.08:pix_th=0.06`: 0 hits |
| Subtitles | 13 cues, cue text and times identical to `_ref/reborn_ep01.srt`; burned-in text checked on frames pulled from the final MP4 (e.g. 7.0 s and 12.5 s show the same words as the SRT, bottom-centre, readable) |
| Dialogue placement | each of the 13 voice files starts at its SRT start time (audio_build.py); cue 1 at 1.86 s ... cue 13 at 39.28 s |
| Contact sheet | `out/contact_sheet.jpg`: 22 frames from the final MP4, covers every shot and every dialogue cue |
| Camera / transitions | every shot has its own camera rig with keyed dolly or orbit moves; 5 shots have keyed camera shake; the cut list matches the reference scene order (7 story beats, 16 shots) |

## 4. Fixes made during QC (found by looking at real rendered frames)

- Status window rows (S06) first grew horizontally and looked garbled for several frames. Now they grow vertically with a small overshoot; frames 380 and 435 checked.
- S02 close-up was too tight and soft (face filled the frame, focus behind the eyes). Camera pulled back to a 1.3 m medium close-up, f/2.8; re-rendered all 48 frames.
- S15 rendered at 150 s/frame because the particle emitter sphere sat on the camera. Shot rebuilt on the forest set with a small emitter; now 9.8 s/frame.
- S14 wide shot cut off Ren and Seraphina; camera lowered and widened to 24 mm; both characters and the castle are in frame.
- Title card (S16) had the small line overlapping the big title; layout fixed.
- S06 tree trunk overlapped the status panel; tree corridor excluded from the set.
- Magic circle / barrier / ember emission and bloom levels reduced because the first night tests were blown out.

## 5. Render time (honest note)

- Rendering ran 17:08-19:57 (about 2 h 49 min) for 1020 frames. The cloud runner restarted twice during the run; each time the queue scripts were restarted and finished frames were skipped, so no frames were lost to the restarts (about 100 frames had to be re-rendered after two shot fixes and one stale display lock).
- Speed: one 1080p frame takes about 8-10 s on this software renderer when running alone, 20-60 s per frame when 3-4 shot workers render at the same time. Cycles CPU was measured at 34 s/frame for an almost empty scene, so EEVEE Next was used for the whole film.
- 4 TAA samples per frame were used to keep the schedule inside this session. Shadows, depth of field on close-ups, AgX view transform, compositor fog-glow bloom and colour balance are on.

## 6. What I could not verify

- I did not watch the full 42.5 s in motion with sound. I checked the final video through ffprobe, frame counts, black and luma statistics, 22 sampled frames in the contact sheet, and a few full-resolution stills with burned subtitles.
- Motion (walk cycle, hand gestures, blinks, barrier rise, beast movement) was checked on stills at key frames, not as continuous playback.
- Audio was checked by construction (voice timings from the SRT, mix levels, sample rate, duration) and by measurement (mean/peak volume); I did not listen to it. The voices are synthetic espeak-ng speech.
- The dialogue is placed on the SRT start times; a human ear should confirm that each voice ends before the next cue begins (script fits each line to its cue with a 0.18 s safety margin).

## 7. Known limits of the result

- Character art is stylised and fairly simple: smooth primitive-based bodies, simple faces with large eyes, hair made of layered tapered strands. It is more detailed than the prototype (rig with arms, hands, fingers, legs, torso, head; glow-free materials; gold trim; Seraphina's halo and gown), but it is not studio-level character art.
- Environments are low-poly: cone trees, grass clumps, rocks, mountain silhouettes, fog cards, a block-built castle. No photo textures anywhere.
- The barrier shot (S10) is bright blue and fills the frame; it is the boldest look in the film.
- Speech is TTS, not recorded voice acting. Music and effects are code-synthesised.
