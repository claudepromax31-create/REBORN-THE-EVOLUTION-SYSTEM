# Audio folder

`reborn_ep01_audio.wav` - the full 42.5 s mix (48 kHz stereo): dialogue, original music, ambience and sound effects. Built by `../src/audio_build.py`.

`voices/voice_01.wav ... voice_13.wav` - the 13 dialogue lines (espeak-ng TTS, one voice per character), fitted to the 13 SRT cues.

The WAV files are binary and are not stored in this repository. They are part of the local project folder `REBORN_EP01_ULTIMATE/audio/` and can be rebuilt with `python3 ../src/audio_build.py` (needs numpy and espeak-ng).
