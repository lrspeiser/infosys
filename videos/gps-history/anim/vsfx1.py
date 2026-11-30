"""Soundtrack for the vertical scene 1 (vscene1.py): voice, effects and the start of the music.

Writes vscene1.wav (48 kHz stereo). Same mix as film_sfx.py: effects and music duck under the voice.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

import vscene1 as vs

SR = 48000
HERE = Path(__file__).resolve().parent
DUR = vs.DUR
N = int(SR * DUR)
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


def twang(t, gain=0.2):
    put(fx, t, tone(0.9, 196, decay=4.5, harm=0.4) + 0.5 * tone(0.9, 294, decay=5.5), gain)


def read_wav(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768


# ---------------------------------------------------------------- effects, at the moments in vscene1.py
whoosh(0.0, 0.25, 0.10, 2500, 8000)                  # Sputnik slides out of the pages
beep(0.10, 860, 0.16, 0.30)                          # ...and beeps
whoosh(0.50, 0.2, 0.08, 2500, 8000)                  # ...and ducks back in
whoosh(0.80, 0.6, 0.16, 200, 1800)                   # the book tips back
thump(vs.T_LAND, 1.0, 48)                            # and lands
n = int(0.5 * SR)
put(fx, vs.T_LAND + 0.02, band_noise(n, 2000, 9000) * np.exp(-np.arange(n) / SR * 9), 0.12)   # paper flecks
whoosh(vs.T_OPEN0, 1.0, 0.25, 300, 5000)             # the upper page lifts
for t0 in (2.15, 2.42):
    pop(t0, 0.28)                                    # the Earth and the clouds lock upright
whoosh(2.55, 0.5, 0.16, 400, 3000)                   # the banner drops
twang(3.12, 0.2)
whoosh(2.85, 0.9, 0.12, 200, 1500)                   # the moon swings in
for k, f in enumerate((1568, 2093, 2637)):
    put(fx, 3.2 + 0.16 * k, tone(0.5, f, decay=9, harm=0.1), 0.06)   # the ring swings up and catches
n = int(1.1 * SR)
put(fx, vs.T_LIFT0, (band_noise(n, 30, 280) + 0.3 * band_noise(n, 2000, 7000) * (rng.random(n) > 0.9)) * env(n, 0.12, 0.6), 0.6)
n = int(0.09 * SR)
tt = np.arange(n) / SR
put(fx, vs.T_SEP, np.sin(2 * np.pi * (900 - 5000 * tt) * tt) * np.exp(-tt * 40), 0.45)      # the nose cone pops
n = int(1.0 * SR)
tt = np.arange(n) / SR
put(fx, vs.T_SEP + 0.03, np.sin(2 * np.pi * np.cumsum(260 + 520 * tt + 25 * np.sin(2 * np.pi * 9 * tt)) / SR) * np.sin(np.linspace(0, np.pi, n)), 0.08)
for t0 in (6.05, 6.15, 6.25, 6.35):
    click(t0, 0.12)                                  # the antennas click out
beep(7.30, 840, 0.3, 0.5)
beep(7.80, 840, 0.3, 0.5)

# ---------------------------------------------------------------- narration
for st, m in vs.LINES:
    put(vo, st, read_wav(HERE / "vo" / m["file"]), 1.0)

# ---------------------------------------------------------------- music: the opening of "Tracing the Sky", in at once
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "music" / "tracing-the-sky.mp3"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
music = np.frombuffer(pcm, dtype=np.float32).reshape(-1, 2).astype(float)[:N]
bed = np.zeros((N, 2))
bed[:len(music)] = music
ramp = np.ones(N)
a, r = int(0.25 * SR), int(0.6 * SR)
ramp[:a] = np.linspace(0, 1, a)
ramp[N - r:] = np.linspace(1, 0, r)
bed *= (ramp * 0.70)[:, None]

# duck the effects and the music under the voice (fast attack, slow release)
hop = SR // 200
act = np.array([np.abs(vo[i:i + hop]).max() > 0.02 for i in range(0, N, hop)], dtype=float)
duck_c = np.zeros_like(act)
g = 0.0
for i, x in enumerate(act):
    k = 1 - np.exp(-1 / (200 * (0.06 if x > g else 0.45)))
    g += (x - g) * k
    duck_c[i] = g
duck = np.repeat(duck_c, hop)[:N]
vo *= 0.85 / (np.abs(vo).max() + 1e-9)
fx *= 0.45 / (np.abs(fx).max() + 1e-9)
mono = vo + fx * (1 - 0.5 * duck)
mix = np.stack([mono, mono], axis=1) + bed * (1 - 0.55 * duck)[:, None]
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
with wave.open(str(HERE / "vscene1.wav"), "w") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(f"wrote vscene1.wav {N / SR:.2f} s, stereo")
