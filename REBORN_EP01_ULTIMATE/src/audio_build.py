"""REBORN EP01 ULTIMATE - original audio build (procedural music + SFX + TTS dialogue).
Run: PYTHONPATH=<pylib> python3 audio_build.py
Outputs: audio/voice_XX.wav, audio/reborn_ep01_audio.wav (48 kHz stereo, 42.5 s), audio/reborn_ep01_audio.mp3
"""
import os, sys, math, wave, subprocess, random
import numpy as np

SR = 48000
DUR = 42.5
N = int(SR * DUR)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADIR = os.path.join(ROOT, 'audio')
os.makedirs(ADIR, exist_ok=True)

# ------------------------------------------------------------------ SRT cues (ms)
SRT = [
    (1, 1858, 3728, 'Ren: Where... am I?', 'ren'),
    (2, 3788, 5645, 'Ren: This is not my world.', 'ren'),
    (3, 5875, 8228, 'Seraphina: Do not be afraid, Ren Takahashi.', 'sera'),
    (4, 8308, 11228, 'Seraphina: I am Seraphina, Guardian of Rebirth.', 'sera'),
    (5, 11258, 14812, 'Seraphina: You have entered another world. This is Elarion.', 'sera'),
    (6, 14892, 18395, 'Seraphina: This is your status. Your unique skill is Evolution.', 'sera'),
    (7, 18475, 20603, 'Ren: Evolution? What does that do?', 'ren'),
    (8, 22750, 23903, 'Ren: What is that?!', 'ren'),
    (9, 26475, 28728, 'System: Skill unlocked: Barrier.', 'sys'),
    (10, 28958, 31312, 'System: Skill unlocked: Mana Sense.', 'sys'),
    (11, 31942, 33213, 'Hooded: Let him evolve.', 'hood'),
    (12, 35580, 39103, 'Seraphina: Travel to Astoria. The kingdom that fears magic.', 'sera'),
    (13, 39283, 41410, "Ren: Astoria... I'm coming.", 'ren'),
]
VOICE = {
    'ren': ['-v', 'en-us+m3', '-p', '42', '-a', '190'],
    'sera': ['-v', 'en-gb+f3', '-p', '62', '-a', '185'],
    'sys': ['-v', 'en-us+m7', '-p', '28', '-a', '185'],
    'hood': ['-v', 'en-gb+m7', '-p', '18', '-a', '190'],
}

def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def read_wav(path):
    with wave.open(path, 'rb') as w:
        ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate(); n = w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    else:
        a = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) / 128.0 - 1.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr

def resample_to(a, sr, target=SR):
    if sr == target:
        return a
    n = int(len(a) * target / sr)
    x = np.linspace(0, len(a) - 1, n)
    return np.interp(x, np.arange(len(a)), a).astype(np.float32)

# ------------------------------------------------------------------ TTS
espeak = os.environ.get('ESPEAK', 'espeak-ng')
voice_tracks = []
for idx, t0, t1, text, who in SRT:
    dur = (t1 - t0) / 1000.0
    spoken = text.split(':', 1)[1].strip()
    out = os.path.join(ADIR, f'voice_{idx:02d}.wav')
    # first pass to measure
    sh(f'"{espeak}" {" ".join(VOICE[who])} -s 150 -w "{out}" "{spoken}"')
    a, sr = read_wav(out)
    d = len(a) / sr
    speed = int(max(105, min(215, 150 * d / max(0.2, dur - 0.18))))
    if abs(speed - 150) > 4:
        sh(f'"{espeak}" {" ".join(VOICE[who])} -s {speed} -w "{out}" "{spoken}"')
        a, sr = read_wav(out)
    a = resample_to(a, sr)
    # trim trailing silence
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[:min(len(a), nz[-1] + int(0.08 * SR))]
    peak = np.max(np.abs(a)) + 1e-6
    a = a / peak * 0.82
    fade = int(0.01 * SR)
    a[:fade] *= np.linspace(0, 1, fade); a[-fade:] *= np.linspace(1, 0, fade)
    if who == 'sys':
        # slight metallic doubling for the game-system voice
        a = np.concatenate([a, np.zeros(int(0.012 * SR), dtype=np.float32)]) + 0.35 * np.concatenate([np.zeros(int(0.012 * SR), dtype=np.float32), a])
        a /= (np.max(np.abs(a)) + 1e-6) * 1.15
    print(f'VOICE {idx:02d} {who} len={len(a)/SR:.2f}s cue={dur:.2f}s speed={speed} file={os.path.basename(out)}')
    voice_tracks.append((t0 / 1000.0, a, 1.0 if who in ('ren', 'sera', 'sys') else 0.92, who))

# ------------------------------------------------------------------ helpers
rng = np.random.default_rng(7)
def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)

def fft_filter(x, lo=None, hi=None, slope=2.0):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    g = np.ones_like(f, dtype=np.float32)
    if lo: g *= 1.0 / (1.0 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    if hi: g *= 1.0 / (1.0 + (f / hi) ** (2 * slope))
    return np.fft.irfft(X * g, n).astype(np.float32)

def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, max(1, a_n)), np.linspace(1, s, max(1, d_n)), np.full(max(1, s_n), s), np.linspace(s, 0, max(1, r_n))])
    if len(e) < n: e = np.concatenate([e, np.zeros(n - len(e), dtype=np.float32)])
    return e[:n].astype(np.float32)

def add(buf, start_s, sig, gain=1.0, pan=0.0):
    """Mix mono sig into stereo buf at start_s with constant-power pan (-1..1)."""
    i0 = int(start_s * SR)
    if i0 >= len(buf): return
    n = min(len(sig), len(buf) - i0)
    if n <= 0: return
    th = (pan + 1) * math.pi / 4
    buf[i0:i0 + n, 0] += sig[:n] * gain * math.cos(th)
    buf[i0:i0 + n, 1] += sig[:n] * gain * math.sin(th)

def lp_sweep(x, fc0, fc1):
    """Crude time-varying lowpass by crossfading two filtered versions."""
    a = fft_filter(x, hi=fc0, slope=1.5); b = fft_filter(x, hi=fc1, slope=1.5)
    t = np.linspace(0, 1, len(x), dtype=np.float32)
    return a * (1 - t) + b * t

# ------------------------------------------------------------------ instruments
def pad_note(freq, dur, detune=0.004, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    sig = np.zeros(n, dtype=np.float32)
    for k, amp in ((1, 1.0), (2, 0.35 * bright), (3, 0.16 * bright), (4, 0.06 * bright)):
        for dt in (-detune, 0.0, detune):
            sig += amp / 3.0 * np.sin(2 * math.pi * freq * (1 + dt) * k * t + rng.uniform(0, 6.28)).astype(np.float32)
    sig *= (1.0 + 0.06 * np.sin(2 * math.pi * 0.21 * t)).astype(np.float32)
    return sig * env_adsr(n, min(1.2, dur * 0.35), 0.3, 0.8, min(1.5, dur * 0.4))

def bell(freq, dur=1.6, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    sig = (np.sin(2 * math.pi * freq * t) + 0.45 * np.sin(2 * math.pi * freq * 2.01 * t) * np.exp(-t * 5) + 0.22 * np.sin(2 * math.pi * freq * 3.02 * t) * np.exp(-t * 8))
    return (sig * np.exp(-t * 2.6) * amp).astype(np.float32) * env_adsr(n, 0.004, 0.05, 0.95, 0.1)

def bass(freq, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    sig = np.sin(2 * math.pi * freq * t) + 0.3 * np.sin(2 * math.pi * freq * 2 * t) + 0.12 * np.sign(np.sin(2 * math.pi * freq * t)) * 0.3
    return (sig * env_adsr(n, 0.05, 0.2, 0.85, 0.25)).astype(np.float32)

def kick(dur=0.5, f0=95.0, f1=38.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 9)).astype(np.float32)

def whoosh(dur=1.0, f0=300, f1=3500, seed=1):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = noise(n, seed)
    sw = lp_sweep(nz, f0, f1)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return (sw * e).astype(np.float32)

def shimmer(dur=1.5, base=1800.0, seed=2):
    r = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    sig = np.zeros(n, dtype=np.float32)
    for i in range(10):
        f = base * (1 + i * 0.37 + r.uniform(-0.05, 0.05))
        sig += np.sin(2 * math.pi * f * t + r.uniform(0, 6.28)).astype(np.float32) * (0.5 + 0.5 * np.sin(2 * math.pi * r.uniform(3, 9) * t)).astype(np.float32)
    return sig / 10.0 * np.exp(-t * (2.2 / dur))

def growl(dur=1.2, f0=62.0, seed=3, rough=26.0):
    r = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    glide = 1.0 + 0.22 * np.sin(2 * math.pi * 0.9 * t - 1.2) - 0.18 * (t / dur)
    vib = 1.0 + 0.05 * np.sin(2 * math.pi * 7.0 * t)
    f = f0 * glide * vib
    ph = 2 * math.pi * np.cumsum(f) / SR
    sig = np.zeros(n, dtype=np.float32)
    for k in range(1, 26):
        sig += (np.sin(k * ph + r.uniform(0, 6.28)) / k ** 0.85).astype(np.float32)
    sig *= (0.55 + 0.45 * np.sin(2 * math.pi * rough * t + 0.6 * np.sin(2 * math.pi * 2.3 * t))).astype(np.float32)
    nz = fft_filter(noise(n, seed + 5), lo=180, hi=900, slope=1.2)
    sig = sig * 0.8 + nz * 0.55
    sig = fft_filter(sig, hi=1500, slope=1.2)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6
    return (sig * e).astype(np.float32)

def chirp(seed=4):
    r = np.random.default_rng(seed)
    out = []
    for _ in range(int(r.integers(2, 5))):
        n = int(r.uniform(0.05, 0.11) * SR); t = np.arange(n) / SR
        f0 = r.uniform(2300, 3600); f1 = f0 * r.uniform(1.15, 1.5)
        f = f0 + (f1 - f0) * (t / max(t[-1], 1e-3))
        out.append(np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        out.append(np.zeros(int(r.uniform(0.03, 0.09) * SR)))
    return np.concatenate(out).astype(np.float32)

def thud(seed=5, dur=0.22, lo=45, hi=220):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = fft_filter(noise(n, seed), lo=lo, hi=hi, slope=1.2)
    return (nz * np.exp(-t * 22) + 0.5 * kick(dur, 70, 42)).astype(np.float32)

# ------------------------------------------------------------------ music (original, procedural)
music = np.zeros((N, 2), dtype=np.float32)

def chord(start, dur, freqs, gain=1.0, bright=1.0, voices=3):
    for i, f in enumerate(freqs):
        sig = pad_note(f, dur, bright=bright)
        if voices >= 3:
            add(music, start, sig, gain * 0.22, pan=-0.55 + i * 0.55)
            add(music, start, sig[::-1] * 0 + pad_note(f, dur, detune=0.006, bright=bright), gain * 0.22, pan=0.55 - i * 0.55)
        else:
            add(music, start, sig, gain * 0.3, pan=0.0)

# A: awakening forest (0 - 20.6 s) D minor warm
A = [(0.0, 3.0, [146.83, 174.61, 220.00], 'Dm'), (3.0, 3.0, [116.54, 146.83, 174.61], 'Bb'),
     (6.0, 3.0, [130.81, 164.81, 196.00], 'C'), (9.0, 3.0, [110.00, 130.81, 164.81], 'Am'),
     (12.0, 3.0, [146.83, 174.61, 220.00], 'Dm'), (15.0, 2.9, [116.54, 146.83, 174.61], 'Bb'),
     (17.9, 2.7, [130.81, 164.81, 196.00], 'C')]
for st, d, fr, nm in A:
    chord(st, d + 0.6, fr, 0.75, 0.8)
    chord(st, d + 0.6, [fr[0] * 2, fr[2] * 2], 0.45, 0.5)          # airy octave layer
    add(music, st, bass(fr[0] / 2, d + 0.3), 0.42, 0.0)
# bell arpeggio motif
arp_notes = [587.33, 698.46, 880.0, 698.46, 587.33, 523.25, 698.46, 880.0, 1046.5, 880.0, 698.46, 587.33]
t_arp = 0.6
k = 0
while t_arp < 20.2:
    f = arp_notes[k % len(arp_notes)]
    add(music, t_arp, bell(f * (2 if (k // 4) % 2 else 1), 1.8), 0.10, pan=0.35 * math.sin(k * 1.3))
    t_arp += 0.66; k += 1

# B: night forest / Ember Beast (20.6 - 31.9 s) tense drone
chord(20.6, 6.2, [73.42, 77.78, 110.0], 0.85, 0.35, 3)              # D2 + F2 clash
chord(20.6, 6.2, [146.83], 0.35, 0.2)
add(music, 20.6, bass(36.71, 6.0), 0.55, 0.0)
chord(26.4, 5.6, [87.31, 103.83, 130.81], 0.9, 0.45, 3)             # F minor lift for the barrier
chord(26.4, 5.6, [174.61, 207.65], 0.4, 0.5)
add(music, 26.4, bass(43.65, 5.3), 0.55, 0.0)
for i in range(8):                                                  # heartbeat under the beast
    add(music, 20.9 + i * 0.74, kick(0.42, 80, 36), 0.34, 0.0)
    add(music, 21.12 + i * 0.74, kick(0.35, 65, 34), 0.20, 0.0)
for i in range(7):
    add(music, 26.7 + i * 0.72, kick(0.38, 85, 38), 0.30, 0.0)

# C: hooded watcher (31.9 - 35.5 s) high mysterious chord
chord(31.85, 3.9, [220.0, 261.63, 329.63, 493.88], 0.72, 0.5, 3)
add(music, 31.85, bass(55.0, 3.6), 0.4, 0.0)
for i, f in enumerate([1318.5, 987.77, 1174.66]):
    add(music, 32.3 + i * 0.85, bell(f, 2.2), 0.08, pan=-0.4 + i * 0.4)

# D: dawn over Astoria (35.5 - 42.5 s) D major hope
D = [(35.45, 2.3, [146.83, 185.0, 220.0, 293.66]), (37.6, 2.3, [98.0, 123.47, 146.83, 196.0]),
     (39.75, 2.75, [110.0, 138.59, 164.81, 220.0])]
for st, d, fr in D:
    chord(st, d + 0.8, fr, 0.95, 1.1, 3)
    add(music, st, bass(fr[0] / 2, d + 0.4), 0.5, 0.0)
for i, f in enumerate([587.33, 739.99, 880.0, 1174.66, 880.0, 739.99, 587.33, 880.0, 1174.66, 1479.98]):
    add(music, 35.6 + i * 0.48, bell(f, 2.4), 0.11, pan=0.4 * math.sin(i * 1.1))
add(music, 40.9, bell(1174.66, 3.0), 0.14); add(music, 41.4, bell(1479.98, 3.0), 0.12)

# ------------------------------------------------------------------ ambience + SFX
sfx = np.zeros((N, 2), dtype=np.float32)

# forest day ambience 0 - 20.6
n_day = int(20.9 * SR)
amb = fft_filter(noise(n_day, 21), lo=250, hi=2600, slope=1.0)
t = np.arange(n_day) / SR
amb *= (0.55 + 0.25 * np.sin(2 * math.pi * 0.11 * t) + 0.12 * np.sin(2 * math.pi * 0.31 * t)).astype(np.float32)
fade_in = np.minimum(1.0, t / 1.2); fade_out = np.clip((20.9 - t) / 1.4, 0, 1)
amb *= (fade_in * fade_out).astype(np.float32)
add(sfx, 0.0, amb, 0.105, -0.2); add(sfx, 0.0, np.roll(amb, 9000), 0.085, 0.3)
r = np.random.default_rng(31)
tb = 1.1
while tb < 20.0:
    c = chirp(int(r.integers(1, 999)))
    add(sfx, tb, c, 0.055, r.uniform(-0.8, 0.8))
    tb += r.uniform(1.1, 2.6)
# soft leaf rustle
for i in range(6):
    add(sfx, 0.8 + i * 3.2, whoosh(1.6, 600, 2400, 40 + i), 0.05, r.uniform(-0.5, 0.5))

# night wind 20.6 - 35.5
n_night = int(15.2 * SR)
w = fft_filter(noise(n_night, 51), lo=70, hi=600, slope=1.3)
t = np.arange(n_night) / SR
w *= (0.6 + 0.3 * np.sin(2 * math.pi * 0.09 * t + 0.4) + 0.15 * np.sin(2 * math.pi * 0.23 * t)).astype(np.float32)
w *= (np.minimum(1, t / 1.2) * np.clip((15.2 - t) / 1.2, 0, 1)).astype(np.float32)
add(sfx, 20.5, w, 0.16, -0.3); add(sfx, 20.5, np.roll(w, 13000), 0.13, 0.3)
# dawn breeze 35.4 - 42.5
n_dawn = int(7.1 * SR)
w2 = fft_filter(noise(n_dawn, 61), lo=180, hi=1500, slope=1.1)
t = np.arange(n_dawn) / SR
w2 *= (0.6 + 0.25 * np.sin(2 * math.pi * 0.13 * t)).astype(np.float32) * (np.minimum(1, t / 1.0) * np.clip((7.1 - t) / 1.0, 0, 1)).astype(np.float32)
add(sfx, 35.4, w2, 0.085, 0.2); add(sfx, 35.4, np.roll(w2, 7000), 0.075, -0.25)
for tb in (36.3, 38.1, 40.0, 41.6):
    add(sfx, tb, chirp(int(tb * 10)), 0.045, r.uniform(-0.7, 0.7))

# S01: waking up - soft movement, cloth rustle
add(sfx, 1.3, whoosh(1.0, 250, 900, 71), 0.06, 0.0)
# S03: Seraphina descends (magic activation) 5.9 - 7.0 s
sweep = np.sin(2 * math.pi * np.cumsum(np.linspace(180, 1400, int(1.3 * SR))) / SR).astype(np.float32) * env_adsr(int(1.3 * SR), 0.35, 0.2, 0.7, 0.4)
add(sfx, 5.85, sweep, 0.115, 0.0)
add(sfx, 6.15, shimmer(2.4, 1900, 11), 0.16, 0.1)
add(sfx, 5.90, whoosh(1.4, 400, 5000, 72), 0.16, 0.0)
add(sfx, 6.55, thud(73, 0.5, 50, 180), 0.22, 0.0)                    # arrival on the ground
# S04/S05: gentle magic hum
hum_n = int(6.4 * SR); t = np.arange(hum_n) / SR
hum = (np.sin(2 * math.pi * 196 * t) + 0.5 * np.sin(2 * math.pi * 392 * t + 0.4 * np.sin(2 * math.pi * 0.8 * t))) * (0.6 + 0.4 * np.sin(2 * math.pi * 0.5 * t))
add(sfx, 8.35, (hum * env_adsr(hum_n, 0.5, 0.4, 0.8, 0.8)).astype(np.float32), 0.05, -0.15)
# S06: status window open (chime + data shimmer)
add(sfx, 15.0, bell(1318.5, 1.8), 0.13, -0.25); add(sfx, 15.12, bell(1760.0, 1.8), 0.11, -0.1)
add(sfx, 15.3, shimmer(1.2, 2600, 15), 0.10, -0.25)
for i in range(6):
    add(sfx, 15.55 + i * 0.29, bell(1567.98 * (1 + 0.06 * i), 0.35), 0.055, -0.3)
# cut whooshes at scene changes
for tcut in (3.73, 20.7, 23.95, 31.9, 35.52, 41.45):
    add(sfx, tcut - 0.25, whoosh(0.55, 500, 3200, int(tcut * 100)), 0.11, 0.0)
# S08: beast emerges - heavy steps + growl + embers crackle
for i in range(7):
    add(sfx, 21.1 + i * 0.62, thud(80 + i, 0.30, 35, 150), 0.36 + 0.02 * i, -0.15 + 0.05 * i)
add(sfx, 22.25, growl(1.15, 58, 81), 0.42, 0.15)
add(sfx, 23.55, growl(0.9, 66, 82), 0.34, 0.1)
# ember crackle
for i in range(26):
    tc = 20.9 + i * 0.55 + r.uniform(-0.2, 0.2)
    n = int(0.03 * SR)
    click = (noise(n, 100 + i) * np.exp(-np.arange(n) / (0.006 * SR))).astype(np.float32)
    add(sfx, tc, click, r.uniform(0.05, 0.13), r.uniform(-0.2, 0.5))
# S09: growls
add(sfx, 24.7, growl(1.5, 52, 83), 0.5, 0.1)
add(sfx, 25.7, thud(84, 0.4, 32, 130), 0.4, 0.1)
# S10: barrier activation - charge, impact, shield hum
ch_n = int(0.9 * SR); t = np.arange(ch_n) / SR
charge = np.sin(2 * math.pi * np.cumsum(140 + 520 * (t / 0.9) ** 2) / SR).astype(np.float32) * (t / 0.9) ** 1.5
add(sfx, 25.75, charge, 0.14, 0.0)
add(sfx, 26.6, thud(85, 0.7, 45, 160), 0.5, 0.0)
add(sfx, 26.6, shimmer(2.6, 1500, 17), 0.22, 0.0)
add(sfx, 26.55, whoosh(0.9, 500, 6000, 86), 0.24, 0.0)
sh_n = int(4.6 * SR); t = np.arange(sh_n) / SR
shield = (np.sin(2 * math.pi * 110 * t) * 0.6 + np.sin(2 * math.pi * 220.5 * t + 0.3 * np.sin(2 * math.pi * 3.1 * t)) * 0.3 + fft_filter(noise(sh_n, 87), lo=300, hi=2200, slope=1.2) * 0.22)
shield *= (0.65 + 0.35 * np.sin(2 * math.pi * 1.3 * t)).astype(np.float32) * env_adsr(sh_n, 0.2, 0.3, 0.85, 0.9)
add(sfx, 26.65, shield.astype(np.float32), 0.15, 0.0)
# S11: Mana Sense pulses
for tp in (29.15, 30.2, 30.85):
    add(sfx, tp, thud(90 + int(tp), 0.6, 40, 150), 0.34, 0.0)
    add(sfx, tp, whoosh(0.9, 700, 7000, 91 + int(tp)), 0.16, 0.0)
    add(sfx, tp, shimmer(1.4, 2400, 19), 0.12, 0.0)
add(sfx, 30.3, growl(0.8, 74, 92), 0.28, 0.25)                     # beast yelp-recoil
for i in range(6):
    add(sfx, 30.3 + i * 0.34, thud(93 + i, 0.22, 45, 170), 0.22 - 0.025 * i, 0.35)
# S12: hooded voice bed - low windy whisper tone + distant bells
add(sfx, 31.6, whoosh(1.2, 200, 1200, 94), 0.08, 0.0)
add(sfx, 32.0, growl(1.4, 44, 95, rough=11.0), 0.14, 0.0)
# torch crackle S12
for i in range(12):
    n = int(0.025 * SR)
    add(sfx, 31.9 + i * 0.14 + r.uniform(-0.03, 0.03), (noise(n, 200 + i) * np.exp(-np.arange(n) / (0.005 * SR))).astype(np.float32), r.uniform(0.04, 0.1), r.uniform(-0.5, 0.5))
# S13: beast flees
add(sfx, 34.0, growl(1.0, 70, 96), 0.30, 0.3)
for i in range(4):
    add(sfx, 34.45 + i * 0.22, thud(97 + i, 0.2, 50, 190), 0.2 - 0.04 * i, 0.3 + 0.08 * i)
add(sfx, 34.75, whoosh(1.2, 300, 2500, 98), 0.12, 0.2)
add(sfx, 34.0, shimmer(1.4, 1700, 23), 0.10, -0.3)                 # barrier dissolving
# S14: magic circle at Seraphina's feet
add(sfx, 35.6, shimmer(1.2, 2000, 24), 0.08, 0.0)
# S15: resolve accent
add(sfx, 39.9, thud(110, 0.5, 50, 160), 0.16, 0.0)
add(sfx, 39.9, bell(880.0, 2.0), 0.08, 0.1)
# S16: title card stinger
add(sfx, 41.5, thud(111, 0.8, 55, 170), 0.34, 0.0)
add(sfx, 41.5, bell(587.33, 2.6), 0.14, -0.2); add(sfx, 41.52, bell(880.0, 2.6), 0.12, 0.2); add(sfx, 41.56, bell(1174.66, 2.6), 0.10, 0.0)

# ------------------------------------------------------------------ mix
mix = music * 0.62 + sfx * 0.9
# duck music under dialogue
for t0, a, g, who in voice_tracks:
    t1 = t0 + len(a) / SR
    i0 = max(0, int((t0 - 0.12) * SR)); i1 = min(N, int((t1 + 0.12) * SR))
    if i1 > i0:
        mix[i0:i1] *= 0.62
for t0, a, g, who in voice_tracks:
    add(mix, t0 + 0.02, a, g * 1.05, 0.0)
# master: gentle soft-clip + normalize
peak = float(np.max(np.abs(mix)))
mix = np.tanh(mix / max(peak, 1e-6) * 1.15) / np.tanh(1.15)
mix *= 0.92
# final fades
fi = int(0.25 * SR); fo = int(0.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]

def write_wav(path, data, sr=SR):
    d = np.clip(data, -1, 1)
    pcm = (d * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(pcm.shape[1] if pcm.ndim > 1 else 1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

out_wav = os.path.join(ADIR, 'reborn_ep01_audio.wav')
write_wav(out_wav, mix)
print('WROTE', out_wav, 'duration', len(mix) / SR, 'peak', float(np.max(np.abs(mix))))
