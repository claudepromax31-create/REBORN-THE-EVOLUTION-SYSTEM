"""Assemble Episode 1 preview: concat rendered frames at 12 fps, mix music, voices and SFX, encode MP4."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FF = "/mnt/archil/buffy/work/reborn_poc/tools/node_modules/ffmpeg-static/ffmpeg"
FR = os.path.join(HERE, "frames")
AU = os.path.join(HERE, "audio")
OUT = os.path.join(HERE, "out", "EPISODE_001_PREVIEW_v0.1_480x270.mp4")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

SHOTS = [("S01", 96), ("S02", 72), ("S03", 48), ("S04", 24), ("S05", 72), ("S06", 72), ("S07", 72), ("S08", 96),
         ("S09", 72), ("S10", 72), ("S11", 96), ("S12", 84), ("S13", 72), ("S14", 84), ("S15", 84), ("S16", 96)]

lst = os.path.join(HERE, "concat_list.txt")
with open(lst, "w") as f:
    for s, n in SHOTS:
        for i in range(1, n + 1):
            p = os.path.join(FR, "%s_%04d.png" % (s, i))
            if not os.path.exists(p):
                sys.exit("missing frame " + p)
            f.write("file '%s'\nduration %.6f\n" % (p, 1.0 / 12.0))

# (file, start seconds, volume, atempo, fade_out_start, fade_out_dur)
EV = [
    ("ep1_score.mp3", 0.0, 0.22, None, 99.0, 2.0),
    ("city_amb.mp3", 0.0, 0.22, None, 18.6, 1.6),
    ("bell.mp3", 8.4, 0.7, None, None, 0),
    ("brakes_impact.mp3", 15.4, 0.9, None, None, 0),
    ("white_flash.mp3", 18.0, 0.9, None, None, 0),
    ("goddess_light.mp3", 20.0, 0.65, None, 24.0, 2.0),
    ("el_ended.mp3", 21.0, 1.15, None, None, 0),
    ("el_gift.mp3", 26.2, 1.15, 1.12, None, 0),
    ("el_why.mp3", 35.9, 1.15, 1.10, None, 0),
    ("forest_amb.mp3", 38.0, 0.20, None, 64.5, 1.5),
    ("ren_street.mp3", 44.5, 1.2, None, None, 0),
    ("ren_world.mp3", 49.6, 1.2, None, None, 0),
    ("growl.mp3", 52.6, 0.85, None, None, 0),
    ("growl.mp3", 55.6, 0.55, 0.9, None, 0),
    ("run_footsteps.mp3", 58.0, 0.8, None, None, 0),
    ("run_footsteps.mp3", 61.0, 0.8, None, None, 0),
    ("growl.mp3", 62.2, 0.75, 1.05, None, 0),
    ("campfire.mp3", 66.0, 0.40, None, 78.0, 1.0),
    ("er_cowards.mp3", 67.2, 1.2, 1.08, None, 0),
    ("er_letgo.mp3", 72.0, 1.2, None, None, 0),
    ("pot_clang.mp3", 73.9, 1.0, None, None, 0),
    ("ren_catch.mp3", 76.6, 1.2, None, None, 0),
    ("magic_burst.mp3", 78.9, 0.85, None, None, 0),
    ("er_backoff.mp3", 79.5, 1.2, None, None, 0),
    ("goblin_squeal.mp3", 81.4, 0.8, None, None, 0),
    ("goblin_squeal.mp3", 82.2, 0.8, 1.15, None, 0),
    ("er_ha.mp3", 83.0, 1.2, None, None, 0),
    ("ren_threw.mp3", 86.2, 1.2, None, None, 0),
    ("er_saw.mp3", 88.4, 1.2, None, None, 0),
    ("heal_chime.mp3", 88.8, 0.75, None, None, 0),
    ("er_alden.mp3", 94.6, 1.2, None, None, 0),
    ("ren_alden.mp3", 98.7, 1.2, None, None, 0),
    ("ren_lead.mp3", 99.35, 1.2, None, None, 0),
]

cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
for e in EV:
    cmd += ["-i", os.path.join(AU, e[0])]

fc = []
labels = []
for i, (fn, st, vol, tempo, fo, fd) in enumerate(EV):
    ch = "[%d:a]" % (i + 1)
    chain = ch
    if tempo:
        chain += "atempo=%s," % tempo
    chain += "aresample=48000,adelay=%d:all=1,volume=%s" % (int(st * 1000), vol)
    if fo is not None:
        chain += ",afade=t=out:st=%.2f:d=%.2f" % (fo, fd)
    chain += "[a%d]" % i
    fc.append(chain)
    labels.append("[a%d]" % i)
fc.append("%samix=inputs=%d:normalize=0:dropout_transition=0,alimiter=limit=0.95,aresample=48000[aout]" % ("".join(labels), len(EV)))

cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "12",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", "101.0", OUT]
print("encoding...", flush=True)
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout[-800:]); print(r.stderr[-1500:])
print("exit", r.returncode)
if r.returncode == 0:
    print("OUT", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")
