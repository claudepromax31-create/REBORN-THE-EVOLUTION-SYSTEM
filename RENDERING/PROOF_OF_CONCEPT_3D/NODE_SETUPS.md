# Node Setups - Proof of Concept 3D

All setups are created by the scripts in `src/`. The saved .blend files contain the same node trees.

## Geometry Nodes

### GN_ForestScatter (modifier on TERRAIN)

Group input Geometry -> Distribute Points on Faces (density 0.15, seed 4, random) -> Delete Geometry (domain POINT, mode ALL) -> Instance on Points -> Join Geometry -> Group output.

Delete mask: Position -> Separate XYZ -> X -> Math ABSOLUTE -> Compare LESS_THAN 3.2 (keeps trees off the path corridor) OR Vector Math DISTANCE from camera position LESS_THAN 8.0 (keeps trees away from the lens). Boolean Math OR feeds Selection.

Instance on Points: Instance from Collection Info (collection SCATTER_SRC, Separate Children, Reset Children). Random Value (float 0.55 to 1.35) to Scale. Random Value (vector Z 0 to 2pi) to Rotation. Pick Instance true.

SCATTER_SRC objects: TREE_A (9 m), TREE_B (11.5 m), TREE_C (7.5 m), ROCK_A, ROCK_B, GRASS_TUFT, BUSH. Source objects are hidden and moved below ground so they do not render at the origin.

### GN_GroundCover (modifier on TERRAIN_GRASS_ONLY)

Group input -> Distribute Points on Faces (density 0.35, seed 9) -> Instance on Points with Collection Info (SCATTER_SRC_UNDER: grass only) -> output. Random scale 0.3 to 0.7, random Z rotation. Output contains instances only, so the ground surface of the main terrain is not doubled.

### GN_Fireflies (modifier on hidden FF_BOX)

Distribute Points on Faces (density 0.12, seed 17) -> Instance on Points with the emissive FIREFLY sphere.

## Displace modifier

TERRAIN and TERRAIN_GRASS_ONLY: Displace with texture Clouds (noise scale 1.6, depth 4), strength 0.22, mid level 0.5, local coordinates. Gives fine ground breakup on top of the Python height function.

## Shader node materials (Cycles)

| Material | Nodes | Purpose |
| --- | --- | --- |
| MAT_Ground_MossEarth | TexCoord Object -> Noise (0.35, detail 8) -> ColorRamp (dark earth to moss green), Noise (3.5) -> Mix with brown, Noise -> Bump 0.45 -> Normal | Forest floor |
| MAT_Bark | Mapping (6,6,0.8) -> Noise (3, detail 10) -> ColorRamp dark to warm brown -> Base Color; Noise -> Bump 0.6 | Trunks and branches |
| MAT_Leaves | Noise (2.2, detail 8) -> ColorRamp dark to bright green -> Base Color; Bump 0.8; Subsurface 0.12 | Canopy |
| MAT_Rock | Noise (1.8, detail 12) -> ColorRamp grey -> Base Color; Bump 0.7 | Rocks |
| MAT_Mist | Principled Volume, colour (0.55,0.64,0.82), density 0.0013, anisotropy 0.65 | Golden-hour haze, visible light scattering |
| MAT_Firefly | Emission (1.0,0.82,0.35) strength 30 | Floating lights |

## Fire spell shaders

| Material | Nodes | Animation |
| --- | --- | --- |
| MAT_FireCore | 4D Noise (scale 3.2, distortion 1.2) -> ColorRamp (dark red, red, orange, yellow) -> Emission | W 0 to 2.6 over frames 44 to 74; Emission strength 0 to 5.5 |
| MAT_FlameShell | 4D Noise -> ColorRamp mask -> Mix Shader (Transparent, Emission orange/yellow); second ColorRamp for colour | W 0 to 4.2; strength 3.4; shells rotate and stretch during launch |
| MAT_SmokeFireball / MAT_SmokeExplosion | 4D Noise -> ColorRamp -> Math MULTIPLY density -> Principled Volume (grey-brown, emission 0.55 warm) | W and density keyframed |
| MAT_MagicCircle / MAT_MagicRune / MAT_CircleGroundGlow | Emission pink / gold | Strength and root scale keyframed; runes and hexagram rotate |
| MAT_EnergyParticle / MAT_Spark / MAT_Flash / MAT_ShockRing | Emission (gold, orange, warm white) | Strength keyframed per effect |
| MAT_Ground, MAT_MageRobe, MAT_MageWhite, MAT_MageHair, MAT_Skin, MAT_Gold, MAT_BarkDark, MAT_LeavesDark, MAT_RockTarget | Principled | Static |

## Lighting rigs

- Forest: SUN_Key (warm, 6.0, low angle from ahead), AREA_Fill (cool, 600 W), AREA_BounceWarm (220 W down the path), Nishita sky (strength 0.35).
- Fire spell: SUN_RimDusk (cool 0.45) + Nishita dusk sky; L_Circle (pink point, keyframed); L_Fireball (orange point, follows the fireball, keyframed); L_Explosion (orange point at the target, up to 12,000 W, keyframed decay).
