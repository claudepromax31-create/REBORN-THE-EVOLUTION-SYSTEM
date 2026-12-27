"""REBORN EP01 ULTIMATE - assemble frames + audio + burned subtitles into the final MP4 and run QC.
Run from the project folder: python3 REBORN_EP01_ULTIMATE/src/assemble.py
"""
import os, sys, glob, json, subprocess, shutil, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # REBORN_EP01_ULTIMATE
BASE = os.path.dirname(ROOT)
FF = '/opt/freebuff/ffmpeg/bin/ffmpeg'
FP = '/opt/freebuff/ffmpeg/bin/ffprobe'
FONTS = os.path.join(BASE, '_tools', 'fonts')
FRAMES = os.path.join(ROOT, 'frames')
LINKS = os.path.join(ROOT, 'out', 'frames_all')
ASS = os.path.join(ROOT, 'out', 'reborn_ep01.ass')
SRT = os.path.join(ROOT, 'out', 'reborn_ep01.srt')
AUDIO = os.path.join(ROOT, 'audio', 'reborn_ep01_audio.wav')
FINAL_DIR = os.path.join(ROOT, 'final')
MP4 = os.path.join(FINAL_DIR, 'reborn_ep01_ultimate.mp4')
SILENT = os.path.join(ROOT, 'out', 'video_silent.mp4')
SHOTS = {'S01': (1, 90), 'S02': (91, 138), 'S03': (139, 198), 'S04': (199, 270), 'S05': (271, 356), 'S06': (357, 441),
         'S07': (442, 496), 'S08': (497, 574), 'S09': (575, 634), 'S10': (635, 694), 'S11': (695, 765), 'S12': (766, 813),
         'S13': (814, 853), 'S14': (854, 938), 'S15': (939, 994), 'S16': (995, 1020)}
TOTAL = 1020
FPS = 24

ENV = dict(os.environ)
ENV['FONTCONFIG_FILE'] = os.path.join(FONTS, 'fonts.conf')

def run(cmd, **kw):
    print('+', cmd[:200], flush=True)
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, env=ENV, **kw)

def srt_to_ass():
    txt = open(SRT, encoding='utf-8-sig').read().strip().replace('\r', '')
    blocks = re.split(r'\n\s*\n', txt)
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,52,&H00FFFFFF,&H000000FF,&H00101010,&H90000000,-1,0,0,0,100,100,0.6,0,1,3.2,1.6,2,80,80,52,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = [head]
    for b in blocks:
        ls = [l for l in b.split('\n') if l.strip()]
        if len(ls) < 3: continue
        m = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', ls[1])
        if not m: continue
        g = [int(x) for x in m.groups()]
        st = f'{g[0]}:{g[1]:02d}:{g[2]:02d}.{g[3]//10:02d}'
        en = f'{g[4]}:{g[5]:02d}:{g[6]:02d}.{g[7]//10:02d}'
        text = '\\N'.join(ls[2:])
        out.append(f'Dialogue: 0,{st},{en},Default,,0,0,0,,{text}\n')
    open(ASS, 'w', encoding='utf-8').write(''.join(out))
    return len(out) - 1

def stage_links():
    os.makedirs(LINKS, exist_ok=True)
    for f in glob.glob(os.path.join(LINKS, '*')):
        os.remove(f)
    missing = []
    made = 0
    for shot, (a, b) in SHOTS.items():
        for f in range(a, b + 1):
            src = os.path.join(FRAMES, shot, f'f_{f:04d}.jpg')
            if os.path.exists(src) and os.path.getsize(src) > 2000:
                os.symlink(src, os.path.join(LINKS, f'{f:04d}.jpg'))
                made += 1
            else:
                missing.append((shot, f))
    return made, missing

def ffprobe_json(path):
    r = run(f'{FP} -v error -print_format json -show_format -show_streams "{path}"')
    return json.loads(r.stdout)

def main():
    os.makedirs(FINAL_DIR, exist_ok=True)
    nsub = srt_to_ass()
    print('ASS written, cues:', nsub)
    made, missing = stage_links()
    print(f'frames linked {made}/{TOTAL}; missing {len(missing)}')
    if missing:
        print('MISSING LIST (first 20):', missing[:20])
    if made < TOTAL and '--force' not in sys.argv:
        print('Not all frames rendered yet. Re-run when complete.')
        return 1
    # encode video with burned subtitles
    vf = f"ass={ASS}:fontsdir={FONTS},format=yuv420p"
    r = run(f'{FF} -y -hide_banner -loglevel warning -stats -framerate {FPS} -start_number 1 -i "{LINKS}/%04d.jpg" -vf "{vf}" -frames:v 1020 '
            f'-c:v libx264 -preset medium -crf 16 -r {FPS} -g 48 -bf 2 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 "{SILENT}"')
    print(r.stderr[-600:])
    if r.returncode != 0:
        print('ENCODE FAILED'); return 2
    r = run(f'{FF} -y -hide_banner -loglevel warning -i "{SILENT}" -i "{AUDIO}" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "{MP4}"')
    print(r.stderr[-400:])
    if r.returncode != 0:
        print('MUX FAILED'); return 3
    shutil.copy(SRT, os.path.join(FINAL_DIR, 'reborn_ep01.srt'))
    info = ffprobe_json(MP4)
    v = [s for s in info['streams'] if s['codec_type'] == 'video'][0]
    a = [s for s in info['streams'] if s['codec_type'] == 'audio'][0]
    summary = {'file': MP4, 'size_mb': round(os.path.getsize(MP4) / 1e6, 2), 'duration': float(info['format']['duration']),
               'video': {'codec': v['codec_name'], 'w': v['width'], 'h': v['height'], 'fps': v['r_frame_rate'], 'frames': v.get('nb_frames'), 'pix': v['pix_fmt']},
               'audio': {'codec': a['codec_name'], 'rate': a['sample_rate'], 'ch': a['channels'], 'dur': a.get('duration')}}
    print(json.dumps(summary, indent=1))
    json.dump(summary, open(os.path.join(ROOT, 'out', 'final_ffprobe.json'), 'w'), indent=1)
    # black frame detection + loudness
    r = run(f'{FF} -hide_banner -i "{MP4}" -vf "blackdetect=d=0.08:pix_th=0.06" -an -f null - 2>&1 | grep -c blackdetect')
    summary['blackdetect_hits'] = r.stdout.strip()
    r = run(f'{FF} -hide_banner -i "{MP4}" -af volumedetect -vn -f null - 2>&1 | grep -E "mean_volume|max_volume"')
    summary['audio_levels'] = r.stdout.strip().replace('\n', ' | ')
    print('blackdetect:', summary['blackdetect_hits'], '|', summary['audio_levels'])
    json.dump(summary, open(os.path.join(ROOT, 'out', 'final_ffprobe.json'), 'w'), indent=1)
    return 0

if __name__ == '__main__':
    sys.exit(main())
