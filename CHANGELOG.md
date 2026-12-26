# Changelog

All notable changes to this project are recorded here, newest first.

## 2026-12-26 (evening) - Procedural 3D + VFX proof of concept

### Added
- `RENDERING/PROOF_OF_CONCEPT_3D/TECHNICAL_REPORT.md` (feasibility, engines, procedural vs simulated vs composited, timings, GPU requirements, strategy)
- `RENDERING/PROOF_OF_CONCEPT_3D/NODE_SETUPS.md`
- `RENDERING/PROOF_OF_CONCEPT_3D/src/build_forest.py` and `src/build_fire_spell.py`
- `RENDERING/PROOF_OF_CONCEPT_3D/README.md`
- Preview files under `RENDERING/PROOF_OF_CONCEPT_3D/stills/` and video preview

### Technical results
- Blender 4.2.0 (bpy module) runs headless in the FreeBuff cloud workspace; Cycles CPU renders with OIDN denoise.
- EEVEE Next failed headless (no GL/EGL context). No GPU available.
- Forest still 1280x720 48 spp: 148.2 s.
- Fire spell hero still 960x540 48 spp: 96.2 s.
- Fire spell animation: 108 frames, 480x270, 12 spp, 4.3 to 8.0 s per frame.
- Not delivered yet: fluid fire/smoke simulation, heat distortion, wind motion, final character model.

### Changed
- `PROJECT_BIBLE/ART_DIRECTION.md` updated: final target is cinematic 3D with real rendered VFX; 2.5D is kept only as a light preview fallback.
- `TASKS.md` updated with the POC status.
- Large binaries (.blend files, full-resolution renders, full clip) stay in the FreeBuff workspace because of the chat GitHub file size limit; scripts rebuild them exactly.

## 2026-12-26 (afternoon) - Pre-production for THE GODDESS'S GIFT: A SECOND LIFE

### Added
- Approved canon recorded in `PRODUCTION/CANON_AND_APPROVAL_LOG.md`
- `PROJECT_BIBLE/PROJECT_IDENTITY.md`, `PROJECT_BIBLE/ART_DIRECTION.md`
- `WORLD_BUILDING/WORLD_AND_GODDESS.md`
- `CHARACTERS/TAKAHASHI_REN.md`, `EREYA.md`, `ELARIA.md`, `WHITE_DRAGON.md`
- `EPISODES/EPISODE_001/SCREENPLAY.md`, `SCENE_BREAKDOWN.md`, `ASSET_AND_RESOURCE_LIST.md`
- `STORYBOARDS/EPISODE_001_STORYBOARD.md`, `EPISODE_001_SHOT_LIST.md`
- `PRODUCTION/EPISODE_001_PRODUCTION_SCHEDULE.md`

## 2026-12-26 (morning) - Setup and review

### Added
- Initial repository for REBORN: THE EVOLUTION SYSTEM
- Folder structure, README, TASKS.md, CHANGELOG.md, tool notes
- `PRODUCTION/OWNER_DECISION_BRIEF.md`
- `REVIEWS/CHATGPT_INITIAL_REVIEW_2026-12-26.md`
- `PRODUCTION/CANON_AND_APPROVAL_LOG.md`

### Review status
- Repository structure: APPROVED as a starting layout by ChatGPT.
- Collaboration workflow: APPROVED with recommendations.
- Creative canon: defined only by the owner-approved items of 2026-12-26 afternoon.
- Production readiness: NOT YET APPROVED.
