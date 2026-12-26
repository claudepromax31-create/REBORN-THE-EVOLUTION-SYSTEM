# Episode 1 - Required Assets and Resources

Status: PROPOSAL. Nothing on this list exists yet, except notes in the proof of concept.

## Character models and sheets

| ID | Asset | Form | Notes |
| --- | --- | --- | --- |
| CH-REN-01 | Takahashi Ren | 2D layered character or 2.5D rig | Front, side, back. 4 expressions. |
| CH-ERE-01 | Ereya | 2D layered character or 2.5D rig | Pink hair, staff with crystal, 4 expressions. |
| CH-ERE-02 | Ereya staff | Prop | Separate glow layer for the crystal. |
| CH-ELA-01 | Elaria | 2D layered character | Halo and robe layers. |
| CH-DRG-01 | White Dragon | 2D layered or simple 3D | Dragon form, wings, neck, tail. |
| CH-DRG-02 | White Dragon human form | 2D layered character | White hair, white and silver robes. |
| CH-SHD-01 | Shadow creature | 2D silhouette | Glowing eyes only. |

## Environments

| ID | Asset | Layers |
| --- | --- | --- |
| ENV-MEADOW-01 | Astoria meadow | Sky, clouds, far mountains, mid hills, ground, foreground grass |
| ENV-FOREST-01 | Forest edge | Sky, tree line, dark trees, ground, foreground grass |
| ENV-ROAD-01 | Hill road with far towers | Sky, far towers, hills, road, foreground grass |
| ENV-SHRINE-01 | Ancient shrine plateau | Sky, far land, pillars, stone floor, mist |
| ENV-HILL-01 | Hill above Astoria at sunset | Sunset sky, far towers, hill, foreground grass |

## Animation

| ID | Asset | Notes |
| --- | --- | --- |
| ANIM-REN-01 | Ren idle, walk, sit up, raise arms | 4 clips |
| ANIM-ERE-01 | Ereya idle, walk, cast circle, heal, smile | 5 clips |
| ANIM-ELA-01 | Elaria appear, speak, fade | 3 clips |
| ANIM-DRG-01 | Dragon uncoil, wings open, tail sweep | 3 clips |
| ANIM-DRG-02 | Human form stand, speak | 2 clips |

## VFX

| ID | Effect | Shots |
| --- | --- | --- |
| VFX-LIGHT-01 | Light folding and opening | S04, S08 |
| VFX-HALO-01 | Elaria halo and particles | S05, S38 |
| VFX-BEAM-01 | Pink beam and impact flash | S12 |
| VFX-CIRCLE-01 | Pink-gold magic circle | S15 |
| VFX-HEAL-01 | Green-gold healing glow | S18 |
| VFX-WIND-01 | Blue wind and particles | S28, S29 |
| VFX-TRANSFORM-01 | White light wrap and fade | S32, S33 |
| VFX-MIST-01 | Shrine mist | S24, S35 |
| VFX-SUN-01 | Sun rays and light line in clouds | S35, S38 |

## Audio

| ID | Asset | Notes |
| --- | --- | --- |
| AUD-MUS-01 | Main theme | 60 to 120 seconds, soft fantasy orchestral feel |
| AUD-MUS-02 | Trial tension | 30 seconds |
| AUD-MUS-03 | Ending swell | 20 seconds |
| AUD-AMB-01 | Meadow wind and birds | Loop |
| AUD-AMB-02 | Forest wind and low growl | Loop |
| AUD-AMB-03 | Shrine wind | Loop |
| AUD-SFX-01 | Magic beam, circle charge, heal chime | Short clips |
| AUD-SFX-02 | Dragon wing, wind surge, light swell | Short clips |
| AUD-VO-01 | Dialogue for Ren, Ereya, Elaria, Dragon | Needs voice actors or TTS. Owner decision. |

## Tool needs

- 2D drawing or image generation for backgrounds and character layers.
- Image compositing (ImageMagick is available).
- Video encoding (FFmpeg is not installed yet. Node packages may add it).
- 3D only if approved and if a GPU machine exists.
- Audio: generated tones or music tools, plus a voice plan.
