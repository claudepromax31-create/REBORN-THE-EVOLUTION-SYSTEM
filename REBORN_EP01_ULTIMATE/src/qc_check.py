"""REBORN EP01 ULTIMATE - frame QC: completeness + brightness stats per shot.
Run: python3 REBORN_EP01_ULTIMATE/src/qc_check.py
Writes out/qc_frames.json
"""
import os, json, subprocess, glob, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = '/opt/freebuff/ffmpeg/bin/ffmpeg'
FRAMES = os.path.join(ROOT, 'frames')
SHOTS = {'S01': (1, 90), 'S02': (91, 138), 'S03': (139, 198), 'S04': (199, 270), 'S05': (271, 356), 'S06': (357, 441),
         'S07': (442, 496), 'S08': (497, 574), 'S09': (575, 634), 'S10': (635, 694), 'S11': (695, 765), 'S12': (766, 813),
         'S13': (814, 853), 'S14': (854, 938), 'S15': (939, 994), 'S16': (995, 1020)}
W, H = 96, 54

def stats(path):
    r = subprocess.run([FF, '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.uint8).astype(np.float32) / 255.0
    if a.size != W * H:
        return None
    lum = 0.2126 * a  # gray already
    return float(a.mean()), float((a < 0.035).mean()), float((a > 0.965).mean()), float(a.std())

def main():
    out = {}
    total = 0
    for shot, (a, b) in SHOTS.items():
        missing, bad_size, lums, darkf, brightf = [], [], [], [], []
        for f in range(a, b + 1):
            p = os.path.join(FRAMES, shot, f'f_{f:04d}.jpg')
            if not (os.path.exists(p) and os.path.getsize(p) > 2000):
                missing.append(f); continue
            total += 1
            s = stats(p)
            if s is None:
                bad_size.append(f); continue
            lums.append(s[0]); darkf.append(s[1]); brightf.append(s[2])
        lums = np.array(lums) if lums else np.array([0.0])
        out[shot] = {'range': [a, b], 'need': b - a + 1, 'have': (b - a + 1) - len(missing), 'missing': missing[:20],
                     'n_missing': len(missing), 'bad_decode': bad_size,
                     'lum_mean': round(float(lums.mean()), 3), 'lum_min_frame_avg': round(float(lums.min()), 3), 'lum_max_frame_avg': round(float(lums.max()), 3),
                     'near_black_frac_max': round(float(np.max(darkf) if darkf else 0), 3), 'near_white_frac_max': round(float(np.max(brightf) if brightf else 0), 3)}
        print(shot, out[shot])
    out['_total_frames'] = total
    json.dump(out, open(os.path.join(ROOT, 'out', 'qc_frames.json'), 'w'), indent=1)
    print('TOTAL', total, '/ 1020')

if __name__ == '__main__':
    main()
