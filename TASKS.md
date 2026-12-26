# Task board

Build order for the restart. Complete each item, get review, then move on.

Status keys: TODO, IN PROGRESS, IN REVIEW, APPROVED, HOLD

All creative work is a PROPOSAL until the owner approves it. Canon is tracked in `PRODUCTION/CANON_AND_APPROVAL_LOG.md`.

## Stage 1 - Foundations

- [x] 1. Project identity and creative vision (PROJECT_BIBLE/) - DONE as proposal, awaiting owner answers
- [x] 2. Original anime premise and world (STORY/) - PARTIAL: canon only, full core story text still missing
- [x] 3. Story bible (STORY/) - PARTIAL: not written yet, waits on core story
- [x] 4. Character bible (CHARACTERS/) - DONE as proposal for 4 characters
- [x] 5. Power and evolution system (WORLD_BUILDING/) - PARTIAL: not canon, open questions listed
- [x] 6. Visual art direction (PROJECT_BIBLE/) - UPDATED to 3D-first target, awaiting owner approval
- [ ] 7. Environment concepts (ENVIRONMENTS/) - TODO (forest POC still exists)
- [x] 8. Animation and rendering pipeline (PRODUCTION/, RENDERING/) - 3D POC done, awaiting review
- [x] 9. Episode 1 screenplay draft (EPISODES/EPISODE_001/) - DRAFT PROPOSAL, needs ChatGPT and owner review
- [x] 10. Episode 1 storyboard and shot list (STORYBOARDS/) - DRAFT PROPOSAL, needs review

## Technical proof of concept (owner priority, 2026-12-26)

- [x] Install and run Blender headless in the cloud workspace (bpy 4.2.0, Cycles CPU)
- [x] Investigate Geometry Nodes, shaders, volumetrics, engines
- [x] Build procedural forest (terrain, trees, rocks, grass, mist, lighting, camera)
- [x] Render forest still at 1280x720
- [x] Build animated fire spell VFX (circle, gather, fireball, launch, impact, sparks, smoke, light)
- [x] Render 108-frame animation and hero still
- [x] Write technical report
- [ ] Owner and ChatGPT review of the POC
- [ ] Decide GPU render route (owner machine or rented cloud GPU)

## Stage 2 - Production

- [ ] Build Episode 1 assets and scenes - HOLD until POC is reviewed and approved

## Next up

- Review the 3D POC (see `RENDERING/PROOF_OF_CONCEPT_3D/`).
- Send the full core story text so the story bible and Episode 1 screenplay can be corrected.
- Approve character sheets and visual direction.
