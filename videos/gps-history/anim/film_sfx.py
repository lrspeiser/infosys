"""Soundtrack for the whole film, timed to film.py. Writes film.wav (48 kHz mono).

The narration lines (vo/*.wav) sit at their places in film.SCENES. Under them: page turns,
paper pops, mechanisms (ratchets, cranks, stamps, wire glints), Sputnik's beeps (sliding in
pitch in the Doppler scene), the sea and sonar, the satellites clicking into orbit, and the
book closing at the end. Effects duck under the voice.
"""
import math
import wave
from pathlib import Path

import numpy as np

import film
from film import SCENES, Ctx

SR = 48000
HERE = Path(__file__).resolve().parent
N = int(SR * (film.DUR + 0.2))
rng = np.random.default_rng(11)
fx = np.zeros(N)
vo = np.zeros(N)


def band_noise(n, lo, hi):
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-9)


def put(buf, t, x, gain):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = min(len(buf), i + len(x))
    buf[max(i, 0):j] += gain * x[max(0, -i): j - i]


def env(n, a, r):
    e = np.ones(n)
    a, r = max(1, int(a * SR)), max(1, int(r * SR))
    e[:a] = np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def tone(dur, freq, decay=0.0, harm=0.25):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * tt) + harm * np.sin(2 * np.pi * 3 * freq * tt)
    return x * (np.exp(-tt * decay) if decay else 1.0)


def beep(t, freq=840, dur=0.28, gain=0.4):
    put(fx, t, tone(dur, freq) * env(int(dur * SR), 0.01, 0.03), gain)


def pop(t, gain=0.25):
    n = int(0.32 * SR)
    put(fx, t, band_noise(n, 800, 7000) * np.sin(np.linspace(0, np.pi, n)) ** 1.5, gain)


def click(t, gain=0.12, lo=2500):
    n = int(0.05 * SR)
    put(fx, t, band_noise(n, lo, 9000) * np.exp(-np.arange(n) / SR * 70), gain)


def whoosh(t, dur=0.7, gain=0.22, lo=300, hi=4000):
    n = int(dur * SR)
    put(fx, t, band_noise(n, lo, hi) * np.sin(np.linspace(0, np.pi, n)) ** 2, gain)


def thump(t, gain=0.8, f=50):
    n = int(0.6 * SR)
    tt = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7) + 0.6 * band_noise(n, 40, 500) * np.exp(-tt * 18), gain)


def plink(t, gain=0.2):
    put(fx, t, tone(0.6, 1568, decay=7, harm=0.15) + 0.5 * tone(0.6, 2349, decay=9, harm=0.0), gain)


def twang(t, gain=0.2):
    put(fx, t, tone(0.9, 196, decay=4.5, harm=0.4) + 0.5 * tone(0.9, 294, decay=5.5), gain)


def read_wav(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768


# ---------------------------------------------------------------- scene 1 (same moments as scene1.py)
beep(0.40, 860, 0.16, 0.18)
thump(1.84, 1.0, 48)
whoosh(2.0, 0.8, 0.25, 300, 5000)
for t0 in (2.85, 3.12):
    pop(t0, 0.28)
whoosh(3.05, 0.5, 0.18, 400, 3000)
twang(3.55, 0.22)
whoosh(3.25, 0.9, 0.14, 200, 1500)
for k, f in enumerate((1568, 2093, 2637)):
    put(fx, 3.4 + 0.18 * k, tone(0.5, f, decay=9, harm=0.1), 0.06)
for t0 in (3.5, 3.6):
    whoosh(t0, 0.6, 0.16, 1200, 6000)
n = int(1.7 * SR)
put(fx, 4.18, (band_noise(n, 30, 280) + 0.3 * band_noise(n, 2000, 7000) * (rng.random(n) > 0.9)) * env(n, 0.12, 0.6), 0.6)
n = int(0.09 * SR)
tt = np.arange(n) / SR
put(fx, 5.8, np.sin(2 * np.pi * (900 - 5000 * tt) * tt) * np.exp(-tt * 40), 0.45)
n = int(1.0 * SR)
tt = np.arange(n) / SR
put(fx, 5.85, np.sin(2 * np.pi * np.cumsum(260 + 520 * tt + 25 * np.sin(2 * np.pi * 9 * tt)) / SR) * np.sin(np.linspace(0, np.pi, n)), 0.08)
for t0 in (6.8, 6.9, 7.0, 7.1):
    click(t0, 0.12)
beep(8.05, 840, 0.3, 0.5)
beep(8.55, 840, 0.3, 0.5)

# ---------------------------------------------------------------- page turns
for k in range(2, 9):
    s = SCENES[k]
    for j in range(s["pages"]):
        a0 = s["turn"] + 0.24 * j
        whoosh(a0, film.TURN, 0.3 if s["pages"] == 1 else 0.22, 500, 6000)
        click(a0 + film.TURN - 0.05, 0.18, 800)

# ---------------------------------------------------------------- scenes 2-8 (times from each scene's own clock)
for k in range(2, 9):
    s, c = SCENES[k], Ctx(k)
    T0 = s["t0"]
    L, E = c.L, c.E

    def at(x):
        return T0 + x

    pop(at(0.05), 0.24)                                   # the sky panel stands up
    if k == 2:
        pop(at(0.2), 0.18)
        pop(at(0.4), 0.24)
        for j in range(8):
            click(at(1.0 + 0.09 * j), 0.1, 1800)          # mast telescoping up
        whoosh(at(0.25), 0.5, 0.14, 400, 3000)
        twang(at(0.95), 0.16)
        pop(at(L[1] - 0.3), 0.24)
        pop(at(L[1] + 0.3), 0.14)
        pop(at(L[1] + 0.6), 0.14)
        pop(at(L[2] - 0.5), 0.2)
        for j in range(11):
            click(at(L[2] + 0.12 + 0.1 * j), 0.11, 2000)  # dial ratchet
        tb = 1.0
        while tb < c.D:
            beep(at(tb), 900, 0.12, 0.07 if tb < L[2] + 1.2 else 0.2)
            tb += 0.85
    if k == 3:
        pop(at(0.15), 0.24)
        pop(at(0.45), 0.2)
        mid = L[0] + 2.5
        tb = L[0]
        while tb < L[3] + 0.4:
            f = 900 - 260 * math.tanh((tb - mid) / 0.75)
            beep(at(tb), f, 0.16, 0.24)
            tb += 0.42
        whoosh(at(L[1] - 0.15), 0.5, 0.14, 400, 3000)
        twang(at(L[1] + 0.45), 0.16)
        whoosh(at(L[2] - 0.1), 1.2, 0.12, 2000, 8000)     # paper strip unrolling
        plink(at(L[3] + 0.9), 0.22)
    if k == 4:
        pop(at(0.1), 0.2)
        pop(at(0.3), 0.18)
        whoosh(at(0.55), 0.8, 0.12, 2000, 8000)
        pop(at(L[0]), 0.26)
        whoosh(at(L[1] - 0.3), 0.4, 0.2, 1500, 7000)      # the speech bubble flutters open
        whoosh(at(L[1] + 0.55), 0.9, 0.2, 300, 2500)      # the banner flips over
        pop(at(L[2] - 0.45), 0.22)
        pop(at(L[2] - 0.2), 0.2)
        whoosh(at(L[2] + 0.2), 1.3, 0.12, 2000, 8000)
        pop(at(L[3] + 0.15), 0.16)
        plink(at(L[3] + 1.3), 0.22)
        tb = 1.0
        while tb < c.D:
            beep(at(tb), 840, 0.12, 0.08)
            tb += 1.0
    if k == 5:
        n = int((c.D + 0.6) * SR)
        tt = np.arange(n) / SR
        swell = band_noise(n, 60, 900) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.42 * tt)) * env(n, 0.5, 0.5)
        put(fx, at(-0.3), swell, 0.22)
        for j in range(4):
            pop(at(0.08 * j), 0.16)
        n = int(1.0 * SR)
        put(fx, at(L[1] - 0.25), band_noise(n, 80, 1200) * np.sin(np.linspace(0, np.pi, n)) ** 2, 0.3)
        whoosh(at(L[1] + 0.9), 0.5, 0.12, 1500, 6000)
        for tp in (L[1] + 1.5, L[2] + 0.7):
            put(fx, at(tp), tone(1.4, 1350, decay=3.2, harm=0.05), 0.2)       # sonar ping
            put(fx, at(tp + 0.45), tone(1.0, 1350, decay=4.5, harm=0.05), 0.07)
        for j in range(14):
            click(at(L[2] - 0.2 + 0.11 * j), 0.07, 2500)  # compass needle rattling
    if k == 6:
        pop(at(0.05), 0.26)
        for j, f in enumerate((1568, 2093, 2637, 3136)):
            put(fx, at(0.6 + 0.15 * j), tone(0.5, f, decay=9, harm=0.1), 0.06)
        for j in range(3):
            click(at(L[1] + 0.15 + 0.3 * j + 0.4), 0.2, 1500)
        for j in range(5):
            click(at(L[2] + 0.75 + 0.14 * j), 0.12, 3000)
        whoosh(at(L[2] - 0.15), 0.6, 0.2, 200, 2000)
        thump(at(L[2] + 0.45), 0.75, 70)                  # the stamp strikes
    if k == 7:
        pop(at(0.05), 0.24)
        for j, f in enumerate((1568, 1760, 2093, 2349, 2637, 3136)):
            put(fx, at(0.4 + 0.1 * j), tone(0.4, f, decay=10, harm=0.1), 0.05)
        for i in range(31):
            click(at(L[1] + 0.05 + i * 0.068 + 0.12), 0.08, 2500)
        whoosh(at(L[2] - 0.3), 0.6, 0.18, 300, 3000)
        pop(at(L[2] - 0.05), 0.28)
        plink(at(L[2] + 1.1), 0.25)
        put(fx, at(L[2] + 1.15), tone(1.2, 1046, decay=3, harm=0.1) + 0.6 * tone(1.2, 1318, decay=3, harm=0.0), 0.12)
    if k == 8:
        pop(at(0.05), 0.22)
        pop(at(0.25), 0.22)
        tb = 0.8
        c0 = E[0] + 0.25
        while tb < c0:
            beep(at(tb), 840, 0.12, 0.1)
            tb += 0.85
        whoosh(at(c0), 0.5, 0.18, 300, 3000)
        whoosh(at(c0 + 0.45), 0.8, 0.25, 300, 5000)
        thump(at(c0 + 1.25), 0.9, 48)
        for tb in (c0 + 1.25 + 1.1, c0 + 1.25 + 2.0):
            beep(at(tb), 840, 0.26, 0.4)

# ---------------------------------------------------------------- narration
# scene 1's lines are spaced out over its animation; every other scene plays its read as one
# continuous recording, so there are no joins inside a scene at all
META = {m["file"]: m for m in film.VO}
placed = set()
for st, dur, txt, fname in film.ALL_LINES:
    m = META[fname]
    if m.get("scene_file") and m["scene"] != 1:
        if m["scene"] not in placed:
            put(vo, st, read_wav(HERE / "vo" / m["scene_file"]), 0.95)
            placed.add(m["scene"])
    else:
        put(vo, st, read_wav(HERE / "vo" / fname), 0.95)

# ---------------------------------------------------------------- music bed
# "Tracing the Sky", made with ElevenLabs' music generator. Its ending lines up with the film's.
import subprocess
MUSIC = HERE / "music" / "tracing-the-sky.mp3"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(MUSIC), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
music = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(float)
bed = np.zeros((N, 2))
start = int((film.DUR - len(music) / SR) * SR)      # negative: trim the head; positive: start later
src = music[max(0, -start):]
dst0 = max(0, start)
m = min(len(src), N - dst0)
bed[dst0:dst0 + m] = src[:m]
ramp = np.ones(N)
fi, fo = int(1.2 * SR), int(1.2 * SR)
ramp[dst0:dst0 + fi] = np.linspace(0, 1, fi)
end = int(film.DUR * SR)
ramp[end - fo:end] *= np.linspace(1, 0, fo)
ramp[end:] = 0
bed *= (ramp * 0.70)[:, None]

# duck the music and the effects under the voice (fast attack, slow release)
ctl_rate = 200
hop = SR // ctl_rate
frames = len(vo) // hop
energy = np.abs(vo[: frames * hop]).reshape(frames, hop).max(axis=1)
active = (energy > 0.02).astype(float)
g = np.zeros(frames)
lvl = 0.0
for j in range(frames):
    target = active[j]
    k = 1 - np.exp(-1 / (ctl_rate * (0.06 if target > lvl else 0.45)))
    lvl += (target - lvl) * k
    g[j] = lvl
duck = np.interp(np.arange(N), np.arange(frames) * hop, g)

# the voice leads; effects and music sit under it
vo *= 0.85 / (np.abs(vo).max() + 1e-9)
fx *= 0.45 / (np.abs(fx).max() + 1e-9)
under = 1 - 0.5 * duck
music_gain = 1 - 0.55 * duck
mono = vo + fx * under
mix = np.stack([mono, mono], axis=1) + bed * music_gain[:, None]
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
path = HERE / "film.wav"
with wave.open(str(path), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", path, round(len(mix) / SR, 2), "s, stereo, music from", round(dst0 / SR, 2), "s")
