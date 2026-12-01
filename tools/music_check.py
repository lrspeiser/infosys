#!/usr/bin/env python3
"""Measure ElevenLabs music takes against an episode's real scene times and pick one.

The music generator follows the brief's time marks only loosely, so ask for four takes and
measure them here. For each take this prints, per spread: loudness, brightness and note density,
then checks for dropouts (silent gaps while the film runs) and for fading out before the last
spread ends, and says which take fits best. Listen to the winner before building.

  python3 tools/music_check.py 1 take_a.mp3 take_b.mp3 take_c.mp3 take_d.mp3

Needs the narration recorded first (`series_video.py voice <episode>`): the scene times come from it.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import series_video as sv  # noqa: E402
from series.sound import closing  # noqa: E402

SR = 22050


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4")


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)


def measure(x, segments, total):
    hop, win = 512, 2048
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop] * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(win, 1 / SR)
    t = np.arange(len(frames)) * hop / SR
    rms = np.sqrt((frames ** 2).mean(axis=1))
    bright = (mag * freqs).sum(1) / (mag.sum(1) + 1e-9)
    flux = np.r_[0, np.maximum(0, np.diff(np.log1p(mag), axis=0)).sum(1)]
    onset = flux > np.median(flux) + 2 * np.std(flux)
    onset = onset & ~np.r_[False, onset[:-1]]
    rows = []
    for a, b, name in segments:
        m = (t >= a) & (t < b)
        rows.append((a, b, name, 20 * np.log10(rms[m].mean() + 1e-9), float(np.median(bright[m])), onset[m].sum() / (b - a)))
    sec = [db(x[i * SR:(i + 1) * SR]) for i in range(int(len(x) / SR))]
    loud = np.median(sec)
    run_end = segments[-2][1]                      # the last spread ends (the book starts to close)
    dropouts = [i for i, v in enumerate(sec) if i + 1 <= run_end and v < loud - 18]
    last = max((i for i, v in enumerate(sec) if v > loud - 12), default=0) + 1
    k = int(run_end)
    hold = float(np.mean(sec[max(0, k - 2):k + 1])) - loud    # still playing as the book closes?
    return rows, dropouts, last, run_end, hold


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("episode")
    p.add_argument("takes", nargs="+", type=Path)
    a = p.parse_args()
    ep = sv.episode(a.episode)
    timeline, _ = sv.prepare(ep, no_music=True)
    c0, _, _, _, total = closing(timeline)
    bounds = [s["t0"] for s in timeline] + [c0, total]
    segments = [(bounds[i], bounds[i + 1], f"{i + 1} {s['label']}") for i, s in enumerate(ep["scenes"])]
    segments.append((c0, total, "closing"))
    print(f"Film length {total:.2f} s; the last spread ends at {c0:.2f} s")
    verdicts = []
    for path in a.takes:
        x = load(path)
        rows, dropouts, last, run_end, hold = measure(x, segments, total)
        print(f"\n{path.name}: {len(x) / SR:.2f} s, peak {20 * np.log10(np.abs(x).max() + 1e-9):.1f} dBFS")
        for s0, s1, name, lv, br, ns in rows:
            print(f"  {s0:5.1f}-{s1:5.1f} s  {name[:30]:30s} {lv:6.1f} dB  brightness {br:5.0f} Hz  notes/s {ns:4.1f}")
        problems = []
        if abs(len(x) / SR - total) > 0.5:
            problems.append(f"length {len(x) / SR:.1f} s, not {total:.1f} s")
        if dropouts:
            problems.append("drops out at " + ", ".join(f"{d} s" for d in dropouts[:4]))
        if last < run_end - 1:
            problems.append(f"fades out at {last} s, before the last spread ends ({run_end:.0f} s)")
        print("  " + ("PROBLEMS: " + "; ".join(problems) if problems else
                      f"OK: plays to {last} s; {hold:+.0f} dB against its usual level as the book closes"))
        verdicts.append((not problems, round(hold), rows[-2][4] - rows[0][4], path))
    # prefer the take that is still playing fully as the book closes, then the one that brightens most
    good = sorted([v for v in verdicts if v[0]], key=lambda v: (v[1], v[2]), reverse=True)
    print("\nBest fit: " + (good[0][3].name if good else "none; generate again with a clearer brief"))


if __name__ == "__main__":
    main()
