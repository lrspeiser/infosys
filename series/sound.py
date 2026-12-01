"""Reusable house sound effects adapted from the original GPS soundtrack.

No external audio or paid API. Motions are scored with the same family of
band-limited paper noise, decaying wood thumps and mechanical clicks.
"""
import numpy as np

SR = 48000
# After the last word: the book shuts, then stands back up on the opening shot (the loop).
CLOSE_AFTER, CLOSE_LEN, STAND_GAP, STAND_LEN, END_HOLD = .20, .62, .06, .77, .20


def closing(timeline):
    """(close starts, closed, stand starts, stood, film ends) from the last word's end."""
    c0 = timeline[-1]["end"] + CLOSE_AFTER
    c1 = c0 + CLOSE_LEN
    s0 = c1 + STAND_GAP
    s1 = s0 + STAND_LEN
    return c0, c1, s0, s1, s1 + END_HOLD


def mix_effects(data, timeline, ep_id, scenes):
    rng = np.random.default_rng(11+ep_id)
    fx = np.zeros(len(data),dtype=np.float32)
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

    whoosh(.80,.60,.16,200,1800)
    thump(1.40,1.,48)
    whoosh(1.55,1.,.25,300,5000)
    pop(2.15,.28)
    for i,s in enumerate(timeline):
        t = s["t0"]
        if i:
            whoosh(t,.62,.22)
            pop(t+.45,.24)
        at = max(s["start"]+.6,t+2.65 if i==0 else t+.8)
        if at+.5<s["end"]:
            pop(at,.18)            # a pull-tab piece standing up
            click(at+.20,.10)
    c0, c1, s0, s1, _ = closing(timeline)
    whoosh(c0,.68,.20)
    thump(c1+.06,.75,48)
    click(s1-.05,.10)
    data += (fx*.16)[:,None]
    return data
