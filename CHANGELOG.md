# Changelog

All notable changes to this project are recorded here, newest first.

## 2026-12-26 (night) - Episode 1 priority: corrected script and first full 3D preview

### Added
- `EPISODES/EPISODE_001/renders/EPISODE_001_PREVIEW_v0.1_480x270.mp4` (1:41, 1212 frames, 480x270, 12 fps, music + draft voices + SFX)
- `EPISODES/EPISODE_001/renders/EPISODE_001_KEYFRAMES.png`
- `EPISODES/EPISODE_001/src/` (`lib.py`, `characters.py`, `env.py`, `shots.py`, `assemble.py`, `audio_links.txt`)
- `EPISODES/EPISODE_001/PREVIEW_AND_REVIEW.md`, `PRODUCTION/EPISODE_001_STATUS.md`
- `RENDERING/PROOF_OF_CONCEPT_3D/renders/` now holds the forest and fire `.blend` files, both original stills, six key frames and the MP4.

### Changed
- `EPISODES/EPISODE_001/SCREENPLAY.md`, `SCENE_BREAKDOWN.md`, `STORYBOARDS/EPISODE_001_SHOT_LIST.md` and `EPISODE_001_STORYBOARD.md` rewritten to the owner-approved Episode 1 story. 16 shots, 101 s. No White Dragon.
- `PRODUCTION/CANON_AND_APPROVAL_LOG.md` records the approved Episode 1 story outline and the Episode 1 priority instruction.
- `TASKS.md` rebuilt around Episode 1 production.

### Known limits of preview v0.1
- Draft built-in voices used. ElevenLabs is not connected and the approved voice IDs are not in the repo.
- Simple stylised low-poly 3D; no rigs, facial animation or lip sync; 480x270, 12 fps, 8 samples.
- No fluid fire or smoke simulation in this cut.

## 2026-12-26 (evening) - Procedural 3D + VFX proof of concept

### Added
- `RENDERING/PROOF_OF_CONCEPT_3D/TECHNICAL_REPORT.md` (feasibility, engines, procedural vs simulated vs composited, timings, GPU requirements, strategy)
- `RENDERING/PROOF_OF_CONCEPT_3D/NODE_SETUPS.md`
- `RENDERING/PROOF_OF_CONCEPT_3D/src/build_forest.py` and `src/build_fire_spell.py`
- `RENDERING/PROOF_OF_CONCEPT_3D/README.md`

### Technical results
- Blender 4.2.0 (bpy module) runs headless in the FreeBuff cloud workspace; Cycles CPU renders with OIDN denoise.
- EEVEE Next failed headless (no GL/EGL context). No GPU available.
- Forest still 1280x720 48 spp: 148.2 s. Fire hero still 960x540 48 spp: 96.2 s. Fire animation 108 frames 480x270 12 spp: 4.3 to 8.0 s per frame.

## 2026-12-26 (afternoon) - Pre-production for THE GODDESS'S GIFT: A SECOND LIFE

### Added
- Approved canon recorded in `PRODUCTION/CANON_AND_APPROVAL_LOG.md`
- `PROJECT_BIBLE/PROJECT_IDENTITY.md`, `PROJECT_BIBLE/ART_DIRECTION.md`
- `WORLD_BUILDING/WORLD_AND_GODDESS.md`
- `CHARACTERS/TAKAHASHI_REN.md`, `EREYA.md`, `ELARIA.md`, `WHITE_DRAGON.md`
- `EPISODES/EPISODE_001/` and `STORYBOARDS/` episode documents
- `PRODUCTION/EPISODE_001_PRODUCTION_SCHEDULE.md`

## 2026-12-26 (morning) - Setup and review

### Added
- GitHub repository, folder structure, README, CHANGELOG, TASKS, PRODUCTION/TOOLS_AND_LIMITS.md, review notes.
