"""The whole film: eight scenes in the pop-up encyclopedia, joined by page turns.

Scene 1 comes from scene1.py. Scenes 2-8 are built here on the same 3D layout and pieces.
The timeline follows the narration lines in vo/lines.json: each scene's events are keyed to
the moments its lines start, so a new voice read (ElevenLabs) re-times everything.

  python3 film.py            write every frame to svgF/
  python3 film.py 12.5 30    write test frames for those times to svgFtest/
"""
import json
import math
import random
import re
import sys
from pathlib import Path

from PIL import ImageFont

import scene1 as s1
from scene1 import (INK, CREAM, RED, FONT, HEAD, BRASS, BRASS_D, LX, LY, BD_W, BD_H, CAP_FONT,
                    clamp01, prog, smooth, ease_in, ease_out, ease_io, back, lerp,
                    place, inplane, wire3d, facing, glue_tabs, strut, blob, star4, text)

mp = s1.mp
FPS = 30
W, H = 1920, 1080
DZ, PZ, PW, PD, CW, CY0, CY1 = s1.DZ, s1.PZ, s1.PW, s1.PD, s1.CW, s1.CY0, s1.CY1
HERE = Path(__file__).resolve().parent
OUT = HERE / "svgF"
VO = json.loads((HERE / "vo" / "lines.json").read_text())
TURN = 0.75
BANNER_FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Baskerville.ttc", 28, index=1)

EXTRA_DEFS = """
<linearGradient id="skySea" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="540">
  <stop offset="0" stop-color="#18263f"/><stop offset="0.7" stop-color="#3d5372"/><stop offset="1" stop-color="#8a7a7e"/></linearGradient>
<linearGradient id="skySpace" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="540">
  <stop offset="0" stop-color="#05070f"/><stop offset="1" stop-color="#16203c"/></linearGradient>
<radialGradient id="oceanG" cx="0.4" cy="0.38" r="0.7">
  <stop offset="0" stop-color="#5b8fb0"/><stop offset="1" stop-color="#2c5675"/></radialGradient>
<radialGradient id="glowB"><stop offset="0" stop-color="#5aa9ff" stop-opacity="0.8"/><stop offset="1" stop-color="#5aa9ff" stop-opacity="0"/></radialGradient>
<linearGradient id="screenG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eef1e4"/><stop offset="1" stop-color="#dfe6d2"/></linearGradient>
"""


def film_defs():
    return mp.defs().replace("</defs>", EXTRA_DEFS + "</defs>")


_uid = [0]


def uid(p="c"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def clip_above(art):
    """Hide whatever is below the page (z < 0) in an in-plane drawing."""
    i = uid("ab")
    return f'<clipPath id="{i}"><rect x="-5000" y="-5000" width="10000" height="5000"/></clipPath><g clip-path="url(#{i})">{art}</g>'


# ================================================================ timeline
def words_of(textline):
    out = []
    for w in textline.split():
        core = "".join(ch for ch in w if ch.isalnum())
        if core.isdigit():
            wt = 6
        elif core == "GPS":
            wt = 3
        else:
            groups = re.findall(r"[aeiouy]+", core.lower())
            wt = max(1, len(groups) - (1 if core.lower().endswith("e") and len(groups) > 1 else 0))
        out.append((w, wt))
    return out


SCENE1_STARTS = [1.95, 4.15, 6.2, 7.5]
HOLD = {2: 0.25, 3: 0.3, 4: 0.35, 5: 0.25, 6: 0.3, 7: 0.3}
CLOSE = 3.4


def turn_len(pages):
    return TURN + 0.24 * (pages - 1)


def build_timeline():
    by = {}
    for m in VO:
        by.setdefault(m["scene"], []).append(m)
    # scene 1's lines sit at fixed moments of its animation, nudged later only if a line would overlap
    s1_lines, prev_end = [], 0.0
    for st, m in zip(SCENE1_STARTS, by[1]):
        st = max(st, prev_end + 0.15)
        s1_lines.append((st, m["dur"], m["text"], m["file"]))
        prev_end = st + m["dur"]
    end1 = max(8.9, prev_end + 0.35)
    sc = {1: dict(turn=0.0, t0=0.0, end=end1, pages=1, lines=s1_lines)}
    prev = end1
    for k in range(2, 9):
        pages = 3 if k == 7 else 1
        tl = turn_len(pages)
        turn = prev
        t0 = turn + tl - 0.15
        st = turn + (0.45 if pages == 1 else 0.75)
        lines = []
        for m in by[k]:
            lines.append((st, m["dur"], m["text"], m["file"]))
            # ElevenLabs lines are cut in the pauses of one continuous read: placed back to back they replay it exactly
            gap = 0.0 if m.get("source") == "elevenlabs" else (0.08 if m["text"].rstrip()[-1] in ".?" else 0.0)
            st += m["dur"] + gap
        last_end = lines[-1][0] + lines[-1][1]
        end = last_end + (HOLD[k] if k < 8 else CLOSE)
        sc[k] = dict(turn=turn, t0=t0, end=end, pages=pages, lines=lines, last_end=last_end)
        prev = end
    return sc


SCENES = build_timeline()
DUR = SCENES[8]["end"]
ALL_LINES = [ln for k in range(1, 9) for ln in SCENES[k]["lines"]]
WORD_TIMES = {m["file"]: m["words"] for m in VO if m.get("words")}


class Ctx:
    def __init__(self, k):
        s = SCENES[k]
        self.L = [ln[0] - s["t0"] for ln in s["lines"]]
        self.E = [ln[0] + ln[1] - s["t0"] for ln in s["lines"]]
        self.D = s["end"] - s["t0"]


def scene_at(t):
    k = 1
    for j in range(2, 9):
        if t >= SCENES[j]["turn"]:
            k = j
    return k


# ================================================================ pages of the encyclopedia
SPREADS = {
    1: (("SPUTNIK,", " n.", s1.ENTRIES["L"][2]), ("SPACE AGE,", " beginning of.", s1.ENTRIES["R"][2])),
    2: (("APPLIED PHYSICS LAB.,", " Johns Hopkins.", ["A research laboratory of Johns Hopkins University,",
                                                     "founded in 1942, working largely for the",
                                                     "United States Navy."]),
        ("GUIER &amp; WEIFFENBACH,", " physicists.", ["William Guier and George Weiffenbach listened",
                                                 "to Sputnik on a receiver tuned near 20",
                                                 "megacycles, within days of its launch."])),
    3: (("DOPPLER EFFECT,", " n.", ["The change in pitch of a wave from a moving",
                                    "source: higher as it comes toward you, lower",
                                    "as it goes away."]),
        ("ORBIT,", " determination of.", ["From the shape of the Doppler curve over a",
                                         "single pass, Guier and Weiffenbach worked out",
                                         "Sputnik's whole orbit."])),
    4: (("McCLURE, Frank,", " physicist.", ["Chairman of the Research Center at the Applied",
                                           "Physics Laboratory, who proposed running the",
                                           "Doppler method backwards."]),
        ("INVERSE PROBLEM,", " the.", ["Given a satellite's known orbit, use its Doppler",
                                       "shift to find where the listener is."])),
    5: (("SUBMARINE,", " ballistic missile.", ["The Navy's Polaris submarines needed an exact",
                                              "position, far out at sea, to navigate and aim."]),
        ("NAVIGATION,", " at sea.", ["Before satellites, ships fixed their position",
                                     "by the stars and by dead reckoning."])),
    6: (("TRANSIT,", " n.", ["The first satellite navigation system, built by",
                             "the Applied Physics Laboratory for the Navy.",
                             "First in orbit 1960; in Navy service from 1964."]),
        ("TRANSIT,", " how it worked.", ["A ship heard one satellite pass overhead and",
                                        "worked out its own position from the Doppler",
                                        "shift."])),
    7: (("GPS,", " n.", ["The Global Positioning System. Its satellites",
                         "broadcast their position and the exact time;",
                         "a receiver hears four or more and finds itself."]),
        ("SMARTPHONE,", " n.", ["A telephone that, among other things, knows",
                                "where it is."])),
    8: (("WONDER,", " n.", ["What makes two people sit up late listening",
                            "to a beep from space."]),
        ("VOLUME G,", " end of.", ["See also: SPUTNIK; TRANSIT; GPS; COFFEE SHOP,",
                                   "how to find."])),
}


def page_art(entry, side):
    head, tail, lines = entry

    def art(w, h):
        rnd = random.Random(hash((head, side)) & 0xffff)
        grad = "pageL" if side == "L" else "pageR"
        u0 = 22 if side == "L" else 27
        s = [f'<rect width="{w}" height="{h}" fill="url(#{grad})"/>']
        s += [f'<circle cx="{rnd.uniform(20, w - 20):.0f}" cy="{rnd.uniform(20, h - 20):.0f}" r="{rnd.uniform(3, 14):.1f}" fill="#b08a4e" opacity="{rnd.uniform(0.05, 0.13):.2f}"/>' for _ in range(14)]
        s.append(f'<rect x="22" y="22" width="{w - 44}" height="{h - 44}" fill="none" stroke="{INK}" stroke-width="1.6" opacity="0.6"/>')
        s.append(f'<g transform="translate({u0},590)">')
        s.append(text(0, 38, f'<tspan font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2">{head}</tspan><tspan font-style="italic" font-size="28">{tail}</tspan>', 40))
        s.append(f'<line x1="0" y1="52" x2="560" y2="52" stroke="{INK}" stroke-width="1.4"/>')
        for i, line in enumerate(lines):
            s.append(text(0, 84 + i * 27, line, 20.5))
        s.append("</g>")
        return "".join(s)
    return art


def book_base(F, left_art, right_art):
    """The open book with its two printed pages (no pop-ups)."""
    poly = mp.poly
    s1.desk_shadow(F, s1.corners(-CW, CW, CY0, CY1, DZ, PZ), op=0.5, blur="sblur")
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (CW, CY0, PZ), (CW, CY1, PZ), (-CW, CY1, PZ)])}" fill="#5c1d17"/>')
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (CW, CY0, PZ), (CW, CY0, DZ), (-CW, CY0, DZ)])}" fill="#3a110d"/>')
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (-CW, CY1, PZ), (-CW, CY1, DZ), (-CW, CY0, DZ)])}" fill="#46150f"/>')
    for x0 in (-PW, 0.0):
        F.add(place((x0, 0, 0), (1, 0, 0), (0, 0, -1), s1.edges()(PW, -PZ)))
    F.add(place((-PW, PD, 0), (0, -1, 0), (0, 0, -1), s1.edges()(PD, -PZ)))
    F.add(place((-PW, PD, 0), (1, 0, 0), (0, -1, 0), left_art(PW, PD)))
    F.add(place((0, PD, 0), (1, 0, 0), (0, -1, 0), right_art(PW, PD)))
    F.add(f'<polyline points="{poly([(0, 0, 0.3), (0, PD, 0.3)])}" stroke="#7d6845" stroke-width="2" fill="none" opacity="0.7"/>')


def turning_page(F, theta, front_art, back_art, lag):
    """One leaf turning over the spine: the front shows the old right page, the back the new left page.
    The outer part lags behind a little so the paper bends."""
    split = 380.0
    th1 = math.radians(theta)
    th2 = math.radians(max(0.0, min(180.0, theta - lag)))
    d1 = (math.cos(th1), 0.0, math.sin(th1))
    d2 = (math.cos(th2), 0.0, math.sin(th2))
    hinge = (split * d1[0], 0.0, split * d1[2] + 1.0)
    panels = [((0.0, 0.0, 1.0), d1, 0.0, split), (hinge, d2, split, PW)]
    for base, d, a, b in panels:
        n_front = (-d[2], 0.0, d[0])
        w = b - a
        i = uid("tp")
        clip = f'<clipPath id="{i}"><rect width="{w:.1f}" height="{PD}"/></clipPath>'
        if facing(n_front):
            O = (base[0], PD, base[2])
            art = f'{clip}<g clip-path="url(#{i})"><g transform="translate({-a:.1f} 0)">{front_art(PW, PD)}</g></g>'
            F.add(place(O, d, (0, -1, 0), art + f'<rect width="{w:.1f}" height="{PD}" fill="#000" opacity="{0.18 * math.sin(th1):.2f}"/>'))
        else:
            O = (base[0] + w * d[0], PD, base[2] + w * d[2])
            art = f'{clip}<g clip-path="url(#{i})"><g transform="translate({-(PW - b):.1f} 0)">{back_art(PW, PD)}</g></g>'
            F.add(place(O, (-d[0], 0, -d[2]), (0, -1, 0), art + f'<rect width="{w:.1f}" height="{PD}" fill="#000" opacity="{0.12 * math.sin(th1):.2f}"/>'))


# ================================================================ shared art
def sky_art(variant, seed):
    bw, bh = BD_W, BD_H
    shape = f"M0,{bh} L0,90 C230,40 430,18 {bw / 2},16 C{bw - 430},18 {bw - 230},40 {bw},90 L{bw},{bh} Z"
    grad = {"night": "skyg", "sea": "skySea", "space": "skySpace"}[variant]
    i = uid("sky")
    s = [f'<path d="{shape}" fill="{CREAM}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round"/>',
         f'<clipPath id="{i}"><path d="{shape}"/></clipPath><g clip-path="url(#{i})">',
         f'<rect width="{bw}" height="{bh}" fill="url(#{grad})"/><rect width="{bw}" height="{bh}" fill="url(#hatchH)" opacity="0.45"/>']
    rs = random.Random(seed)
    if variant == "space":
        s.append(f'<ellipse cx="{bw * 0.62}" cy="200" rx="560" ry="90" fill="#7b6aa8" opacity="0.13" transform="rotate(-18 {bw * 0.62} 200)" filter="url(#soft)"/>')
        for _ in range(240):
            x, y = rs.uniform(10, bw - 10), rs.uniform(20, bh - 10)
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rs.uniform(0.8, 1.8):.1f}" fill="#f5ecd2" opacity="{rs.uniform(0.3, 0.9):.2f}"/>')
        n = 70
    else:
        s.append(f'<ellipse cx="580" cy="200" rx="560" ry="60" fill="#e9e2cf" opacity="0.10" transform="rotate(-12 580 200)" filter="url(#soft)"/>')
        n = 150 if variant == "night" else 70
    for _ in range(n):
        x, y = rs.uniform(15, bw - 15), rs.uniform(30, bh * (0.6 if variant == "sea" else 0.98))
        s.append(f'<path d="{star4(x, y, rs.choice([2.5, 3, 3.5, 4, 5, 7, 9]))}" fill="#f5ecd2" opacity="{rs.uniform(0.55, 1):.2f}"/>')
    if variant == "sea":
        s.append(f'<circle cx="{bw * 0.78}" cy="{bh * 0.62}" r="70" fill="#f4e3bd" opacity="0.95"/>')
        s.append(f'<circle cx="{bw * 0.78}" cy="{bh * 0.62}" r="120" fill="#f4e3bd" opacity="0.12"/>')
    s.append("</g>")
    s.append(f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    return "".join(s), shape


def rise(F, x0, y0, w, h, art, sil, lean_deg, scale=1.0, shadow=0.3, depth=None):
    """A piece hinged at its base, folded flat toward the viewer at 90 degrees, standing at 0.
    art and sil are in the piece's own units; scale enlarges both."""
    l = math.radians(lean_deg)
    hh = h * scale
    O = (x0, y0 - hh * math.sin(l), hh * math.cos(l))
    U, V = (1, 0, 0), (0, math.sin(l), -math.cos(l))
    if facing((0, -math.cos(l), -math.sin(l))):
        body = f'<g transform="scale({scale})">{art}</g>'
    else:
        body = f'<g transform="scale({scale})"><path d="{sil}" fill="#e3d6b3" stroke="{INK}" stroke-width="1.4"/></g>'
    F.stage.append((depth if depth is not None else y0, place(O, U, V, body)))
    if lean_deg < 88:
        F.shadows.append(f'<g transform="{mp.shadow_mat(O, U, V)}"><g transform="scale({scale})"><path d="{sil}" fill="#1c1008" opacity="{shadow}" filter="url(#sblur)"/></g></g>')
    return O, U, V


def lean(tl, t0, dur=0.75, s=2.2):
    return 90 * (1 - back(prog(tl, t0, t0 + dur), s))


def sky_piece(F, tl, variant, seed, t0=0.0):
    art, shape = sky_art(variant, seed)
    O, U, V = rise(F, -BD_W / 2, 720, BD_W, BD_H, art, shape, lean(tl, t0, 0.8), shadow=0.32)
    glue_tabs(F, -BD_W / 2, 720, BD_W)
    for u in (80, BD_W - 80):
        top = tuple(O[i] + u * U[i] + 300 * V[i] for i in range(3))
        strut(F, (u - BD_W / 2 + (80 if u < BD_W / 2 else -80), 590), top, 655)


def banner(F, label, tl, t0, spin=None, zc_final=420.0, x=0.0):
    if tl < t0:
        return
    w2 = (BANNER_FONT.getlength(label) + 5 * len(label)) / 2 + 30
    u = prog(tl, t0, t0 + 0.75)
    zc = zc_final + 900 * (1 - back(u, 2.0))
    sw = 6 * math.exp(-3 * max(0, tl - t0 - 0.7)) * math.sin(2 * math.pi * 1.3 * max(0, tl - t0 - 0.7))
    flip = 1.0
    if spin is not None:
        flip = math.cos(2 * math.pi * ease_io(prog(tl, spin, spin + 0.9)))
    s = [f'<g transform="translate({x:.1f} {-zc:.1f}) rotate({sw:.2f})">']
    for wx in (-w2 + 20, w2 - 20):
        s.append(f'<line x1="{wx:.1f}" y1="-22" x2="{wx:.1f}" y2="-1400" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
                 f'<circle cx="{wx:.1f}" cy="-22" r="3.4" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1"/>')
    s.append(f'<g transform="scale(1 {max(abs(flip), 0.03):.3f})">')
    s.append(f'<path d="M{-w2:.1f},-22 L{w2:.1f},-22 L{w2:.1f},22 L{-w2:.1f},22 Z" fill="{"#efe2c2" if flip > 0 else "#d9c9a0"}" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M{-w2:.1f},-12 L{-w2 - 40:.1f},-12 L{-w2 - 26:.1f},7 L{-w2 - 40:.1f},26 L{-w2 + 15:.1f},26 L{-w2 + 15:.1f},22 L{-w2:.1f},22 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M{w2:.1f},-12 L{w2 + 40:.1f},-12 L{w2 + 26:.1f},7 L{w2 + 40:.1f},26 L{w2 - 15:.1f},26 L{w2 - 15:.1f},22 L{w2:.1f},22 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>')
    if flip > 0:
        s.append(f'<text x="0" y="10" text-anchor="middle" font-family="{HEAD}" font-size="28" font-weight="bold" letter-spacing="5" fill="{INK}">{label}</text>')
    s.append("</g></g>")
    F.stage.append((700, inplane(700, "".join(s))))


def far_hills(F, tl, t0, y0=640, seed=2):
    w, h = 1320, 120
    rnd = random.Random(seed)
    d = f"M0,{h} L0,60 "
    for x in range(0, w, 165):
        d += f"C{x + 50},{rnd.uniform(20, 45):.0f} {x + 110},{rnd.uniform(20, 45):.0f} {x + 165},{rnd.uniform(45, 62):.0f} "
    d += f"L{w},{h} Z"
    i = uid("fh")
    art = (f'<path d="{d}" fill="#7f9670" stroke="{INK}" stroke-width="1.5"/><clipPath id="{i}"><path d="{d}"/></clipPath>'
           f'<rect width="{w}" height="{h}" fill="url(#hatch)" opacity="0.45" clip-path="url(#{i})"/>')
    for tx in range(60, w, 130):
        ty = 50 + rnd.uniform(-6, 6)
        art += f'<line x1="{tx}" y1="{ty}" x2="{tx}" y2="{ty - 16}" stroke="{INK}" stroke-width="1.6"/><circle cx="{tx}" cy="{ty - 22}" r="10" fill="#5f7b52" stroke="{INK}" stroke-width="1.3"/>'
    rise(F, -660, y0, w, h, art, d, lean(tl, t0))


def lab_art(m=1.0, lit=1.0):
    top = 110 - 98 * m
    s = []
    if m > 0.02:
        s.append(f'<path d="M168,110 L{176 - 4 * (1 - m):.1f},{top:.1f} L{184 + 4 * (1 - m):.1f},{top:.1f} L192,110 Z" fill="none" stroke="{INK}" stroke-width="2.4"/>')
        k = 0
        y = top + 8
        while y < 106:
            s.append(f'<path d="M{176 - k * 1.2:.1f},{y:.1f} L{184 + k * 1.2:.1f},{y + 15:.1f}" stroke="{INK}" stroke-width="1.3"/>')
            y += 15
            k += 1
    if m > 0.9:
        s.append(f'<line x1="146" y1="{top - 2:.1f}" x2="214" y2="{top - 2:.1f}" stroke="{INK}" stroke-width="3"/>')
        for xx in (146, 214):
            s.append(f'<circle cx="{xx}" cy="{top - 2:.1f}" r="3.5" fill="#e8d9b0" stroke="{INK}" stroke-width="1.2"/>')
        s.append(f'<path d="M180,{top:.1f} Q120,50 30,104" stroke="{INK}" stroke-width="1" fill="none" opacity="0.8"/>')
    s.append(f'<rect x="14" y="100" width="222" height="12" fill="#5a2e22" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<rect x="20" y="112" width="210" height="103" fill="url(#bricks)" stroke="{INK}" stroke-width="1.8"/>')
    idx = 0
    for row in range(2):
        for col in range(5):
            if row == 1 and col == 2:
                continue
            wx, wy = 32 + col * 40, 140 + row * 36
            on = idx < lit * 9
            idx += 1
            s.append(f'<rect x="{wx}" y="{wy}" width="24" height="24" fill="{"#f3c768" if on else "#3a3530"}" stroke="{INK}" stroke-width="1.4"/>'
                     f'<path d="M{wx + 12},{wy} V{wy + 24} M{wx},{wy + 12} H{wx + 24}" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<rect x="112" y="178" width="26" height="37" fill="#4a2a1a" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<rect x="40" y="116" width="170" height="20" fill="{CREAM}" stroke="{INK}" stroke-width="1.2"/>'
             f'<text x="125" y="131" text-anchor="middle" font-family="{HEAD}" font-size="12.5" font-weight="bold" letter-spacing="1.2" fill="{INK}">APPLIED PHYSICS LAB.</text>')
    return "".join(s)


LAB_SIL = "M20,100 H230 V215 H20 Z M168,110 L176,12 L184,12 L192,110 Z"


def mast_top(x0, y0, scale, lean_deg=0.0):
    """World position of the lab's antenna tip for a lab piece placed at (x0, y0)."""
    return (x0 + 180 * scale, y0, (215 - 10) * scale)


def person(cx, coat, pose, glasses=False, bald=False, hair="#4a3424"):
    p = f'<path d="M{cx - 13},44 L{cx + 13},44 L{cx + 16},86 L{cx - 16},86 Z" fill="{coat}" stroke="{INK}" stroke-width="1.4"/>'
    p += f'<path d="M{cx - 5},44 L{cx},58 L{cx + 5},44 Z" fill="{CREAM}" stroke="{INK}" stroke-width="0.8"/>'
    p += f'<path d="M{cx - 8},86 V108 M{cx + 8},86 V108" stroke="#2b2723" stroke-width="6" stroke-linecap="round"/>'
    p += f'<circle cx="{cx}" cy="32" r="10.5" fill="#e8c6a0" stroke="{INK}" stroke-width="1.4"/>'
    if bald:
        p += f'<path d="M{cx - 10},30 Q{cx - 9},38 {cx - 6},40 M{cx + 10},30 Q{cx + 9},38 {cx + 6},40" stroke="#9a948c" stroke-width="3" fill="none"/>'
    else:
        p += f'<path d="M{cx - 10.5},30 Q{cx},14 {cx + 10.5},30 Q{cx},22 {cx - 10.5},30 Z" fill="{hair}"/>'
    if glasses:
        p += f'<circle cx="{cx - 4}" cy="33" r="3.4" fill="none" stroke="{INK}" stroke-width="1.2"/><circle cx="{cx + 4.5}" cy="33" r="3.4" fill="none" stroke="{INK}" stroke-width="1.2"/>'
    if "phones" in pose:
        p += f'<path d="M{cx - 11},29 Q{cx},13 {cx + 11},29" stroke="{INK}" stroke-width="2.6" fill="none"/>'
        p += f'<rect x="{cx - 14}" y="27" width="6" height="11" rx="2" fill="#222"/><rect x="{cx + 8}" y="27" width="6" height="11" rx="2" fill="#222"/>'
    if "point" in pose or "idea" in pose:
        tip = (cx + 24, 8) if "point" in pose else (cx + 20, 6)
        p += f'<path d="M{cx + 11},50 L{tip[0]},{tip[1] + 12}" stroke="{coat}" stroke-width="7" stroke-linecap="round"/>'
        p += f'<circle cx="{tip[0]}" cy="{tip[1] + 12}" r="4" fill="#e8c6a0" stroke="{INK}" stroke-width="1"/>'
        p += f'<line x1="{tip[0]}" y1="{tip[1] + 9}" x2="{tip[0] + 1}" y2="{tip[1]}" stroke="#e8c6a0" stroke-width="2.6" stroke-linecap="round"/>'
    elif "map" in pose:
        p += f'<path d="M{cx - 11},50 L{cx - 4},62 M{cx + 11},50 L{cx + 4},62" stroke="{coat}" stroke-width="7" stroke-linecap="round"/>'
        p += f'<rect x="{cx - 16}" y="54" width="32" height="22" fill="#efe2c2" stroke="{INK}" stroke-width="1.2" transform="rotate(-6 {cx} 64)"/>'
        p += f'<path d="M{cx - 10},60 L{cx - 2},70 L{cx + 6},58 L{cx + 12},68" stroke="{RED}" stroke-width="1.2" fill="none"/>'
    else:
        p += f'<path d="M{cx - 11},50 L{cx - 4},68" stroke="{coat}" stroke-width="7" stroke-linecap="round"/>'
    return p


def physicists_art():
    return (f'<rect x="52" y="66" width="50" height="5" fill="#6b4a2c" stroke="{INK}" stroke-width="1"/>'
            f'<path d="M58,71 V108 M96,71 V108" stroke="{INK}" stroke-width="2"/>'
            f'<rect x="56" y="46" width="42" height="20" fill="#3a2f25" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="67" cy="56" r="5" fill="{CREAM}" stroke="{INK}"/><circle cx="86" cy="56" r="5" fill="{CREAM}" stroke="{INK}"/>'
            f'<line x1="86" y1="56" x2="89" y2="52" stroke="{RED}" stroke-width="1.4"/>'
            + person(30, "#3e4b5e", "phones point") + person(124, "#5b4634", "phones", glasses=True))


PHYS_SIL = "M14,18 H140 V110 H14 Z"


def sputnik_art(scale=1.0, rot=0.0, grow=1.0, rings=()):
    """Sputnik centred on (0, 0). rings: (radius, width) arcs drawn behind the ball."""
    p = [f'<g transform="scale({scale:.3f}) rotate({rot:.2f})"><g transform="translate(-75 -70)">']
    for rr, wdt in rings:
        if rr <= 1 or wdt <= 0.05:
            continue
        for a0, a1 in ((140, 220), (232, 308)):
            q0 = (75 + rr * math.cos(math.radians(a0)), 70 - rr * math.sin(math.radians(a0)))
            q1 = (75 + rr * math.cos(math.radians(a1)), 70 - rr * math.sin(math.radians(a1)))
            p.append(f'<path d="M{q0[0]:.1f},{q0[1]:.1f} A{rr:.1f},{rr:.1f} 0 0 0 {q1[0]:.1f},{q1[1]:.1f}" stroke="#f1e5c4" stroke-width="{wdt * 1.8:.1f}" fill="none" stroke-linecap="round"/>'
                     f'<path d="M{q0[0]:.1f},{q0[1]:.1f} A{rr:.1f},{rr:.1f} 0 0 0 {q1[0]:.1f},{q1[1]:.1f}" stroke="{RED}" stroke-width="{wdt:.1f}" fill="none" stroke-linecap="round"/>')
    for (x1, y1, x2, y2) in [(98, 54, 206, 20), (108, 66, 209, 54), (106, 82, 205, 100), (96, 94, 197, 132)]:
        ex, ey = x1 + (x2 - x1) * grow, y1 + (y2 - y1) * grow
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
                 f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#d9dde2" stroke-width="1.2" stroke-linecap="round"/>')
    i = uid("sp")
    p.append(f'<circle cx="75" cy="70" r="37" fill="url(#metal)" stroke="{INK}" stroke-width="2"/>')
    p.append(f'<clipPath id="{i}"><circle cx="75" cy="70" r="37"/></clipPath>'
             f'<g clip-path="url(#{i})"><path d="M75,20 A50,50 0 0 1 75,120 A37,37 0 0 0 75,20 Z" fill="url(#hatch)"/></g>')
    p.append(f'<path d="M39,74 Q75,90 111,74" stroke="{INK}" stroke-width="1.3" fill="none"/>')
    p.append("</g></g>")
    return "".join(p)


def beep_rings(tl, period=0.9, start=0.0, n=3, r0=46, r1=110):
    """Rings that keep pulsing outward from a beeping Sputnik."""
    if tl < start:
        return ()
    out = []
    for j in range(n):
        ph = ((tl - start) / period + j / n) % 1.0
        out.append((r0 + (r1 - r0) * ph, 4.2 * (1 - ph)))
    return out


def paper_tag(label, size=26, col=RED, italic=True):
    w = max(46, BANNER_FONT.getlength(label) * size / 28 + 26)
    style = 'font-style="italic"' if italic else 'font-weight="bold"'
    return (f'<rect x="{-w / 2:.1f}" y="{-size * 0.9:.1f}" width="{w:.1f}" height="{size * 1.35:.1f}" rx="4" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>'
            f'<text x="0" y="{size * 0.22:.1f}" text-anchor="middle" font-family="{FONT}" {style} font-size="{size}" fill="{col}">{label}</text>')


def pop_tag(F, y, x, z, label, tl, t0, size=28, rot=0.0, col=RED, italic=True, depth=None):
    sc = back(prog(tl, t0, t0 + 0.22), 2.2)
    if sc > 0.01:
        F.stage.append((depth if depth is not None else y, inplane(y, f'<g transform="translate({x:.1f} {-z:.1f}) rotate({rot}) scale({sc:.3f})">{paper_tag(label, size, col, italic)}</g>')))


def hanging_pin(F, y, x, z, label, tl, t0, depth=None):
    """A red map pin that drops in on a wire and lands with its point at (x, z)."""
    if tl < t0:
        return
    zz = z + 700 * (1 - back(prog(tl, t0, t0 + 0.6), 1.9))
    flag = paper_tag(label, 22, INK, italic=False)
    art = (f'<line x1="{x:.1f}" y1="{-zz - 52:.1f}" x2="{x:.1f}" y2="-1600" stroke="{INK}" stroke-width="1.4" opacity="0.8"/>'
           f'<line x1="{x:.1f}" y1="{-zz:.1f}" x2="{x:.1f}" y2="{-zz - 40:.1f}" stroke="#8a8f96" stroke-width="3"/>'
           f'<circle cx="{x:.1f}" cy="{-zz - 46:.1f}" r="11" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'
           f'<circle cx="{x - 3:.1f}" cy="{-zz - 49:.1f}" r="3" fill="#f3b7a8"/>'
           f'<g transform="translate({x + 70:.1f} {-zz - 60:.1f})">{flag}</g>')
    F.stage.append((depth if depth is not None else y, inplane(y, art)))


def bez(p0, p1, p2, p3, s):
    return tuple((1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * b + 3 * (1 - s) * s * s * c + s ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def arch(F, p0, p1, p2, p3, label, frac, depth=120):
    """A paper strip that unrolls along a curve in 3D, with an arrowhead and printed label."""
    if frac <= 0.01:
        return
    n = max(3, int(48 * frac))
    pts2 = [mp.proj(bez(p0, p1, p2, p3, frac * i / n)) for i in range(n + 1)]
    dd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts2)
    pid = uid("ar")
    s = (f'<path d="{dd}" stroke="#1c1008" stroke-width="32" fill="none" opacity="0.16" transform="translate(12,18)" filter="url(#sblur)"/>'
         f'<path id="{pid}" d="{dd}" stroke="{INK}" stroke-width="34" fill="none"/>'
         f'<path d="{dd}" stroke="#f1e5c4" stroke-width="30" fill="none"/>')
    (xa, ya), (xb, yb) = pts2[-2], pts2[-1]
    if frac >= 0.97:
        L = math.hypot(xb - xa, yb - ya) or 1
        ux, uy = (xb - xa) / L, (yb - ya) / L
        tip = (xb + ux * 24, yb + uy * 24)
        b1, b2 = (xb - uy * 24, yb + ux * 24), (xb + uy * 24, yb - ux * 24)
        s += f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {b1[0]:.1f},{b1[1]:.1f} {b2[0]:.1f},{b2[1]:.1f}" fill="#f1e5c4" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    else:  # the roll of paper still unspooling
        s += f'<circle cx="{xb:.1f}" cy="{yb:.1f}" r="17" fill="#e6d8b4" stroke="{INK}" stroke-width="2"/><circle cx="{xb:.1f}" cy="{yb:.1f}" r="6" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    if frac > 0.55:
        s += (f'<text font-family="{HEAD}" font-weight="bold" font-size="19" letter-spacing="2.5" fill="{RED}" dy="7">'
              f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{label}</textPath></text>')
    F.stage.append((depth, s))


def earth_piece(F, tl, t0):
    art, shape = s1.earth_art()
    art = art.replace('id="earthclip"', f'id="{uid("ea")}"', 1)
    eid = art.split('clipPath id="', 1)[1].split('"', 1)[0]
    art = art.replace('url(#earthclip)', f'url(#{eid})')
    rise(F, -560, 470, 1120, 160, art, shape, lean(tl, t0))
    glue_tabs(F, -560, 470, 1120)


# ================================================================ scene 2: the lab tunes in
def scene2(F, tl, c):
    L = c.L
    sky_piece(F, tl, "night", 21)
    banner(F, "JOHNS HOPKINS · 1957", tl, 0.25)
    far_hills(F, tl, 0.15)
    # Sputnik slides along a slot cut across the sky
    if tl > 0.7:
        p0, p1, p2 = (-640.0, 330.0), (0.0, 600.0), (640.0, 330.0)
        groove = f'M{p0[0]},{-p0[1]} Q{p1[0]},{-p1[1]} {p2[0]},{-p2[1]}'
        s = prog(tl, 0.9, c.D + 1.5)
        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0]
        z = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1]
        art = (f'<path d="{groove}" stroke="#0a1220" stroke-width="7" fill="none" opacity="0.9"/>'
               f'<path d="{groove}" stroke="#4d6688" stroke-width="1.5" fill="none" transform="translate(0 3)"/>'
               f'<rect x="{x - 9:.1f}" y="{-z - 4:.1f}" width="18" height="12" fill="#efe6d0" stroke="{INK}" stroke-width="1"/>'
               f'<g transform="translate({x:.1f} {-z - 30:.1f})">{sputnik_art(0.55, 0, 1.0, beep_rings(tl, 0.85, 1.0))}</g>')
        F.stage.append((712, inplane(712, art)))
        sp_world = (x, 712, z + 30)
    else:
        sp_world = None
    # the lab rises; its mast telescopes up through the roof; the windows light
    m = smooth(prog(tl, 1.0, 1.7))
    lit = prog(tl, 1.3, 2.0)
    rise(F, -600, 520, 250, 215, lab_art(m, lit), LAB_SIL, lean(tl, 0.35), scale=1.35)
    # the two physicists pop up at the front, and their name tags flip up on posts
    rise(F, -170, 400, 150, 110, physicists_art(), PHYS_SIL, lean(tl, L[1] - 0.35, 0.7), scale=1.8)
    for (x, t0, name) in ((-255, L[1] + 0.25, "W. GUIER"), (150, L[1] + 0.55, "G. WEIFFENBACH")):
        w = BANNER_FONT.getlength(name) * 0.8 + 36
        tag = (f'<rect x="{w / 2 - 3:.1f}" y="30" width="6" height="40" fill="{BRASS}" stroke="{BRASS_D}"/>'
               f'<rect x="0" y="0" width="{w:.1f}" height="32" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>'
               f'<text x="{w / 2:.1f}" y="23" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="18" letter-spacing="2" fill="{INK}">{name}</text>')
        rise(F, x - w / 2, 380, w, 70, tag, f"M0,0 H{w:.0f} V32 H0 Z", lean(tl, t0, 0.5), shadow=0.2)
    # the tuning dial: a pull-tab turns its pointer to 20 megacycles
    pull = ease_io(prog(tl, L[2] + 0.1, L[2] + 1.2))
    ang = lerp(-125, -40, pull) + 6 * math.sin(10 * max(0, tl - L[2] - 1.2)) * math.exp(-5 * max(0, tl - L[2] - 1.2)) * (pull > 0.99)
    rise(F, 250, 430, 260, 300, dial_art(ang, pull), "M20,0 H240 V300 H20 Z", lean(tl, L[2] - 0.55, 0.65))
    # once tuned, the beep runs down a wire from Sputnik to the mast
    if sp_world and tl > L[2] + 1.2:
        mt = mast_top(-600, 520, 1.35)
        wire3d(F, [sp_world, mt], width=1.2)
        for j in range(4):
            u = ((tl - L[2] - 1.2) / 1.1 + j / 4) % 1.0
            q = tuple(sp_world[i] + (mt[i] - sp_world[i]) * u for i in range(3))
            sx, sy = mp.proj(q)
            F.stage.append((q[1] - 1, f'<path d="M{sx - 9:.1f},{sy - 6:.1f} Q{sx:.1f},{sy + 6:.1f} {sx + 9:.1f},{sy - 6:.1f}" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"/>'))


def dial_art(ang, pull):
    cx, cy, r = 130, 118, 104
    s = [f'<rect x="122" y="220" width="16" height="80" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.4"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="#5a2e22" stroke="{INK}" stroke-width="2"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f1e5c4" stroke="{INK}" stroke-width="1.6"/>']
    for k, mc in enumerate(range(10, 41, 5)):
        a = math.radians(-125 + 250 * (mc - 10) / 30 - 90)
        x1, y1 = cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)
        x2, y2 = cx + (r - 22) * math.cos(a), cy + (r - 22) * math.sin(a)
        xl, yl = cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="2.2"/>'
                 f'<text x="{xl:.1f}" y="{yl + 7:.1f}" text-anchor="middle" font-family="{HEAD}" font-size="19" font-weight="bold" fill="{RED if mc == 20 else INK}">{mc}</text>')
    s.append(f'<text x="{cx}" y="{cy + 82}" text-anchor="middle" font-family="{HEAD}" font-size="12" letter-spacing="3" fill="{INK}">MEGACYCLES</text>')
    a = math.radians(ang - 90)
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + (r - 14) * math.cos(a):.1f}" y2="{cy + (r - 14) * math.sin(a):.1f}" stroke="{RED}" stroke-width="4" stroke-linecap="round"/>'
             f'<circle cx="{cx}" cy="{cy}" r="9" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.5"/>')
    tx = 236 - 70 * pull  # the pull-tab slides as the dial turns
    s.append(f'<rect x="{tx:.1f}" y="196" width="120" height="26" fill="#eadfc2" stroke="{INK}" stroke-width="1.4"/>'
             f'<text x="{tx + 66:.1f}" y="215" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="15" letter-spacing="3" fill="{RED}">◀ PULL</text>')
    return "".join(s)


# ================================================================ scene 3: the Doppler effect
TRACK3 = ((-720.0, 600.0, 150.0), (-260.0, 600.0, 450.0), (260.0, 600.0, 450.0), (720.0, 600.0, 150.0))


def sat3_s(tl, c):
    return 0.05 + 0.75 * ease_out(prog(tl, c.L[0], c.L[3] + 0.2)) ** 1.0


def scene3(F, tl, c):
    L = c.L
    sky_piece(F, tl, "night", 31)
    banner(F, "THE DOPPLER EFFECT", tl, L[1] - 0.15)
    earth_piece(F, tl, 0.1)
    # small lab standing on the horizon at the front
    rise(F, -78, 430, 250, 215, lab_art(1.0, 1.0), LAB_SIL, lean(tl, 0.3), scale=0.62)
    # brass track across the sky; Sputnik rides it and throws off beep rings as it goes
    r = s1.back(prog(tl, 0.3, 1.0), 1.5)
    track = [bez(*[(p[0], p[1], p[2] * r) for p in TRACK3], k / 60) for k in range(61)]
    wire3d(F, track)
    if tl > L[0] - 0.05:
        s_now = sat3_s(tl, c)
        pos = bez(*TRACK3, s_now)
        rings = []
        te = L[0]
        while te <= tl:
            age = tl - te
            rad = 30 + 250 * age
            if rad < 470:
                src = bez(*TRACK3, sat3_s(te, c))
                wdt = 4.5 * (1 - rad / 470)
                rings.append(f'<circle cx="{src[0]:.1f}" cy="{-src[2]:.1f}" r="{rad:.1f}" fill="none" stroke="#f1e5c4" stroke-width="{wdt * 1.9:.1f}"/>'
                             f'<circle cx="{src[0]:.1f}" cy="{-src[2]:.1f}" r="{rad:.1f}" fill="none" stroke="{RED}" stroke-width="{wdt:.1f}"/>')
            te += 0.27
        F.stage.append((602, inplane(602, clip_above("".join(rings)))))
        art = (f'<rect x="{pos[0] - 12:.1f}" y="{-pos[2] - 6:.1f}" width="24" height="14" fill="#efe6d0" stroke="{INK}" stroke-width="1.2"/>'
               f'<g transform="translate({pos[0]:.1f} {-pos[2] - 46:.1f})">{sputnik_art(0.95)}</g>')
        F.stage.append((598, inplane(598, art)))
        # the orbit is worked out: a red line runs along the track, a pin drops on Sputnik
        if tl > L[3]:
            u = ease_io(prog(tl, L[3], L[3] + 1.2))
            red = [mp.proj(bez(*TRACK3, k / 60)) for k in range(int(60 * u) + 1)]
            if len(red) > 1:
                F.stage.append((599, f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in red)}" stroke="{RED}" stroke-width="3.4" fill="none" stroke-dasharray="12 8"/>'))
            hanging_pin(F, 596, pos[0], pos[2] + 70, "FOUND", tl, L[3] + 0.5)
        # a paper strip unrolls from the lab's mast up to Sputnik
        mt = (-78 + 180 * 0.62, 430, 205 * 0.62)
        arch(F, mt, (mt[0], 470, 330), (pos[0] - 160, 560, pos[2] + 60), (pos[0] - 34, 598, pos[2] - 20),
             "WHERE IS IT?", ease_io(prog(tl, L[2] - 0.1, L[2] + 1.1)))
    # strip-chart recorder: the pen draws the beep's pitch sliding down as Sputnik passes
    rise(F, 170, 340, 360, 250, chart_art(tl, c), "M0,0 H360 V250 H0 Z", lean(tl, 0.45, 0.7), shadow=0.25)


def chart_art(tl, c):
    s = [f'<rect x="12" y="210" width="10" height="40" fill="{BRASS}"/><rect x="338" y="210" width="10" height="40" fill="{BRASS}"/>',
         f'<rect x="0" y="0" width="360" height="214" rx="6" fill="#6b3b22" stroke="{INK}" stroke-width="2"/>',
         f'<rect x="38" y="30" width="284" height="150" fill="#f4ecd6" stroke="{INK}" stroke-width="1.2"/>']
    speed, pen_u = 46.0, 286.0
    scroll = (tl * speed) % 24
    for gx in range(0, 300, 24):
        x = 38 + gx - scroll + 24
        if 38 <= x <= 322:
            s.append(f'<line x1="{x:.1f}" y1="30" x2="{x:.1f}" y2="180" stroke="#c9b48c" stroke-width="0.8"/>')
    for gy in range(30, 181, 25):
        s.append(f'<line x1="38" y1="{gy}" x2="322" y2="{gy}" stroke="#c9b48c" stroke-width="0.8"/>')
    mid = c.L[0] + 2.5
    t_start = c.L[0] - 0.2

    def pitch_v(tt):
        return 105 + 52 * math.tanh((tt - mid) / 0.75)
    pts = []
    tt = max(t_start, tl - (pen_u - 40) / speed)
    while tt <= tl:
        pts.append((pen_u - (tl - tt) * speed, pitch_v(tt)))
        tt += 0.04
    if len(pts) > 1:
        s.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" stroke="{RED}" stroke-width="3" fill="none" stroke-linejoin="round"/>')
    vn = pitch_v(tl) if tl > t_start else 105
    s.append(f'<line x1="340" y1="12" x2="{pen_u:.1f}" y2="{vn:.1f}" stroke="{BRASS_D}" stroke-width="4"/><line x1="340" y1="12" x2="{pen_u:.1f}" y2="{vn:.1f}" stroke="{BRASS}" stroke-width="2"/>'
             f'<circle cx="{pen_u:.1f}" cy="{vn:.1f}" r="5" fill="{RED}" stroke="{INK}"/><circle cx="340" cy="12" r="6" fill="{BRASS}" stroke="{BRASS_D}"/>')
    for rx in (24, 336):
        a = tl * 220
        s.append(f'<g transform="translate({rx} 105) rotate({a if rx < 100 else -a:.1f})"><circle r="14" fill="#c9a14a" stroke="{INK}" stroke-width="1.4"/>'
                 f'<path d="M-12,0 H12 M0,-12 V12" stroke="{INK}" stroke-width="1.4"/></g>')
    s.append(f'<text x="22" y="105" font-family="{HEAD}" font-size="14" letter-spacing="2" fill="#f1e5c4" transform="rotate(-90 22 105)" text-anchor="middle">PITCH</text>'
             f'<text x="180" y="203" text-anchor="middle" font-family="{HEAD}" font-size="14" letter-spacing="3" fill="#f1e5c4">TIME ▶</text>'
             f'<text x="180" y="22" text-anchor="middle" font-family="{HEAD}" font-size="14" letter-spacing="3" fill="#f1e5c4">THE BEEP, RECORDED</text>')
    return "".join(s)


# ================================================================ scene 4: the flip
SP4 = (165.0, 640.0, 375.0)


def scene4(F, tl, c):
    L = c.L
    sky_piece(F, tl, "night", 41)
    banner(F, "THE FLIP", tl, L[1] - 0.2, spin=L[1] + 0.55, zc_final=470)
    far_hills(F, tl, 0.1, seed=5)
    rise(F, -620, 540, 250, 215, lab_art(1.0, 1.0), LAB_SIL, lean(tl, 0.05))
    rise(F, -410, 430, 150, 110, physicists_art(), PHYS_SIL, lean(tl, 0.25), scale=1.05)
    # Sputnik hangs on a wire in the middle of the sky
    zc = SP4[2] + 800 * (1 - back(prog(tl, 0.2, 0.85), 1.8))
    art = (f'<line x1="{SP4[0]}" y1="{-zc - 37:.1f}" x2="{SP4[0]}" y2="-1600" stroke="{INK}" stroke-width="1.5" opacity="0.85"/>'
           f'<g transform="translate({SP4[0]} {-zc:.1f})">{sputnik_art(1.0, 0, 1.0, beep_rings(tl, 1.0, 1.0, 3, 46, 100))}</g>')
    F.stage.append((SP4[1], inplane(SP4[1], art)))
    mt = (-620 + 180, 540, 205)
    arch(F, mt, (mt[0] + 20, 560, 340), (SP4[0] - 200, 640, 430), (SP4[0] - 44, 640, SP4[2] - 18), "WHERE IS IT?",
         ease_io(prog(tl, 0.55, 1.35)), depth=150)
    # McClure pops up with his question
    mc = person(55, "#3a3940", "idea", glasses=True, bald=True) + f'<path d="M53,46 L55,62 L57,46 Z" fill="{RED}"/>'
    mc += (f'<rect x="8" y="114" width="94" height="22" fill="{CREAM}" stroke="{INK}" stroke-width="1.3"/>'
           f'<text x="55" y="130" text-anchor="middle" font-family="{HEAD}" font-size="13" font-weight="bold" letter-spacing="1" fill="{INK}">F. McCLURE</text>')
    rise(F, -200, 330, 110, 136, mc, "M30,20 H82 V136 H30 Z", lean(tl, L[0] - 0.05, 0.7), scale=1.6)
    bs = back(prog(tl, L[1] - 0.3, L[1] + 0.25), 2.0)
    if bs > 0.01:
        bub = ('M34,4 H286 Q300,4 300,30 V70 Q300,96 286,96 H96 L-4,138 L52,96 H34 Q4,96 4,70 V30 Q4,4 34,4 Z')
        art = (f'<g transform="translate(-150 -370) translate(0 138) scale({bs:.3f}) translate(0 -138) scale(1.15)">'
               f'<path d="{bub}" fill="{CREAM}" stroke="{CREAM}" stroke-width="9" stroke-linejoin="round"/>'
               f'<path d="{bub}" fill="#fbf5e6" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
               f'<text x="152" y="47" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">“What if we</text>'
               f'<text x="152" y="84" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">flip it?”</text></g>')
        F.stage.append((320, inplane(320, art)))
    # on the right a hill rises with a lost traveller holding a map
    hill = "M0,130 L0,90 C90,50 200,30 300,40 C380,48 440,70 490,90 L490,130 Z"
    i = uid("hl")
    hart = (f'<path d="{hill}" fill="#8aa173" stroke="{INK}" stroke-width="1.5"/><clipPath id="{i}"><path d="{hill}"/></clipPath>'
            f'<rect width="490" height="130" fill="url(#hatch)" opacity="0.4" clip-path="url(#{i})"/>')
    rise(F, 150, 600, 490, 130, hart, hill, lean(tl, L[2] - 0.45))
    rise(F, 330, 520, 60, 110, person(30, "#6e5a3a", "map", hair="#7a5a34"), "M14,18 H46 V110 H14 Z", lean(tl, L[2] - 0.2, 0.6), scale=1.45)
    pop_tag(F, 515, 380, 205, "?", tl, L[3] + 0.15, size=40, rot=8)
    arch(F, (SP4[0] + 40, 640, SP4[2] - 30), (SP4[0] + 190, 620, 470), (380, 560, 330), (375, 520, 205), "WHERE AM I?",
         ease_io(prog(tl, L[2] + 0.2, L[2] + 1.5)), depth=140)
    hanging_pin(F, 510, 372, 178, "YOU ARE HERE", tl, L[3] + 0.9)


# ================================================================ scene 5: the Navy
def wave_art(w, h, crest, col, seed):
    rnd = random.Random(seed)
    d = f"M0,{h} L0,{crest + 8} "
    n = 10
    step = w / n
    for k in range(n):
        x0 = k * step
        top = crest - rnd.uniform(4, 16)
        d += f"C{x0 + step * 0.25:.1f},{top:.1f} {x0 + step * 0.55:.1f},{top - 6:.1f} {x0 + step * 0.72:.1f},{crest - 2:.1f} "
        d += f"Q{x0 + step * 0.86:.1f},{crest + 10:.1f} {x0 + step:.1f},{crest + 8:.1f} "
    d += f"L{w},{h} Z"
    i = uid("wv")
    a = f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="1.5"/><clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">'
    for k in range(6):
        yy = crest + 14 + k * 12
        a += f'<path d="M0,{yy} ' + " ".join(f"Q{x + 20},{yy - 5} {x + 40},{yy}" for x in range(0, int(w), 40)) + '" stroke="#e8f0f2" stroke-width="1" fill="none" opacity="0.35"/>'
    a += "</g>"
    for k in range(n):
        fx = (k + 0.62) * step
        a += f'<path d="M{fx - 8:.0f},{crest - 7} q6,-8 14,-2" stroke="{CREAM}" stroke-width="2" fill="none" opacity="0.8"/>'
    return a, d


def sub_art(peri, head_dir):
    hull = "M10,78 C10,60 60,52 140,52 L240,54 C275,56 288,66 288,76 C288,86 270,92 240,92 L60,92 C25,92 10,88 10,78 Z"
    sail = "M118,53 L125,20 L168,20 L176,53 Z"
    i = uid("hc")
    top = 20 - peri
    s = ""
    if peri > 1:
        s += (f'<line x1="150" y1="20" x2="150" y2="{top:.1f}" stroke="{INK}" stroke-width="4"/><line x1="150" y1="20" x2="150" y2="{top:.1f}" stroke="#8a9098" stroke-width="2"/>'
              f'<path d="M150,{top:.1f} h{16 * head_dir} v7 h{-16 * head_dir} z" fill="{INK}"/>')
    s += (f'<path d="{hull}" fill="#4b5668" stroke="{INK}" stroke-width="1.8"/>'
          f'<clipPath id="{i}"><path d="{hull}"/></clipPath><rect x="0" y="74" width="300" height="20" fill="url(#hatch)" clip-path="url(#{i})"/>'
          f'<path d="M40,60 Q140,54 250,58" stroke="#a9b4c4" stroke-width="2" fill="none"/>'
          f'<path d="{sail}" fill="#56627a" stroke="{INK}" stroke-width="1.8"/>'
          f'<rect x="106" y="34" width="82" height="5" fill="#56627a" stroke="{INK}" stroke-width="1.2"/>')
    return s


def compass_art(angle):
    r = 88
    s = [f'<rect x="-6" y="{r}" width="12" height="50" fill="{BRASS}" stroke="{BRASS_D}"/>',
         f'<circle r="{r + 8}" fill="#6b3b22" stroke="{INK}" stroke-width="2"/><circle r="{r}" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>']
    for k in range(16):
        a = math.radians(k * 22.5)
        l1 = r - (16 if k % 4 == 0 else 8)
        s.append(f'<line x1="{r * math.sin(a):.1f}" y1="{-r * math.cos(a):.1f}" x2="{l1 * math.sin(a):.1f}" y2="{-l1 * math.cos(a):.1f}" stroke="{INK}" stroke-width="1.4"/>')
    for k, lab in enumerate("NESW"):
        a = math.radians(k * 90)
        s.append(f'<text x="{(r - 30) * math.sin(a):.1f}" y="{-(r - 30) * math.cos(a) + 7:.1f}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="20" fill="{RED if lab == "N" else INK}">{lab}</text>')
    s.append(f'<g transform="rotate({angle:.1f})"><path d="M0,-62 L9,0 L0,62 L-9,0 Z" fill="{INK}"/><path d="M0,-62 L9,0 L-9,0 Z" fill="{RED}"/></g>'
             f'<circle r="7" fill="{BRASS}" stroke="{BRASS_D}"/>')
    return "".join(s)


def scene5(F, tl, c):
    L = c.L
    sky_piece(F, tl, "sea", 51)
    banner(F, "THE U.S. NAVY", tl, 0.3)
    rows = [(680, 130, 44, "#4d7d9a", 61), (600, 104, 34, "#457590", 62), (470, 86, 26, "#3f6f8d", 63), (370, 70, 20, "#5a8cab", 64)]
    sub_y = 535
    for k, (y0, h, crest, col, seed) in enumerate(rows):
        art, d = wave_art(1440, h, crest, col, seed)
        rock = 26 * math.sin(2 * math.pi * 0.42 * tl + k * 1.7) * prog(tl, 0.6, 1.2)
        rise(F, -720 + rock, y0, 1440, h, art, d, lean(tl, 0.08 * k, 0.7))
    # the submarine rises up through a slot between the waves
    zoff = -130 + 130 * back(prog(tl, L[1] - 0.25, L[1] + 0.75), 1.6)
    peri = 64 * ease_out(prog(tl, L[1] + 0.9, L[1] + 1.4))
    look = L[2]
    head = 1 if int(max(0, tl - look) / 0.55) % 2 == 0 else -1
    if tl > L[1] - 0.3:
        bob = 4 * math.sin(2 * math.pi * 0.42 * tl)
        art = f'<g transform="translate(-250 {-(170 + zoff * 1.4 + bob):.1f}) scale(1.8)">{sub_art(peri, head)}</g>'
        F.stage.append((sub_y, inplane(sub_y, clip_above(art))))
    pop_tag(F, 530, 70, 285, "?", tl, L[2] + 0.45, size=40, rot=-8)
    pop_tag(F, 530, 140, 320, "?", tl, L[2] + 0.85, size=30, rot=10)
    # a crank turns at the front and a rod rocks the waves
    cr = 46
    a = 2 * math.pi * 0.42 * tl
    cx_ = 380
    pin = (cx_ + cr * math.cos(a), 115 + cr * math.sin(a))
    crank = (f'<rect x="{cx_ - 6}" y="-115" width="12" height="115" fill="{BRASS}" stroke="{BRASS_D}"/>'
             f'<circle cx="{cx_}" cy="-115" r="{cr + 6}" fill="#6b3b22" stroke="{INK}" stroke-width="2"/>'
             f'<path d="M{cx_ - cr},-115 H{cx_ + cr} M{cx_},{-115 - cr} V{-115 + cr}" stroke="{INK}" stroke-width="2" transform="rotate({math.degrees(a):.1f} {cx_} -115)"/>'
             f'<line x1="{pin[0]:.1f}" y1="{-pin[1]:.1f}" x2="250" y2="-40" stroke="{BRASS_D}" stroke-width="5"/><line x1="{pin[0]:.1f}" y1="{-pin[1]:.1f}" x2="250" y2="-40" stroke="{BRASS}" stroke-width="2.6"/>'
             f'<circle cx="{pin[0]:.1f}" cy="{-pin[1]:.1f}" r="7" fill="{BRASS}" stroke="{BRASS_D}"/>')
    if tl > 0.9:
        F.stage.append((330, inplane(330, crank)))
    # a compass card rises at the front, its needle spinning, lost
    if tl > L[2] - 0.5:
        sc = back(prog(tl, L[2] - 0.5, L[2] + 0.1), 1.8)
        ang = 260 * (tl - L[2]) + 50 * math.sin(3.1 * tl)
        F.stage.append((320, inplane(320, f'<g transform="translate(-420 {-(138 * sc):.1f}) scale(1 {sc:.3f})">{compass_art(ang)}</g>')))


# ================================================================ globe and satellites (scenes 6 and 7)
GLOBE_C = (0.0, 560.0, 280.0)
GLOBE_R = 200.0


def globe_art():
    r = GLOBE_R
    i = uid("gl")
    s = [f'<circle r="{r + 6}" fill="{CREAM}"/><circle r="{r}" fill="url(#oceanG)"/>',
         f'<clipPath id="{i}"><circle r="{r}"/></clipPath><g clip-path="url(#{i})">']
    for k in (-0.75, -0.4, 0.0, 0.4, 0.75):
        s.append(f'<ellipse cx="0" cy="0" rx="{r * abs(k) + 0.1:.1f}" ry="{r}" fill="none" stroke="#d6e6ee" stroke-width="1.2" opacity="0.45"/>')
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        yy = r * k
        xx = math.sqrt(r * r - yy * yy)
        s.append(f'<line x1="{-xx:.1f}" y1="{yy:.1f}" x2="{xx:.1f}" y2="{yy:.1f}" stroke="#d6e6ee" stroke-width="1.2" opacity="0.45"/>')
    for (cx, cy, rx, ry, seed) in [(-95, -70, 70, 55, 3), (-55, 60, 42, 70, 5), (95, -60, 55, 40, 9), (100, 50, 45, 65, 4), (20, -150, 40, 18, 12)]:
        land = blob(cx, cy, rx, ry, seed)
        s.append(f'<path d="{land}" fill="#8ea676" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>')
    s.append(f'<path d="M{r * 0.2:.0f},{-r} A{r},{r} 0 0 1 {r * 0.2:.0f},{r} A{r * 1.25:.0f},{r} 0 0 0 {r * 0.2:.0f},{-r} Z" fill="url(#hatch)" opacity="0.8"/>')
    s.append("</g>")
    s.append(f'<circle r="{r}" fill="none" stroke="{INK}" stroke-width="2"/>')
    return "".join(s)


def globe_piece(F, tl, t0):
    art = (f'<rect x="190" y="400" width="20" height="80" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.4"/>'
           f'<ellipse cx="200" cy="480" rx="60" ry="10" fill="#6b3b22" stroke="{INK}"/>'
           f'<g transform="translate(200 200)">{globe_art()}</g>')
    sil = "M200,-6 A206,206 0 1 0 200.1,-6 Z M190,400 H210 V480 H190 Z"
    rise(F, -200, GLOBE_C[1], 400, 480, art, sil, lean(tl, t0, 0.8))


def orbit_pts(normal_basis, R, n=96):
    e1, e2 = normal_basis
    return [tuple(GLOBE_C[i] + R * (math.cos(2 * math.pi * k / n) * e1[i] + math.sin(2 * math.pi * k / n) * e2[i]) for i in range(3)) for k in range(n + 1)]


def on_orbit(basis, R, phi):
    e1, e2 = basis
    return tuple(GLOBE_C[i] + R * (math.cos(phi) * e1[i] + math.sin(phi) * e2[i]) for i in range(3))


def transit_art(sx, sy):
    s = [f'<g transform="scale({sx:.3f} {sy:.3f})">',
         f'<line x1="0" y1="-14" x2="0" y2="-58" stroke="{INK}" stroke-width="2.4"/><circle cx="0" cy="-60" r="4" fill="{BRASS}" stroke="{INK}"/>']
    for a in (45, 135, 225, 315):
        s.append(f'<rect x="12" y="-6" width="38" height="12" fill="#3a6dab" stroke="{INK}" stroke-width="1.2" transform="rotate({a})"/>')
    oct_pts = " ".join(f"{17 * math.cos(math.radians(22.5 + 45 * k)):.1f},{17 * math.sin(math.radians(22.5 + 45 * k)):.1f}" for k in range(8))
    s.append(f'<polygon points="{oct_pts}" fill="#e0c06a" stroke="{INK}" stroke-width="1.6"/><polygon points="{oct_pts}" fill="url(#hatch)" opacity="0.5"/>')
    s.append("</g>")
    return "".join(s)


def gps_art(sc):
    return (f'<g transform="scale({sc:.3f})"><rect x="-44" y="-8" width="30" height="16" fill="#3a6dab" stroke="{INK}" stroke-width="1.2"/>'
            f'<rect x="14" y="-8" width="30" height="16" fill="#3a6dab" stroke="{INK}" stroke-width="1.2"/>'
            f'<line x1="-14" y1="0" x2="14" y2="0" stroke="{INK}" stroke-width="2"/>'
            f'<rect x="-10" y="-11" width="20" height="22" fill="#e0c06a" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M-6,11 L0,17 L6,11 Z" fill="#c9cdd2" stroke="{INK}" stroke-width="1"/></g>')


def stamp_impression(F, tl, t_hit):
    if tl < t_hit:
        return
    sc = 1 + 0.12 * (1 - ease_out(prog(tl, t_hit, t_hit + 0.25)))
    art = (f'<g transform="translate(380 -330) rotate(-9) scale({sc:.3f})" opacity="0.9">'
           f'<rect x="-120" y="-56" width="240" height="112" rx="8" fill="none" stroke="#c0392b" stroke-width="7"/>'
           f'<rect x="-108" y="-44" width="216" height="88" rx="5" fill="none" stroke="#c0392b" stroke-width="2"/>'
           f'<text x="0" y="16" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="56" letter-spacing="4" fill="#c0392b">1964</text>'
           f'<text x="0" y="40" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="15" letter-spacing="5" fill="#c0392b">IN SERVICE</text></g>')
    F.stage.append((715, inplane(715, art)))


def stamp_arm(F, tl, t_hit):
    """A rubber stamp on a long brass arm swings in from the top right, strikes the sky, and swings out."""
    if not (t_hit - 0.6 < tl < t_hit + 0.9):
        return
    pivot = (900.0, 900.0)
    target = (380.0, 330.0)
    L = math.hypot(target[0] - pivot[0], target[1] - pivot[1])
    a_hit = math.atan2(target[1] - pivot[1], target[0] - pivot[0])
    a_out = a_hit + math.radians(55)
    if tl < t_hit:
        a = lerp(a_out, a_hit, ease_in(prog(tl, t_hit - 0.6, t_hit)))
    else:
        a = lerp(a_hit, a_out, smooth(prog(tl, t_hit + 0.2, t_hit + 0.9)))
    hx, hz = pivot[0] + L * math.cos(a), pivot[1] + L * math.sin(a)
    press = 0.85 if t_hit <= tl < t_hit + 0.15 else 1.0
    art = (f'<line x1="{pivot[0]}" y1="{-pivot[1]}" x2="{hx:.1f}" y2="{-hz:.1f}" stroke="{BRASS_D}" stroke-width="9"/>'
           f'<line x1="{pivot[0]}" y1="{-pivot[1]}" x2="{hx:.1f}" y2="{-hz:.1f}" stroke="{BRASS}" stroke-width="5"/>'
           f'<g transform="translate({hx:.1f} {-hz:.1f}) rotate(-9) scale({press:.2f})">'
           f'<rect x="-128" y="-64" width="256" height="128" rx="10" fill="#6b3b22" stroke="{INK}" stroke-width="2.4"/>'
           f'<rect x="-112" y="-48" width="224" height="96" rx="6" fill="#8a4b2c" stroke="{INK}" stroke-width="1.4"/>'
           f'<ellipse cx="0" cy="0" rx="40" ry="30" fill="#3a2016" stroke="{INK}" stroke-width="1.6"/></g>')
    F.stage.append((690, inplane(690, art)))


TRANSIT_ORBITS = [((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0), (0.0, 0.0, 1.0)) for a in (15, 62, 118)]


def scene6(F, tl, c):
    L = c.L
    sky_piece(F, tl, "space", 61)
    banner(F, "TRANSIT", tl, 0.35, zc_final=440, x=-320)
    globe_piece(F, tl, 0.0)
    g = back(prog(tl, 0.55, 1.35), 1.4)
    for k, basis in enumerate(TRANSIT_ORBITS):
        R = 300 * g
        if R > 5:
            wire3d(F, orbit_pts(basis, R))
        t_on = L[1] + 0.15 + 0.3 * k
        if tl > t_on and R > 5:
            u = prog(tl, t_on, t_on + 0.5)
            sx, sy = max(0.05, back(u, 1.8)), max(0.05, back(prog(tl, t_on + 0.12, t_on + 0.62), 1.8))
            phi = math.radians(200 + 70 * k) + 0.9 * (tl - t_on)
            p = on_orbit(basis, R, phi)
            F.stage.append((p[1] - 0.5, inplane(p[1], f'<g transform="translate({p[0]:.1f} {-p[2]:.1f})">{transit_art(sx, sy)}</g>')))
    # ships report in: little red pins pop onto the globe's oceans
    pins = [(-140, 20), (-20, -10), (40, 120), (150, -110), (-110, 140)]
    for j, (gx, gy) in enumerate(pins):
        sc = back(prog(tl, L[2] + 0.7 + 0.14 * j, L[2] + 0.9 + 0.14 * j), 2.2)
        if sc > 0.01:
            x, z = GLOBE_C[0] + gx, GLOBE_C[2] - gy
            art = (f'<g transform="translate({x:.1f} {-z:.1f}) scale({sc:.3f})">'
                   f'<line x1="0" y1="0" x2="0" y2="-26" stroke="#8a8f96" stroke-width="2.4"/><circle cx="0" cy="-30" r="8" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
                   f'<path d="M-12,4 L12,4 L8,10 L-8,10 Z" fill="#2e3a4a" stroke="{INK}" stroke-width="0.8"/></g>')
            F.stage.append((GLOBE_C[1] - 2, inplane(GLOBE_C[1] - 2, art)))
    t_hit = L[2] + 0.45
    stamp_impression(F, tl, t_hit)
    stamp_arm(F, tl, t_hit)


GPS_ORBITS = []
for _k in range(6):
    _O = math.radians(60 * _k + 10)
    _i = math.radians(55)
    GPS_ORBITS.append(((math.cos(_O), math.sin(_O), 0.0), (-math.sin(_O) * math.cos(_i), math.cos(_O) * math.cos(_i), math.sin(_i))))
GPS_COUNTS = [5, 5, 5, 5, 6, 5]


def counter_art(n, flipping):
    s = [f'<rect x="-8" y="140" width="16" height="60" fill="{BRASS}" stroke="{BRASS_D}"/>',
         f'<rect x="-110" y="0" width="220" height="146" rx="8" fill="#6b3b22" stroke="{INK}" stroke-width="2"/>',
         f'<text x="0" y="132" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="17" letter-spacing="4" fill="#f1e5c4">SATELLITES</text>']
    for j, d in enumerate(f"{n:02d}"):
        x = -76 + j * 80
        sy = 0.25 if flipping[j] else 1.0
        s.append(f'<g transform="translate({x + 36} 60) scale(1 {sy})"><rect x="-36" y="-46" width="72" height="92" rx="5" fill="#1f1b18" stroke="{INK}" stroke-width="1.5"/>'
                 f'<line x1="-36" y1="0" x2="36" y2="0" stroke="#000" stroke-width="2"/>'
                 f'<text x="0" y="26" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="70" fill="#f1e5c4">{d}</text></g>')
    return "".join(s)


def phone_art(tl, t_pin):
    s = [f'<rect x="0" y="0" width="240" height="420" rx="34" fill="#2a2a2e" stroke="{INK}" stroke-width="2.4"/>',
         f'<rect x="14" y="40" width="212" height="340" rx="10" fill="url(#screenG)"/>']
    i = uid("ph")
    s.append(f'<clipPath id="{i}"><rect x="14" y="40" width="212" height="340" rx="10"/></clipPath><g clip-path="url(#{i})">')
    s.append('<path d="M14,250 C70,230 120,270 226,215" stroke="#8fc1e0" stroke-width="16" fill="none"/>')
    s.append('<rect x="130" y="70" width="80" height="70" fill="#b9d49b"/>')
    for y in (110, 170, 300, 350):
        s.append(f'<line x1="14" y1="{y}" x2="226" y2="{y - 20}" stroke="#ffffff" stroke-width="7"/>')
    for x in (60, 120, 180):
        s.append(f'<line x1="{x}" y1="40" x2="{x + 15}" y2="380" stroke="#ffffff" stroke-width="6"/>')
    s.append(f'<text x="168" y="112" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#4c6b3c">park</text>')
    s.append(f'<rect x="38" y="300" width="74" height="24" rx="4" fill="#efe2c2" stroke="{INK}" stroke-width="1"/>'
             f'<text x="75" y="317" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{INK}">coffee ☕</text>')
    if tl > t_pin:
        u = prog(tl, t_pin, t_pin + 0.5)
        yy = lerp(-120, 230, back(u, 1.6))
        if u >= 1:
            for j in range(3):
                ph = ((tl - t_pin - 0.5) / 1.2 + j / 3) % 1
                s.append(f'<circle cx="120" cy="230" r="{10 + 60 * ph:.1f}" fill="none" stroke="#3a8bff" stroke-width="{3 * (1 - ph):.1f}"/>')
        s.append(f'<circle cx="120" cy="230" r="34" fill="url(#glowB)" opacity="{min(1, u):.2f}"/>')
        s.append(f'<line x1="120" y1="{yy - 16:.1f}" x2="120" y2="-400" stroke="{INK}" stroke-width="1.2" opacity="{1 - u * 0.7:.2f}"/>')
        s.append(f'<circle cx="120" cy="{yy:.1f}" r="13" fill="#3a8bff" stroke="#fff" stroke-width="4"/>')
    s.append("</g>")
    s.append('<rect x="95" y="16" width="50" height="8" rx="4" fill="#111"/>')
    return "".join(s)


def scene7(F, tl, c):
    L = c.L
    sky_piece(F, tl, "space", 71)
    banner(F, "GPS · TODAY", tl, L[1] - 0.3, zc_final=440, x=-320)
    fold = smooth(prog(tl, L[2] - 0.3, L[2] + 0.25))
    ce = mp.CAM["ce"]
    if fold < 0.999:  # globe and its orbits fold away for the phone
        mp.CAM["ce"] = ce * (1 - fold)
        globe_piece(F, tl, 0.0)
        idx = 0
        for k, basis in enumerate(GPS_ORBITS):
            g = back(prog(tl, 0.4 + 0.1 * k, 1.2 + 0.1 * k), 1.4)
            R = 300 * g
            if R > 5:
                wire3d(F, orbit_pts(basis, R), width=2.4)
            for j in range(GPS_COUNTS[k]):
                ta = L[1] + 0.05 + idx * 0.068
                idx += 1
                sc = back(prog(tl, ta, ta + 0.3), 2.0)
                if sc > 0.01 and R > 5:
                    phi = 2 * math.pi * j / GPS_COUNTS[k] + k * 0.5 + 0.35 * tl
                    p = on_orbit(basis, R, phi)
                    F.stage.append((p[1] - 0.5, inplane(p[1], f'<g transform="translate({p[0]:.1f} {-p[2]:.1f})">{gps_art(0.9 * sc)}</g>')))
        mp.CAM["ce"] = ce
    # the counter card flips its digits as each satellite arrives
    if tl > L[1] - 0.45:
        n = sum(1 for i in range(31) if tl >= L[1] + 0.05 + i * 0.068 + 0.12)
        prev = sum(1 for i in range(31) if tl - 0.05 >= L[1] + 0.05 + i * 0.068 + 0.12)
        flipping = [f"{n:02d}"[j] != f"{prev:02d}"[j] for j in range(2)]
        sc = back(prog(tl, L[1] - 0.45, L[1] + 0.1), 1.8)
        F.stage.append((330, inplane(330, f'<g transform="translate(-385 {-200 * sc:.1f}) scale(1 {sc:.3f})">{counter_art(n, flipping)}</g>')))
    # a paper phone rises with a map, and a blue dot drops onto it
    if tl > L[2] - 0.1:
        rise(F, -120, 420, 240, 420, phone_art(tl, L[2] + 0.6), "M0,0 H240 V420 H0 Z", lean(tl, L[2] - 0.05, 0.65), shadow=0.35)


# ================================================================ scene 8: the end
def scene8(F, tl, c):
    L = c.L
    sky_piece(F, tl, "night", 81)
    far_hills(F, tl, 0.1, seed=9)
    if tl > 0.6:
        p0, p1, p2 = (-640.0, 330.0), (0.0, 600.0), (640.0, 330.0)
        s = prog(tl, 0.6, c.E[0] + 1.0)
        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0]
        z = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1]
        groove = f'M{p0[0]},{-p0[1]} Q{p1[0]},{-p1[1]} {p2[0]},{-p2[1]}'
        art = (f'<path d="{groove}" stroke="#0a1220" stroke-width="7" fill="none" opacity="0.9"/>'
               f'<g transform="translate({x:.1f} {-z - 30:.1f})">{sputnik_art(0.7, 0, 1.0, beep_rings(tl, 0.85, 0.8))}</g>')
        F.stage.append((712, inplane(712, art)))
    rise(F, -560, 520, 250, 215, lab_art(1.0, 1.0), LAB_SIL, lean(tl, 0.1), scale=0.9)
    rise(F, -150, 400, 150, 110, physicists_art(), PHYS_SIL, lean(tl, 0.25, 0.7), scale=2.0)


STAGES = {2: scene2, 3: scene3, 4: scene4, 5: scene5, 6: scene6, 7: scene7, 8: scene8}


def draw_stage(F, k, tl):
    if k == 1:
        s1.stage(F, tl)
    else:
        STAGES[k](F, tl, Ctx(k))


# ================================================================ camera
def interp(keys, t):
    for i in range(len(keys) - 1):
        t0, *a = keys[i]
        t1, *b = keys[i + 1]
        if t <= t1 or i == len(keys) - 2:
            break
    u = smooth(prog(t, t0, t1))
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u), tuple(lerp(p, q, u) for p, q in zip(a[3], b[3])))


def cam_keys(k):
    c = Ctx(k)
    L, E, D = c.L, c.E, c.D
    base = (5, 9)
    if k == 2:
        return [(0, *base, 1.72, (0, 560, 235)), (L[1] - 0.2, *base, 1.8, (-60, 530, 215)), (L[1] + 1.0, 5, 9, 2.0, (-40, 470, 175)),
                (L[2] + 0.2, 5, 9, 1.95, (150, 500, 200)), (D, 5, 9, 1.85, (60, 520, 215))]
    if k == 3:
        return [(0, *base, 1.7, (-120, 560, 245)), (L[1], *base, 1.72, (-20, 560, 250)), (L[3], *base, 1.75, (120, 560, 250)),
                (D, *base, 1.85, (160, 560, 260))]
    if k == 4:
        return [(0, *base, 1.85, (-220, 520, 215)), (L[1] - 0.1, *base, 1.75, (-80, 520, 245)), (L[2] + 0.2, *base, 1.72, (130, 560, 235)),
                (L[3] + 0.8, *base, 1.68, (60, 560, 235)), (D, *base, 1.7, (40, 560, 235))]
    if k == 5:
        return [(0, *base, 1.72, (0, 560, 210)), (L[1] + 0.2, *base, 2.05, (80, 530, 150)), (L[2] + 0.2, *base, 1.85, (-60, 520, 180)),
                (D, *base, 1.8, (0, 530, 195))]
    if k == 6:
        return [(0, *base, 1.66, (0, 560, 275)), (L[1], *base, 1.82, (0, 560, 285)), (L[2], *base, 1.72, (90, 600, 300)),
                (D, *base, 1.75, (60, 590, 290))]
    if k == 7:
        return [(0, *base, 1.62, (0, 560, 285)), (L[1] + 1.0, *base, 1.7, (0, 560, 285)), (L[2] + 0.2, *base, 1.95, (0, 430, 215)),
                (D, *base, 2.0, (0, 430, 215))]
    if k == 8:
        c0 = E[0] + 0.25
        return [(0, *base, 1.75, (0, 540, 230)), (c0, *base, 1.8, (0, 540, 230)), (c0 + 1.3, 12, 20, 1.2, (326, 420, -20)),
                (c0 + 3.4, 14, 22, 1.05, (326, 420, 20))]


def cam_end(k):
    if k == 1:
        return interp(s1.KEYS, SCENES[1]["end"])
    s = SCENES[k]
    return interp(cam_keys(k), s["end"] - s["t0"])


def cam_at(t):
    k = scene_at(t)
    if k == 1:
        return interp(s1.KEYS, t)
    s = SCENES[k]
    tlen = turn_len(s["pages"])
    if t < s["turn"] + tlen:
        a = cam_end(k - 1)
        b = interp(cam_keys(k), 0.0)
        u = prog(t, s["turn"], s["turn"] + tlen)
        p = tuple(lerp(x, y, smooth(u)) for x, y in zip(a[:3], b[:3]))
        T = tuple(lerp(x, y, smooth(u)) for x, y in zip(a[3], b[3]))
        bump = math.sin(math.pi * u)
        return (p[0], p[1] + 12 * bump, p[2] * (1 - 0.3 * bump), (T[0] * (1 - bump), T[1] - 120 * bump, T[2] - 170 * bump))
    return interp(cam_keys(k), t - s["t0"])


def apply_cam(p):
    az, el, S, T = p
    mp.set_cam(az, el)
    mp.CAM["S"] = S
    l = mp.lin(T)
    mp.CAM["CX"], mp.CAM["CY"] = W / 2 - l[0], H / 2 - l[1]


# ================================================================ captions
def caption(t):
    cur = None
    for i, (st, dur, txt, fname) in enumerate(ALL_LINES):
        nxt = ALL_LINES[i + 1][0] if i + 1 < len(ALL_LINES) else DUR + 1
        until = min(nxt - 0.05, st + dur + 0.6)
        if st - 0.05 <= t < until:
            cur = (st, dur, txt, fname)
    if cur is None:
        return ""
    st, dur, txt, fname = cur
    wt = WORD_TIMES.get(fname)
    words = words_of(txt)
    space = CAP_FONT.getlength(" ")
    widths = [CAP_FONT.getlength(w) for w, _ in words]
    total = sum(widths) + space * (len(words) - 1)
    weights = [wt for _, wt in words]
    t_a, t_b = st + 0.1, st + dur - 0.25
    pop = back(prog(t, st - 0.05, st + 0.2), 1.6)
    sw, sh = total + 120, 96
    rnd = random.Random(int(st * 10))
    top = " ".join(f"L{x:.0f},{-sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(-sw / 2) + 30, int(sw / 2), 30))
    bot = " ".join(f"L{x:.0f},{sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(sw / 2) - 30, int(-sw / 2), -30))
    strip = (f"M{-sw / 2:.0f},{-sh / 2:.0f} {top} L{sw / 2:.0f},{-sh / 2:.0f} L{sw / 2:.0f},{sh / 2:.0f} {bot} "
             f"L{-sw / 2:.0f},{sh / 2:.0f} Z")
    out = [f'<g transform="translate({W / 2} 990) scale(1 {max(pop, 0.01):.3f})">',
           f'<path d="{strip}" fill="#1c1008" opacity="0.35" transform="translate(6 8)" filter="url(#sblur)"/>',
           f'<path d="{strip}" fill="#f1e6c9" stroke="{INK}" stroke-width="2"/>',
           f'<path d="M{-sw / 2 + 12:.0f},{-sh / 2 + 10:.0f} H{sw / 2 - 12:.0f} M{-sw / 2 + 12:.0f},{sh / 2 - 10:.0f} H{sw / 2 - 12:.0f}" stroke="{INK}" stroke-width="0.8" opacity="0.45"/>']
    x = -total / 2
    acc = 0
    for j, ((word, w8), wd) in enumerate(zip(words, widths)):
        if wt and len(wt) == len(words):
            t_w = st + wt[j][1] - 0.04
        else:
            t_w = t_a + (t_b - t_a) * acc / sum(weights)
        acc += w8
        sc = back(prog(t, t_w, t_w + 0.18), 2.2)
        if sc > 0.01:
            cx = x + wd / 2
            out.append(f'<text x="{x:.1f}" y="19" font-family="Baskerville, serif" font-size="56" fill="{INK}" '
                       f'transform="translate({cx:.1f} 0) scale({sc:.3f}) translate({-cx:.1f} 0)">{word}</text>')
        x += wd + space
    out.append("</g>")
    return "".join(out)


# ================================================================ the closing book (scene 8)
def closing_book(F, b_deg, left_art, right_art):
    b = math.radians(b_deg)
    cb, sb = math.cos(b), math.sin(b)

    def P(p):
        return (p[0] * cb - p[2] * sb, p[1], p[0] * sb + p[2] * cb)

    def Vv(v):
        return (v[0] * cb - v[2] * sb, v[1], v[0] * sb + v[2] * cb)

    def I(p):
        return p
    s1.desk_shadow(F, s1.corners(0, CW, CY0, CY1, -45, 0) + [P(q) for q in s1.corners(0, CW, CY0, CY1, 0, 45)], op=0.45)
    s1.box(F, 0, CW, CY0, CY1, -45, PZ, {"top": s1.solid("#5c1d17"), "tail": s1.solid("#3a110d"), "right": s1.solid("#3a110d")}, I, I)
    s1.box(F, 0, PW, 0, PD, PZ, 0, {"top": right_art, "tail": s1.edges(), "right": s1.edges()}, I, I)

    def board():
        s1.box(F, 0, CW, CY0, CY1, -PZ, 45, {"top": s1.cover_art, "bottom": s1.solid("#5c1d17"), "tail": s1.solid("#3a110d"),
                                             "right": s1.solid("#3a110d"), "head": s1.solid("#3a110d")}, P, Vv)

    def pages():
        s1.box(F, 0, PW, 0, PD, 0, -PZ, {"bottom": left_art, "tail": s1.edges(), "right": s1.edges(), "head": s1.edges()}, P, Vv)
    if b < math.pi / 2:
        pages()
        board()
    else:
        board()
        pages()


# ================================================================ frame
def compose(F_layers, t, shake=(0.0, 0.0), fade=0.0):
    body = []
    for layer in F_layers:
        body += layer
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', film_defs(),
                      f'<g transform="translate({shake[0]:.1f} {shake[1]:.1f})"><g filter="url(#grain)">'] + body +
                     ["</g>", f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#lamp)"/>',
                      f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#vignette)"/></g>',
                      caption(t),
                      f'<rect width="{W}" height="{H}" fill="#000" opacity="{fade:.3f}"/>' if fade > 0 else "", "</svg>"])


def stage_layer(F):
    out = [f'<clipPath id="{uid("pc")}"><polygon points="{mp.poly([(-PW, 0, 0), (PW, 0, 0), (PW, PD, 0), (-PW, PD, 0)])}"/></clipPath>']
    cid = out[0].split('id="', 1)[1].split('"', 1)[0]
    out.append(f'<g clip-path="url(#{cid})">{"".join(F.shadows)}</g>')
    out += [svg for _, svg in sorted(F.stage, key=lambda s: -s[0])]
    return out


def shake_at(t, t_hit, amp=10.0):
    tau = t - t_hit
    if 0 <= tau < 0.6:
        return (amp * math.exp(-9 * tau) * math.sin(70 * tau), amp * 1.2 * math.exp(-9 * tau) * math.sin(55 * tau + 1))
    return (0.0, 0.0)


def frame(t):
    _uid[0] = 0
    k = scene_at(t)
    apply_cam(cam_at(t))
    base = mp.Frame()
    mp.environment(base, DZ, 1500)
    if k == 1:
        if t < s1.T_OPEN0:
            s1.closed_book(base, t)
        elif t < s1.T_OPEN:
            s1.opening_book(base, t)
        else:
            s1.open_book(base)
        layers = [base.o]
        if t >= s1.T_OPEN:
            st = mp.Frame()
            s1.stage(st, t)
            layers.append(stage_layer(st))
        dust = mp.Frame()
        dust.add(s1.dust(t))
        return compose(layers + [dust.o], t, shake_at(t, s1.T_LAND, 10.5))

    s = SCENES[k]
    tl = t - s["t0"]
    tlen = turn_len(s["pages"])
    spread_new = SPREADS[k]
    shake = (0.0, 0.0)
    fade = 0.0
    if k == 8:
        c = Ctx(8)
        c0 = s["t0"] + c.E[0] + 0.25
        if t >= c0 + 0.45:  # the book closes
            b = 180 * (1 - ease_io(prog(t, c0 + 0.45, c0 + 1.25)))
            if b > 0.5:
                closing_book(base, b, page_art(SPREADS[8][0], "L"), page_art(SPREADS[8][1], "R"))
            else:
                s1.closed_book(base, 3.0)
                fl = t - (c0 + 1.25)
                if fl > 0.3:  # one tiny Sputnik slips out of the top of the pages and floats away
                    z = -40 + 300 * ease_out(prog(fl, 0.3, 2.0))
                    x = 430 + 40 * math.sin(fl * 1.5)
                    rings = beep_rings(fl, 0.9, 1.1, 2, 46, 100)
                    art = clip_above(f'<g transform="translate({x:.1f} {-z:.1f})">{sputnik_art(0.6, 8 * math.sin(fl * 2), ease_out(prog(fl, 0.6, 1.0)), rings)}</g>')
                    base.add(inplane(850, f'<g transform="translate(0 -45)">{art}</g>'))
            shake = shake_at(t, c0 + 1.25, 8)
            fade = prog(t, DUR - 0.6, DUR)
            return compose([base.o], t, shake, fade)
    in_turn = t < s["turn"] + tlen
    left_entry = SPREADS[k - 1][0] if in_turn else spread_new[0]
    book_base(base, page_art(left_entry, "L"), page_art(spread_new[1], "R"))
    layers = [base.o]
    if in_turn:
        prev = k - 1
        kq = 1 - smooth(prog(t, s["turn"], s["turn"] + 0.42))
        if kq > 0.01:  # the old pop-up folds down flat into its pages
            old = mp.Frame()
            ce = mp.CAM["ce"]
            mp.CAM["ce"] = ce * kq
            draw_stage(old, prev, SCENES[prev]["end"] - SCENES[prev]["t0"])
            mp.CAM["ce"] = ce
            layers.append(stage_layer(old))
        leaf = mp.Frame()
        pages = s["pages"]
        for j in range(pages):
            a0 = s["turn"] + 0.24 * j
            u = prog(t, a0, a0 + TURN)
            if 0 < u < 1:
                th = 180 * ease_io(u)
                if pages == 1 or j == pages - 1:
                    front, backp = page_art(SPREADS[k - 1][1], "R"), page_art(spread_new[0], "L")
                else:
                    blank = (("", "", []))
                    front, backp = page_art(blank, "R"), page_art(blank, "L")
                turning_page(leaf, th, front, backp, lag=28 * math.sin(math.pi * u))
            elif u >= 1 and j < pages - 1:
                pass
        layers.append(leaf.o)
    if tl >= 0:
        new = mp.Frame()
        squash = 1.0
        if k == 8:
            squash = 1 - smooth(prog(t, s["t0"] + Ctx(8).E[0] + 0.25, s["t0"] + Ctx(8).E[0] + 0.67))
        ce = mp.CAM["ce"]
        mp.CAM["ce"] = ce * max(squash, 0.001)
        draw_stage(new, k, tl)
        mp.CAM["ce"] = ce
        layers.append(stage_layer(new))
    if k == 6:
        shake = shake_at(tl, Ctx(6).L[2] + 0.45, 9)
    return compose(layers, t, shake, fade)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test = HERE / "svgFtest"
        test.mkdir(exist_ok=True)
        for arg in sys.argv[1:]:
            t = float(arg)
            (test / f"t_{t:06.2f}.svg").write_text(frame(t))
        print("timeline:", {k: (round(v["turn"], 2), round(v["t0"], 2), round(v["end"], 2)) for k, v in SCENES.items()}, "DUR", round(DUR, 2))
    else:
        OUT.mkdir(exist_ok=True)
        n = int(round(DUR * FPS))
        for i in range(n):
            (OUT / f"f{i:04d}.svg").write_text(frame(i / FPS))
        # a shorter timeline must not leave frames from an earlier, longer render behind
        for folder, ext in ((OUT, "svg"), (HERE / "pngF", "png")):
            for old in folder.glob(f"f*.{ext}"):
                if old.stem[1:].isdigit() and int(old.stem[1:]) >= n:
                    old.unlink()
        print("wrote", n, "frames to", OUT, "duration", round(DUR, 2))
