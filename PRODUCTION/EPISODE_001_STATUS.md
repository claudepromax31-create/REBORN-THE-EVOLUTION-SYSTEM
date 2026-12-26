# Episode 1 - Production Status (2026-12-26, evening)

Status: PREVIEW CUT v0.1 EXISTS and has been checked. It is a first full watchable pass, not the final quality. Owner review needed.

## What exists now

| Item | Where | State |
| --- | --- | --- |
| Episode 1 preview MP4 (1:41, 480 x 270, 12 fps, 1212 frames, music + voices + effects) | `EPISODES/EPISODE_001/renders/EPISODE_001_PREVIEW_v0.1_480x270.mp4` | Made and checked |
| Key frames contact sheet | `EPISODES/EPISODE_001/renders/EPISODE_001_KEYFRAMES.png` | Made |
| Corrected screenplay v0.2, scene breakdown, shot list, storyboard | `EPISODES/EPISODE_001/`, `STORYBOARDS/` | Written to the approved story (no White Dragon) |
| 3D production scripts (characters, environments, 16 shots, assemble) | `EPISODES/EPISODE_001/src/` | Used to render the preview |
| Audio source list | `EPISODES/EPISODE_001/src/audio_links.txt` | Draft voices and effects |

## How the Episode 1 preview was built (all real 3D)

- Characters: procedural 3D models built in code for Ren, Ren (Astoria outfit), Elaria, Ereya, the shopkeeper, four goblins and the forest beast. Built from meshes with anime-style faces, hair, outfits, staff, halo, clubs.
- Sets: five procedural 3D environments: modern Japan street and crossing (evening), the space between (star field, light rings), Astoria forest and stream, goblin camp (campfire, pot, pole, bags), forest road above the kingdom with the walled kingdom, towers, valley, fields, river and mountains.
- Shots: 16 shots, each rendered in Blender Cycles on CPU. Camera moves: tracking, dolly, push, orbit, crane down, crane up, slow pan, static. Keyframed animation: walking cycles, arm poses, run, tree climb, goblin hops and being thrown, staff slide and rise, magic circle growth and spin, light flashes, healing glow, blinking/exploding lights.
- VFX: magic circle (rings, runes, triangles), crystal glow, pink shadow-casting point lights, burst ring, flash sphere, healing glow. Real emissive geometry and lights rendered in the scene.
- Audio: one music score (101 s), 27 voice lines (draft voices), 15 sound effects (city, bell, brakes, flash, shimmer, forest, growls, footsteps, campfire, pot clang, magic burst, healing chime, goblin squeal). Mixed and muxed with FFmpeg.

## Honest limits of preview v0.1

- Visual style is a simple stylised low-poly 3D animation. It is not yet cinematic anime quality. Characters are primitive-based, without skeleton rigs, facial blendshapes or lip sync. Trees, rocks and buildings are simple shapes.
- Resolution 480 x 270, 12 fps, 8 samples with denoise. Final delivery needs 1080p, 24 fps and higher samples on a GPU workstation.
- Voices use the built-in draft voices (Alice for Elaria, Sarah for Ereya, Will for Ren). The approved ElevenLabs voice IDs are NOT in the repository and ElevenLabs is not connected, so they were not used. When the owner connects ElevenLabs and gives the IDs, the lines can be regenerated and remixed into the same edit.
- Some screenplay lines are cut from the draft audio to fit shot lengths: "Same as always.", "Am I dead?", "I was just walking home.", "Why me?", "Ren! Nice to meet you.", "You are hurt. Hold still.", "Thank you.", "You are welcome. That is healing...", "All right.", "I came out to gather herbs...", the long version of "Come on. Come with me...". Every line is still in the screenplay.
- No real fluid/fire/smoke simulation in this episode pass. Magic is emissive geometry, lights and particles. Fireball POC exists separately.
- Rendering this preview took about 40 minutes of CPU time across 16 shots.

## Exact blockers and practical solutions

1. ElevenLabs voices: connect ElevenLabs to FreeBuff and give the approved voice IDs for Ren, Ereya and Elaria. Then regenerate lines and remix.
2. Final image quality: needs a GPU workstation (Blender 4.2+, NVIDIA RTX 3060 12 GB or better, 32 GB RAM). The same scripts rebuild all 16 shots at 1080p/24 fps there. Cloud CPU stays as preview tool.
3. Anime character quality: needs named character model sheets, rigs and facial controls before it can look like finished anime. Current models are placeholders built to the approved colours and shapes.

## Next essential task

Owner reviews this preview and the corrected script. Then either refine the weak shots and re-render at higher quality on GPU, or supply ElevenLabs voice IDs first so the dialogue is final.
