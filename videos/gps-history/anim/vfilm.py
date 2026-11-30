"""The whole GPS film in the vertical (9:16, 1080x1920) layout, for Instagram Stories/Reels and YouTube Shorts.

The book is bound at the top like a pop-up theatre (see vertical.py). Scene 1 comes from vscene1.py.
Between scenes the floor page swings up like a calendar leaf: it folds the old pop-up flat against
its backdrop, its back becomes the new backdrop, and the new pop-up rises with it, so there is no
dead time. The voice starts 0.3 s into each flip and every scene's read plays as one unbroken file.
At the end the book closes and stands back up, so the last frame matches the first and the film loops.

  python3 vfilm.py              every frame into vsvgF/
  python3 vfilm.py 12.5 30      test moments into vtestF/
"""
import json
import math
import random
import sys
from pathlib import Path

import film as fh
import scene1 as s1
import vertical as v
import vscene1 as vs
from scene1 import mp, INK, CREAM, RED, HEAD, FONT, BRASS, BRASS_D, place, facing, box, edges, solid, back, ease_in, ease_out, ease_io, prog, smooth, lerp, star4
from vertical import W, H, DZ, CWV, PHV, PWV, OPEN

HERE = Path(__file__).resolve().parent
FPS = 30
VO = json.loads((HERE / "vo" / "lines.json").read_text())
FLIP, RIFFLE, LEAD, HOLD = 0.62, 0.13, 0.30, 0.15
CLOSE0, CLOSE, STAND, END_HOLD = 0.20, 0.62, 0.85, 0.40
NEAR = vs.NEAR

DEFS_V = """<defs>
<linearGradient id="duskV" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1050">
  <stop offset="0" stop-color="#16223a"/><stop offset="0.45" stop-color="#3a4d6c"/><stop offset="0.75" stop-color="#8a7a80"/><stop offset="1" stop-color="#c49a7a"/></linearGradient>
<linearGradient id="spaceV" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1050">
  <stop offset="0" stop-color="#04060d"/><stop offset="1" stop-color="#18223e"/></linearGradient>
<linearGradient id="blankV" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1050">
  <stop offset="0" stop-color="#1b2740"/><stop offset="1" stop-color="#2c3f5c"/></linearGradient>
</defs>"""


# ================================================================ timeline
def flip_len(pages):
    return FLIP + RIFFLE * (pages - 1)


def build():
    by = {}
    for m in VO:
        by.setdefault(m["scene"], []).append(m)
    sc = {1: dict(t0=0.0, pages=0, lines=list(zip(vs.STARTS, by[1])))}
    st, m = sc[1]["lines"][-1]
    sc[1]["end"] = st + m["dur"] + HOLD
    prev = sc[1]["end"]
    for k in range(2, 9):
        pages = 3 if k == 7 else 1
        t0 = prev
        st = t0 + LEAD + RIFFLE * (pages - 1)
        lines = []
        for m in by[k]:               # one continuous read: the lines play back to back
            lines.append((st, m))
            st += m["dur"]
        end = st + (CLOSE0 + CLOSE + STAND + END_HOLD if k == 8 else HOLD)
        sc[k] = dict(t0=t0, pages=pages, lines=lines, end=end, last=st)
        prev = end
    return sc


SC = build()
DUR = SC[8]["end"]
ALL = [ln for k in range(1, 9) for ln in SC[k]["lines"]]


class Ctx:
    def __init__(self, k):
        s = SC[k]
        self.L = [st - s["t0"] for st, _ in s["lines"]]
        self.E = [st + m["dur"] - s["t0"] for st, m in s["lines"]]
        self.D = s["end"] - s["t0"]


CTX = {k: Ctx(k) for k in range(1, 9)}


def scene_at(t):
    k = 1
    for j in range(2, 9):
        if t >= SC[j]["t0"]:
            k = j
    return k


# ================================================================ camera (always expressed as where vs.REF lands on screen)
v.camera(0, 14, 1.42, (0, 0, 0), (540, 1450))
P0 = mp.proj(vs.REF)
ANCHOR = (540.0, 760.0)


def base_params(tl, D):
    S = 1.42 + 0.035 * smooth(prog(tl, FLIP, D))
    k = S / 1.42
    return (0.0, 14.0, S, (ANCHOR[0] + (P0[0] - ANCHOR[0]) * k, ANCHOR[1] + (P0[1] - ANCHOR[1]) * k))


def vs_params(t):
    K = vs.KEYS
    for i in range(len(K) - 1):
        if t <= K[i + 1][0] or i == len(K) - 2:
            break
    t0, *a = K[i]
    t1, *b = K[i + 1]
    u = smooth(prog(t, t0, t1))
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u), (lerp(a[3][0], b[3][0], u), lerp(a[3][1], b[3][1], u)))


def mix(a, b, u):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u), (lerp(a[3][0], b[3][0], u), lerp(a[3][1], b[3][1], u)))


def end_params(k):
    if k == 1:
        return vs_params(SC[1]["end"])
    return base_params(SC[k]["end"] - SC[k]["t0"], CTX[k].D)


def cam_params(t):
    k = scene_at(t)
    if k == 1:
        return vs_params(t)
    s, c = SC[k], CTX[k]
    tl = t - s["t0"]
    fl = flip_len(s["pages"])
    if tl < fl:
        return mix(end_params(k - 1), base_params(fl, c.D), smooth(prog(tl, 0, fl)))
    if k == 8:
        t_stand = c.E[0] + CLOSE0 + CLOSE
        if tl > t_stand:
            return mix(base_params(t_stand, c.D), vs_params(0.0), smooth(prog(tl, t_stand, t_stand + STAND)))
    return base_params(tl, c.D)


def apply(p):
    v.camera(p[0], p[1], p[2], vs.REF, p[3])


# ================================================================ pages
def plate(variant, seed):
    """An upper page: an engraved plate in a cream margin (night sky, dusk over the sea, deep space, or a plain one)."""
    w, h, m = PWV, PHV, 26
    rs = random.Random(seed)
    grad = {"night": "skyV", "sea": "duskV", "space": "spaceV", "blank": "blankV"}[variant]
    cid = f"plate{seed}"
    s = [f'<rect width="{w}" height="{h}" fill="url(#pageR)"/>',
         f'<clipPath id="{cid}"><rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}"/></clipPath><g clip-path="url(#{cid})">',
         f'<rect width="{w}" height="{h}" fill="url(#{grad})"/><rect width="{w}" height="{h}" fill="url(#hatchH)" opacity="0.4"/>']
    if variant == "space":
        s.append(f'<ellipse cx="{w * 0.45}" cy="{h * 0.35}" rx="{w * 0.8}" ry="90" fill="#7b6aa8" opacity="0.12" transform="rotate(-50 {w * 0.45} {h * 0.35})" filter="url(#soft)"/>')
        for _ in range(260):
            s.append(f'<circle cx="{rs.uniform(m, w - m):.0f}" cy="{rs.uniform(m, h - m):.0f}" r="{rs.uniform(0.8, 1.9):.1f}" fill="#f5ecd2" opacity="{rs.uniform(0.3, 0.9):.2f}"/>')
        n, top = 60, 1.0
    elif variant == "sea":
        n, top = 90, 0.55
        s.append(f'<circle cx="{w * 0.70:.0f}" cy="{h * 0.50:.0f}" r="150" fill="#f4e3bd" opacity="0.10"/>'
                 f'<circle cx="{w * 0.70:.0f}" cy="{h * 0.50:.0f}" r="78" fill="#f4e3bd" opacity="0.95" stroke="{INK}" stroke-width="1.2"/>')
    elif variant == "blank":
        n, top = 40, 1.0
    else:
        s.append(f'<ellipse cx="{w * 0.55}" cy="{h * 0.42}" rx="{w * 0.9}" ry="70" fill="#e9e2cf" opacity="0.09" transform="rotate(-58 {w * 0.55} {h * 0.42})" filter="url(#soft)"/>')
        n, top = 170, 1.0
    for _ in range(n):
        x, y = rs.uniform(m, w - m), rs.uniform(m, m + (h - 2 * m) * top)
        s.append(f'<path d="{star4(x, y, rs.choice([2.5, 3, 3.5, 4, 5, 7, 9]))}" fill="#f5ecd2" opacity="{rs.uniform(0.5, 1):.2f}"/>')
    s.append("</g>")
    s.append(f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" fill="none" stroke="{INK}" stroke-width="2"/>')
    s.append(f'<rect x="{m - 8}" y="{m - 8}" width="{w - 2 * m + 16}" height="{h - 2 * m + 16}" fill="none" stroke="{INK}" stroke-width="0.8" opacity="0.6"/>')
    return "".join(s)


def floor_art(entry, seed):
    head, tail, lines = entry
    w, h = PWV, PHV
    rnd = random.Random(seed)
    s = [f'<rect width="{w}" height="{h}" fill="url(#pageL)"/>']
    s += [f'<circle cx="{rnd.uniform(20, w - 20):.0f}" cy="{rnd.uniform(20, h - 20):.0f}" r="{rnd.uniform(3, 14):.1f}" fill="#b08a4e" opacity="{rnd.uniform(0.05, 0.12):.2f}"/>' for _ in range(16)]
    s.append(f'<rect x="22" y="22" width="{w - 44}" height="{h - 44}" fill="none" stroke="{INK}" stroke-width="1.6" opacity="0.6"/>')
    if head:
        s.append(f'<g transform="translate(40 {h - 210})">'
                 f'<text x="0" y="38" font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2" fill="{INK}">{head}'
                 f'<tspan font-style="italic" font-size="28">{tail}</tspan></text>'
                 f'<line x1="0" y1="52" x2="{w - 80}" y2="52" stroke="{INK}" stroke-width="1.4"/>')
        for i, line in enumerate(lines):
            s.append(f'<text x="0" y="{84 + i * 27}" font-family="Baskerville, serif" font-size="20.5" fill="{INK}">{line}</text>')
        s.append("</g>")
    else:
        for i in range(14):
            y = 120 + i * 58
            s.append(f'<line x1="60" y1="{y}" x2="{w - 60 - rnd.uniform(0, 160):.0f}" y2="{y}" stroke="#b9a57d" stroke-width="3" opacity="0.5"/>')
    return "".join(s)


BACK = {1: v.backdrop_art(PWV, PHV), 2: plate("night", 21), 3: plate("night", 31), 4: plate("night", 41),
        5: plate("sea", 51), 6: plate("space", 61), 7: plate("space", 71), 8: plate("night", 81)}
FLOOR = {1: v.floor_page_art(PWV, PHV)}
for _k in range(2, 9):
    FLOOR[_k] = floor_art(fh.SPREADS[_k][0], 100 + _k)
BLANK_TOP = floor_art(("", "", []), 199)
BLANK_UNDER = plate("blank", 98)


def floor_block(F, art):
    I = lambda p: p  # noqa: E731
    F.add(f'<polygon points="{mp.poly([(-CWV / 2 - 10, NEAR - 14, DZ), (CWV / 2 + 10, NEAR - 14, DZ), (CWV / 2 + 40, 60, DZ), (-CWV / 2 + 30, 60, DZ)])}" '
          f'fill="#0c0604" opacity="0.55" filter="url(#sblur)"/>')
    box(F, -CWV / 2, CWV / 2, NEAR, 12, DZ, -35, {"top": solid("#5c1d17"), "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, I, I)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, -35, 0, {"tail": edges(), "left": edges(), "right": edges()}, I, I)
    F.add(place((-PWV / 2, 0, 0), (1, 0, 0), (0, -1, 0), art))


def lid_block(F, alpha, art):
    P, Vv = v.hinge(alpha)
    box(F, -CWV / 2, CWV / 2, NEAR, 12, 35, 45, {"top": vs.cover, "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, P, Vv)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, 0, 35, {"tail": edges(), "left": edges(), "right": edges()}, P, Vv)
    if facing(Vv((0, 0, -1))):
        F.add(leaf_under(P, Vv, art))


def leaf_under(P, Vv, art):
    return place(P((-PWV / 2, -PHV, 0)), Vv((1, 0, 0)), Vv((0, 1, 0)), art)


def leaf_top(P, Vv, art):
    return place(P((-PWV / 2, 0, 0)), Vv((1, 0, 0)), Vv((0, -1, 0)), art)


def leaf_poly(alpha):
    P, _ = v.hinge(alpha)
    return mp.poly([P((-PWV / 2, 0, 0)), P((PWV / 2, 0, 0)), P((PWV / 2, -PHV, 0)), P((-PWV / 2, -PHV, 0))])


def floor_poly():
    return mp.poly([(-PWV / 2, 0, 0), (PWV / 2, 0, 0), (PWV / 2, -PHV, 0), (-PWV / 2, -PHV, 0)])


def clipped(poly, items):
    if not items:
        return ""
    i = fh.uid("cl")
    return f'<clipPath id="{i}"><polygon points="{poly}"/></clipPath><g clip-path="url(#{i})">{"".join(items)}</g>'


def new_stage():
    st = mp.Frame()
    st.sh = {"floor": [], "back": []}
    return st


# ================================================================ pop-up pieces
def piece(F, d, x0, w, h, art, sil, al, theta=None, scale=1.0, lift=0.0, struts=(), tabs=True, op=0.3, stalk=False, bias=0.0):
    """A paper piece hinged on the floor `d` in front of the spine. Without theta it is on a parallel fold
    and stays parallel to the backdrop (`al`); with theta it stands up on its own pull-tab."""
    th = al if theta is None else (theta if al >= OPEN - 0.01 else min(theta, al))
    a = math.radians(th)
    e = (0.0, -math.cos(a), math.sin(a))
    base = (x0, -d, 0.0)
    O = v.add(base, e, lift + h * scale)
    U, V = (1.0, 0.0, 0.0), (0.0, -e[1], -e[2])
    front = facing((0.0, -math.sin(a), -math.cos(a)))
    body = art if front else f'<path d="{sil}" fill="#e3d6b3" stroke="{INK}" stroke-width="1.4"/>'
    F.stage.append((-d + bias, place(O, U, V, f'<g transform="scale({scale})">{body}</g>')))
    if th > 3:
        v.cast(F, O, (scale, 0.0, 0.0), tuple(scale * q for q in V), sil, al, op)
    if stalk and lift > 0:
        xc = x0 + w * scale / 2
        q = [(xc - 13, -d, 0.3), (xc + 13, -d, 0.3), v.add((xc + 13, -d, 0.3), e, lift + 4), v.add((xc - 13, -d, 0.3), e, lift + 4)]
        F.stage.append((-d + 0.4 + bias, f'<polygon points="{mp.poly(q)}" fill="#e9dcbc" stroke="{INK}" stroke-width="1.2"/>'
                                         f'<polyline points="{mp.poly([(xc, -d, 0.3), v.add((xc, -d, 0.3), e, lift)])}" stroke="#a8946c" stroke-width="1"/>'))
    if tabs:
        ww = w * scale
        for xa in (x0 + min(26, ww * 0.1), x0 + ww - min(86, ww * 0.4)):
            F.stage.append((-d + 1, f'<polygon points="{mp.poly([(xa, -d, 0.4), (xa + 60, -d, 0.4), (xa + 50, -d - 26, 0.4), (xa + 10, -d - 26, 0.4)])}" '
                                    f'fill="#e8dcbc" stroke="{INK}" stroke-width="1.1"/>'))
    for (xs, hs) in struts:
        p0 = v.add((xs, -d, 0.0), e, hs)
        p1 = v.add((xs, 0.0, 0.0), up_vec(al), hs)
        hw = 12
        a0, a1 = (p0[0] - hw, p0[1], p0[2]), (p1[0] - hw, p1[1], p1[2])
        m0, m1 = (p0[0], p0[1], p0[2] + 7), (p1[0], p1[1], p1[2] + 7)
        b0, b1 = (p0[0] + hw, p0[1], p0[2]), (p1[0] + hw, p1[1], p1[2])
        F.stage.append((-d / 2, f'<polygon points="{mp.poly([a0, m0, m1, a1])}" fill="#f1e7cf" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
                                f'<polygon points="{mp.poly([m0, b0, b1, m1])}" fill="#d9caa6" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'))

    def world(ax, ay):
        return v.add(v.add(O, U, scale * ax), V, scale * ay)
    return world


def up_vec(alpha):
    a = math.radians(alpha)
    return (0.0, -math.cos(a), math.sin(a))


def pull(tl, t0, dur=0.6, s=1.8):
    """The angle of a piece raised by a pull-tab: flat until t0, then up with a little overshoot."""
    return OPEN * back(prog(tl, t0, t0 + dur), s)


def fplace(F, y, art, al, bias=0.0, x=0.0):
    """Art drawn in a vertical plane at depth y (coordinates x, -z), riding the backdrop's parallel fold."""
    v.aplace(F, (x, y, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, -1.0), art, al, bias)


def on_back(F, art, al, bias=0.0):
    """Art printed or slotted into the backdrop itself (coordinates x, -s with s measured up the page)."""
    e = up_vec(OPEN)
    v.aplace(F, (0.0, -2.0, 0.0), (1.0, 0.0, 0.0), (0.0, -e[1], -e[2]), art, al, bias)


def on_back_pt(x, s_):
    e = up_vec(OPEN)
    return (x, s_ * e[1] - 2.0, s_ * e[2])


def fwire(F, pts, al, bias=0.0, width=3.2):
    A = v.attach(al)
    s1.wire3d(F, [A(p) for p in pts], depth_bias=bias, width=width)


def vbanner(F, label, tl, t0, al, zc=860.0, spin=None):
    if tl < t0:
        return
    w2 = (fh.BANNER_FONT.getlength(label) * 34 / 28 + 5 * len(label)) / 2 + 30
    u = prog(tl, t0, t0 + 0.7)
    z = zc + 560 * (1 - back(u, 2.0))
    sw = 5 * math.exp(-3 * max(0, tl - t0 - 0.65)) * math.sin(2 * math.pi * 1.3 * max(0, tl - t0 - 0.65))
    flip = math.cos(2 * math.pi * ease_io(prog(tl, spin, spin + 0.9))) if spin is not None else 1.0
    s = [f'<g transform="translate(0 {-z:.1f}) rotate({sw:.2f})">']
    for wx in (-w2 + 22, w2 - 22):
        s.append(f'<line x1="{wx:.1f}" y1="-26" x2="{wx:.1f}" y2="{-(1800 - z):.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
                 f'<circle cx="{wx:.1f}" cy="-26" r="3.6" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1"/>')
    s.append(f'<g transform="scale(1 {max(abs(flip), 0.03):.3f})">')
    s.append(f'<path d="M{-w2:.1f},-26 L{w2:.1f},-26 L{w2:.1f},26 L{-w2:.1f},26 Z" fill="{"#efe2c2" if flip > 0 else "#d9c9a0"}" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M{-w2:.1f},-14 L{-w2 - 44:.1f},-14 L{-w2 - 28:.1f},8 L{-w2 - 44:.1f},30 L{-w2 + 15:.1f},30 L{-w2 + 15:.1f},26 L{-w2:.1f},26 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M{w2:.1f},-14 L{w2 + 44:.1f},-14 L{w2 + 28:.1f},8 L{w2 + 44:.1f},30 L{w2 - 15:.1f},30 L{w2 - 15:.1f},26 L{w2:.1f},26 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>')
    if flip > 0:
        s.append(f'<text x="0" y="12" text-anchor="middle" font-family="{HEAD}" font-size="34" font-weight="bold" letter-spacing="5" fill="{INK}">{label}</text>')
    s.append("</g></g>")
    fplace(F, -80.0, "".join(s), al)
    v.acast(F, (-w2, -80.0, z + 26), (1, 0, 0), (0, 0, -1), f"M0,0 H{2 * w2:.0f} V52 H0 Z", al, 0.28)


def vtag(F, y, x, z, label, tl, t0, al, size=34, rot=0.0, col=RED, italic=True):
    sc = back(prog(tl, t0, t0 + 0.22), 2.2)
    if sc > 0.01:
        fplace(F, y, f'<g transform="translate({x:.1f} {-z:.1f}) rotate({rot}) scale({sc:.3f})">{fh.paper_tag(label, size, col, italic)}</g>', al)


def vpin(F, y, x, z, label, tl, t0, al, left=False):
    """A red map pin that drops in on a wire and lands with its point at (x, z), with a little flag."""
    if tl < t0:
        return
    zz = z + 700 * (1 - back(prog(tl, t0, t0 + 0.6), 1.9))
    flag = fh.paper_tag(label, 24, INK, italic=False)
    fx = x - 95 if left else x + 95
    art = (f'<line x1="{x:.1f}" y1="{-zz - 52:.1f}" x2="{x:.1f}" y2="-1800" stroke="{INK}" stroke-width="1.4" opacity="0.8"/>'
           f'<line x1="{x:.1f}" y1="{-zz:.1f}" x2="{x:.1f}" y2="{-zz - 40:.1f}" stroke="#8a8f96" stroke-width="3"/>'
           f'<circle cx="{x:.1f}" cy="{-zz - 46:.1f}" r="12" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'
           f'<circle cx="{x - 3:.1f}" cy="{-zz - 49:.1f}" r="3.2" fill="#f3b7a8"/>'
           f'<g transform="translate({fx:.1f} {-zz - 62:.1f})">{flag}</g>')
    fplace(F, y, art, al)


def hills_art(w, h, seed, crest=(30, 120)):
    """Rolling paper hills, higher on the left than on the right, with little trees along the top."""
    rnd = random.Random(seed)
    n = 6
    pts = [(w * i / n, lerp(crest[0], crest[1], i / n) + rnd.uniform(-12, 12)) for i in range(n + 1)]
    d = f"M0,{h} L0,{pts[0][1]:.0f} "
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d += f"C{xa + (xb - xa) * 0.35:.0f},{ya - 20:.0f} {xb - (xb - xa) * 0.35:.0f},{yb - 20:.0f} {xb:.0f},{yb:.0f} "
    d += f"L{w},{h} Z"
    i = fh.uid("hs")
    art = (f'<path d="{d}" fill="#7f9670" stroke="{INK}" stroke-width="1.5"/><clipPath id="{i}"><path d="{d}"/></clipPath>'
           f'<g clip-path="url(#{i})"><rect width="{w}" height="{h}" fill="url(#hatch)" opacity="0.4"/>'
           + "".join(f'<path d="M0,{yy} C{w * 0.3:.0f},{yy - 30} {w * 0.6:.0f},{yy + 20} {w},{yy - 10}" stroke="#a8bd8f" stroke-width="2" fill="none" opacity="0.6"/>'
                     for yy in range(int(crest[1]) + 60, h, 70)) + "</g>")
    for (tx, ty) in pts[1:-1]:
        tx += rnd.uniform(-30, 30)
        ty = ty + 10
        art += (f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{tx:.0f}" y2="{ty - 22:.0f}" stroke="{INK}" stroke-width="2"/>'
                f'<circle cx="{tx:.0f}" cy="{ty - 30:.0f}" r="13" fill="#5f7b52" stroke="{INK}" stroke-width="1.3"/>')
    return art, d


def crest_z(h, crest, x_frac):
    return h - lerp(crest[0], crest[1], x_frac)


# ================================================================ scene 2: the lab tunes in
def sc2(F, tl, al, c):
    L = c.L
    crest = (40, 140)
    art, d = hills_art(800, 330, 22, crest)
    piece(F, 130, -400, 800, 330, art, d, al, struts=((-382, 150), (382, 150)))
    m = smooth(prog(tl, 1.0, 1.7))
    lit = prog(tl, 1.3, 2.0)
    lab = piece(F, 120, -380, 250, 215, fh.lab_art(m, lit), fh.LAB_SIL, al, scale=1.5, lift=crest_z(330, crest, 0.2) - 20, tabs=False)
    vbanner(F, "JOHNS HOPKINS · 1957", tl, FLIP + 0.05, al)
    # Sputnik slides along a slot cut across the sky
    sp = None
    if tl > 0.65:
        q0, q1, q2 = (-330.0, 560.0), (0.0, 720.0), (330.0, 560.0)
        u = prog(tl, 0.75, c.D + 1.6)
        x = (1 - u) ** 2 * q0[0] + 2 * (1 - u) * u * q1[0] + u * u * q2[0]
        s_ = (1 - u) ** 2 * q0[1] + 2 * (1 - u) * u * q1[1] + u * u * q2[1]
        groove = f'M{q0[0]},{-q0[1]} Q{q1[0]},{-q1[1]} {q2[0]},{-q2[1]}'
        art = (f'<path d="{groove}" stroke="#0a1220" stroke-width="8" fill="none" opacity="0.9"/>'
               f'<path d="{groove}" stroke="#4d6688" stroke-width="1.5" fill="none" transform="translate(0 3)"/>'
               f'<rect x="{x - 10:.1f}" y="{-s_ - 5:.1f}" width="20" height="13" fill="#efe6d0" stroke="{INK}" stroke-width="1"/>'
               f'<g transform="translate({x:.1f} {-s_ - 34:.1f})">{fh.sputnik_art(0.7, 0, 1.0, fh.beep_rings(tl, 0.85, 1.0))}</g>')
        on_back(F, art, al)
        sp = on_back_pt(x, s_ + 34)
    # the two physicists stand up on a raised platform, and their name tags flip up on posts
    piece(F, 560, -305, 150, 110, fh.physicists_art(), fh.PHYS_SIL, al, theta=pull(tl, max(FLIP, L[1] - 0.35), 0.65),
          scale=2.3, lift=110, stalk=True)
    for (x, t0, name) in ((-290, L[1] + 0.25, "W. GUIER"), (-80, L[1] + 0.55, "G. WEIFFENBACH")):
        w = fh.BANNER_FONT.getlength(name) * 0.8 + 36
        tag = (f'<rect x="{w / 2 - 3:.1f}" y="30" width="6" height="44" fill="{BRASS}" stroke="{BRASS_D}"/>'
               f'<rect x="0" y="0" width="{w:.1f}" height="32" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>'
               f'<text x="{w / 2:.1f}" y="23" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="18" letter-spacing="2" fill="{INK}">{name}</text>')
        piece(F, 575, x, w, 74, tag, f"M0,0 H{w:.0f} V32 H0 Z", al, theta=pull(tl, t0, 0.5), scale=1.1, lift=290, tabs=False, op=0.2)
    # the tuning dial: a pull-tab turns its pointer to 20 megacycles
    pl = ease_io(prog(tl, L[2] + 0.1, L[2] + 1.2))
    ang = lerp(-125, -40, pl) + 6 * math.sin(10 * max(0, tl - L[2] - 1.2)) * math.exp(-5 * max(0, tl - L[2] - 1.2)) * (pl > 0.99)
    piece(F, 620, 70, 260, 300, fh.dial_art(ang, pl), "M20,0 H240 V300 H20 Z", al, theta=pull(tl, max(FLIP, L[2] - 0.55), 0.6),
          scale=0.8, lift=150, stalk=True)
    # once tuned, the beep runs down a wire from Sputnik to the mast
    if sp and tl > L[2] + 1.1 and al > OPEN - 1:
        mt = lab(180, 12)
        s1.wire3d(F, [sp, mt], width=1.2)
        for j in range(4):
            u = ((tl - L[2] - 1.1) / 1.0 + j / 4) % 1.0
            q = tuple(sp[i] + (mt[i] - sp[i]) * u for i in range(3))
            sx, sy = mp.proj(q)
            F.stage.append((q[1] - 1, f'<path d="M{sx - 11:.1f},{sy - 7:.1f} Q{sx:.1f},{sy + 7:.1f} {sx + 11:.1f},{sy - 7:.1f}" stroke="{RED}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'))


# ================================================================ scene 3: the Doppler effect
EH3 = 360.0
TRACK = ((-330.0, -250.0, 560.0), (-120.0, -250.0, 840.0), (120.0, -250.0, 840.0), (330.0, -250.0, 560.0))


def sat_s(tl, c):
    return 0.05 + 0.78 * ease_out(prog(tl, c.L[0], c.L[3] + 0.3))


def limb_z(x, w=800.0, h=EH3, x0=-400.0):
    t = (x - x0) / w
    y = (1 - t) ** 2 * 0.52 * h + 2 * t * (1 - t) * (-0.42 * h) + t * t * 0.52 * h
    return h - y


def sc3(F, tl, al, c):
    L = c.L
    art, shape = v.earth_arc(800, EH3)
    piece(F, 430, -400, 800, EH3, art, shape, al, struts=((-382, 170), (382, 170)))
    lab = piece(F, 420, -230, 250, 215, fh.lab_art(1.0, 1.0), fh.LAB_SIL, al, scale=0.78, lift=limb_z(-130) - 26, tabs=False)
    vbanner(F, "THE DOPPLER EFFECT", tl, max(FLIP, L[1] - 0.15), al)
    # a brass track across the sky, on two arms from the backdrop; Sputnik rides it, throwing off beep rings
    g = back(prog(tl, 0.45, 1.05), 1.5)
    n = int(60 * min(1.0, g))
    if n > 1:
        fwire(F, [fh.bez(*TRACK, k / 60) for k in range(n + 1)], al)
        for xa in (-330.0, 330.0):
            v.abracket(F, (xa, -250.0, 560.0), al, depth_bias=0.4)
    pos = None
    if tl > L[0] - 0.05:
        pos = fh.bez(*TRACK, sat_s(tl, c))
        rings = []
        te = L[0]
        while te <= tl:
            age = tl - te
            rad = 30 + 250 * age
            if rad < 430:
                src = fh.bez(*TRACK, sat_s(te, c))
                wdt = 4.5 * (1 - rad / 430)
                rings.append(f'<circle cx="{src[0]:.1f}" cy="{-src[2]:.1f}" r="{rad:.1f}" fill="none" stroke="#f1e5c4" stroke-width="{wdt * 1.9:.1f}"/>'
                             f'<circle cx="{src[0]:.1f}" cy="{-src[2]:.1f}" r="{rad:.1f}" fill="none" stroke="{RED}" stroke-width="{wdt:.1f}"/>')
            te += 0.27
        fplace(F, -248.0, fh.clip_above("".join(rings)), al)
        art = (f'<rect x="{pos[0] - 12:.1f}" y="{-pos[2] - 6:.1f}" width="24" height="14" fill="#efe6d0" stroke="{INK}" stroke-width="1.2"/>'
               f'<g transform="translate({pos[0]:.1f} {-pos[2] - 46:.1f})">{fh.sputnik_art(0.95)}</g>')
        fplace(F, -252.0, art, al)
        if tl > L[3]:     # the orbit is worked out: a red line runs along the track, a pin drops on Sputnik
            u = ease_io(prog(tl, L[3], L[3] + 1.0))
            A = v.attach(al)
            red = [mp.proj(A(fh.bez(*TRACK, k / 60))) for k in range(int(60 * u) + 1)]
            if len(red) > 1:
                F.stage.append((-251.0, f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in red)}" stroke="{RED}" stroke-width="3.6" fill="none" stroke-dasharray="12 8"/>'))
            vpin(F, -255.0, pos[0], pos[2] + 75, "FOUND", tl, L[3] + 0.45, al, left=pos[0] > 0)
    # a paper strip unrolls from the lab's mast up to Sputnik
    if pos is not None:
        mt = lab(180, 12)
        frac = ease_io(prog(tl, L[2] - 0.1, L[2] + 1.0))
        if frac > 0.01:
            A = v.attach(al)
            fh.arch(F, mt, (mt[0] - 40, mt[1] + 40, mt[2] + 150), (pos[0] - 170, -300, pos[2] + 40), A((pos[0] - 36, -252.0, pos[2] - 20)),
                    "WHERE IS IT?", frac, depth=-320)
    # the strip-chart recorder rises on a brass post at the front
    piece(F, 650, 20, 360, 250, fh.chart_art(tl, c), "M0,0 H360 V250 H0 Z", al, theta=pull(tl, FLIP, 0.6), scale=0.72, lift=230, stalk=True, op=0.25)


# ================================================================ scene 4: the flip
SP4 = (130.0, -300.0, 720.0)


def sc4(F, tl, al, c):
    L = c.L
    crest = (50, 150)
    art, d = hills_art(800, 300, 41, crest)
    piece(F, 130, -400, 800, 300, art, d, al, struts=((-382, 140), (382, 140)))
    lab = piece(F, 120, -385, 250, 215, fh.lab_art(1.0, 1.0), fh.LAB_SIL, al, scale=1.1, lift=crest_z(300, crest, 0.15) - 20, tabs=False)
    vbanner(F, "THE FLIP", tl, FLIP + 0.05, al, spin=L[1] + 0.55)
    # Sputnik hangs on a wire in the sky
    zc = SP4[2] + 800 * (1 - back(prog(tl, 0.55, 1.15), 1.8))
    art = (f'<line x1="{SP4[0]}" y1="{-zc - 37:.1f}" x2="{SP4[0]}" y2="-1800" stroke="{INK}" stroke-width="1.5" opacity="0.85"/>'
           f'<g transform="translate({SP4[0]} {-zc:.1f})">{fh.sputnik_art(1.05, 0, 1.0, fh.beep_rings(tl, 1.0, 1.0, 3, 46, 100))}</g>')
    fplace(F, SP4[1], art, al)
    A = v.attach(al)
    mt = lab(180, 12)
    fr = ease_io(prog(tl, 0.75, 1.5))
    if fr > 0.01:
        fh.arch(F, mt, (mt[0] + 30, mt[1] - 40, mt[2] + 140), A((SP4[0] - 210, -300, 760)), A((SP4[0] - 48, SP4[1], SP4[2] - 16)),
                "WHERE IS IT?", fr, depth=-200)
    # McClure stands up with his question
    mc = fh.person(55, "#3a3940", "idea", glasses=True, bald=True) + f'<path d="M53,46 L55,62 L57,46 Z" fill="{RED}"/>'
    mc += (f'<rect x="8" y="114" width="94" height="22" fill="{CREAM}" stroke="{INK}" stroke-width="1.3"/>'
           f'<text x="55" y="130" text-anchor="middle" font-family="{HEAD}" font-size="13" font-weight="bold" letter-spacing="1" fill="{INK}">F. McCLURE</text>')
    piece(F, 600, -340, 110, 136, mc, "M30,20 H82 V136 H30 Z", al, theta=pull(tl, max(FLIP, L[0] - 0.05), 0.65), scale=2.0, lift=140, stalk=True)
    bs = back(prog(tl, L[1] - 0.3, L[1] + 0.25), 2.0)
    if bs > 0.01:
        bub = 'M34,4 H286 Q300,4 300,30 V70 Q300,96 286,96 H96 L-4,138 L52,96 H34 Q4,96 4,70 V30 Q4,4 34,4 Z'
        art = (f'<g transform="translate(-150 -600) translate(0 138) scale({bs:.3f}) translate(0 -138) scale(1.15)">'
               f'<path d="{bub}" fill="{CREAM}" stroke="{CREAM}" stroke-width="9" stroke-linejoin="round"/>'
               f'<path d="{bub}" fill="#fbf5e6" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
               f'<text x="152" y="47" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">“What if we</text>'
               f'<text x="152" y="84" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">flip it?”</text></g>')
        fplace(F, -585.0, art, al)
    # on the right a hill rises with a lost traveller holding a map
    hill = "M0,210 L0,120 C70,70 170,50 240,60 C300,68 340,90 360,110 L360,210 Z"
    i = fh.uid("hl")
    hart = (f'<path d="{hill}" fill="#8aa173" stroke="{INK}" stroke-width="1.5"/><clipPath id="{i}"><path d="{hill}"/></clipPath>'
            f'<rect width="360" height="210" fill="url(#hatch)" opacity="0.4" clip-path="url(#{i})"/>')
    piece(F, 560, -60, 360, 210, hart, hill, al, theta=pull(tl, max(FLIP, L[2] - 0.45), 0.6))
    trav = piece(F, 550, 150, 60, 110, fh.person(30, "#6e5a3a", "map", hair="#7a5a34"), "M14,18 H46 V110 H14 Z", al,
                 theta=pull(tl, max(FLIP, L[2] - 0.2), 0.6), scale=2.0, lift=140, tabs=False)
    head = trav(30, 20)
    vtag(F, -548.0, head[0] + 60, head[2] + 40, "?", tl, L[3] + 0.15, al, size=44, rot=8)
    fr2 = ease_io(prog(tl, L[2] + 0.2, L[2] + 1.4))
    if fr2 > 0.01:
        fh.arch(F, A((SP4[0] + 40, SP4[1], SP4[2] - 30)), A((SP4[0] + 200, -380, 640)), (head[0] + 120, head[1] + 60, head[2] + 160), (head[0] + 20, head[1] + 10, head[2] + 50),
                "WHERE AM I?", fr2, depth=-450)
    vpin(F, -545.0, head[0], head[2] + 20, "YOU ARE HERE", tl, L[3] + 0.8, al, left=True)


# ================================================================ scene 5: the Navy
ROWS = [(150, 470, 44, "#4d7d9a", 61), (300, 400, 40, "#457590", 62), (450, 330, 34, "#3f6f8d", 63), (600, 270, 30, "#5a8cab", 64), (740, 230, 26, "#4d7d9a", 65)]


def sc5(F, tl, al, c):
    L = c.L
    vbanner(F, "THE U.S. NAVY", tl, FLIP + 0.05, al)
    crank_a = 2 * math.pi * 0.42 * tl
    for k, (d, h, crest, col, seed) in enumerate(ROWS):
        art, dd = fh.wave_art(860, h, crest, col, seed)
        rock = 22 * math.sin(crank_a + k * 1.7) * prog(tl, 0.6, 1.2)
        piece(F, d, -430 + rock, 860, h, art, dd, al, tabs=k == 4, op=0.22,
              struts=((-412 + rock, h * 0.5), (412 + rock, h * 0.5)) if k in (0, 2) else ())
    # the submarine rises through a slot between the waves; its periscope comes up and looks round
    if tl > L[1] - 0.3:
        zb = 120 + 135 * back(prog(tl, L[1] - 0.25, L[1] + 0.75), 1.6)
        peri = 64 * ease_out(prog(tl, L[1] + 0.9, L[1] + 1.4))
        head = 1 if int(max(0, tl - L[2]) / 0.55) % 2 == 0 else -1
        bob = 4 * math.sin(2 * math.pi * 0.42 * tl)
        art = f'<g transform="translate(-285 {-(zb + 92 * 1.9 + bob):.1f}) scale(1.9)">{fh.sub_art(peri, head)}</g>'
        fplace(F, -420.0, fh.clip_above(art), al)
    vtag(F, -410.0, 150, 560, "?", tl, L[2] + 0.45, al, size=46, rot=-8)
    vtag(F, -410.0, 230, 620, "?", tl, L[2] + 0.85, al, size=34, rot=10)
    # a crank turns at the front and a rod rocks the waves
    if tl > 0.7:
        cr, cx_, cz = 44, 250, 150
        pin = (cx_ + cr * math.cos(crank_a), cz + cr * math.sin(crank_a))
        crank = (f'<rect x="{cx_ - 6}" y="{-cz}" width="12" height="{cz}" fill="{BRASS}" stroke="{BRASS_D}"/>'
                 f'<circle cx="{cx_}" cy="{-cz}" r="{cr + 6}" fill="#6b3b22" stroke="{INK}" stroke-width="2"/>'
                 f'<path d="M{cx_ - cr},{-cz} H{cx_ + cr} M{cx_},{-cz - cr} V{-cz + cr}" stroke="{INK}" stroke-width="2" transform="rotate({math.degrees(crank_a):.1f} {cx_} {-cz})"/>'
                 f'<line x1="{pin[0]:.1f}" y1="{-pin[1]:.1f}" x2="120" y2="-150" stroke="{BRASS_D}" stroke-width="5"/><line x1="{pin[0]:.1f}" y1="{-pin[1]:.1f}" x2="120" y2="-150" stroke="{BRASS}" stroke-width="2.6"/>'
                 f'<circle cx="{pin[0]:.1f}" cy="{-pin[1]:.1f}" r="7" fill="{BRASS}" stroke="{BRASS_D}"/>')
        fplace(F, -770.0, crank, al)
    # a compass card rises at the front, its needle spinning, lost
    if tl > L[2] - 0.5:
        sc = back(prog(tl, L[2] - 0.5, L[2] + 0.1), 1.8)
        ang = 260 * (tl - L[2]) + 50 * math.sin(3.1 * tl)
        fplace(F, -700.0, f'<g transform="translate(-220 {-(250 + 120 * sc):.1f}) scale({0.6 + 0.6 * sc:.3f} {1.2 * sc:.3f})">{fh.compass_art(ang)}</g>', al)


# ================================================================ globe and satellites (scenes 6 and 7)
GD, GS = 420.0, 1.25          # the globe piece: depth in front of the spine, scale
GR = fh.GLOBE_R * GS


def globe(F, al, theta=None):
    art = (f'<rect x="190" y="400" width="20" height="80" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.4"/>'
           f'<ellipse cx="200" cy="480" rx="60" ry="10" fill="#6b3b22" stroke="{INK}"/>'
           f'<g transform="translate(200 200)">{fh.globe_art()}</g>')
    sil = "M200,-6 A206,206 0 1 0 200.1,-6 Z M190,400 H210 V480 H190 Z"
    world = piece(F, GD, -200 * GS, 400, 480, art, sil, al, theta=theta, scale=GS, struts=((-150, 60), (150, 60)) if theta is None else ())
    return world


def globe_center():
    """Where the globe's centre is when the book is fully open."""
    e = up_vec(OPEN)
    return v.add((0.0, -GD, 0.0), e, (480 - 200) * GS)


def orbit(C, basis, R, phi):
    e1, e2 = basis
    return tuple(C[i] + R * (math.cos(phi) * e1[i] + math.sin(phi) * e2[i]) for i in range(3))


def sc6(F, tl, al, c):
    L = c.L
    vbanner(F, "TRANSIT", tl, FLIP + 0.05, al)
    world = globe(F, al)
    C = globe_center()
    A = v.attach(al)
    g = back(prog(tl, 0.65, 1.4), 1.4)
    for k, basis in enumerate(fh.TRANSIT_ORBITS):
        R = 330 * g
        if R > 5:
            fwire(F, [orbit(C, basis, R, 2 * math.pi * j / 96) for j in range(97)], al)
        t_on = L[1] + 0.15 + 0.3 * k
        if tl > t_on and R > 5:
            u = prog(tl, t_on, t_on + 0.5)
            sx, sy = max(0.05, back(u, 1.8)), max(0.05, back(prog(tl, t_on + 0.12, t_on + 0.62), 1.8))
            phi = math.radians(200 + 70 * k) + 0.9 * (tl - t_on)
            p = orbit(C, basis, R, phi)
            v.aplace(F, (0, p[1], 0), (1, 0, 0), (0, 0, -1), f'<g transform="translate({p[0]:.1f} {-p[2]:.1f}) scale(1.25)">{fh.transit_art(sx, sy)}</g>', al, -0.5)
    # ships report in: little red pins pop onto the globe's oceans
    for j, (gx, gy) in enumerate([(-140, 20), (-20, -10), (40, 120), (150, -110), (-110, 140)]):
        sc = back(prog(tl, L[2] + 0.7 + 0.14 * j, L[2] + 0.9 + 0.14 * j), 2.2)
        if sc > 0.01:
            x, z = C[0] + gx * GS, C[2] - gy * GS
            art = (f'<g transform="translate({x:.1f} {-z:.1f}) scale({1.25 * sc:.3f})">'
                   f'<line x1="0" y1="0" x2="0" y2="-26" stroke="#8a8f96" stroke-width="2.4"/><circle cx="0" cy="-30" r="8" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
                   f'<path d="M-12,4 L12,4 L8,10 L-8,10 Z" fill="#2e3a4a" stroke="{INK}" stroke-width="0.8"/></g>')
            fplace(F, C[1] - 3, art, al)
    # a rubber stamp on a long brass arm swings in and stamps the sky
    t_hit = L[2] + 0.45
    if tl >= t_hit:
        sc = 1 + 0.12 * (1 - ease_out(prog(tl, t_hit, t_hit + 0.25)))
        art = (f'<g transform="translate(-175 -660) rotate(-9) scale({sc:.3f})" opacity="0.92">'
               f'<rect x="-120" y="-56" width="240" height="112" rx="8" fill="none" stroke="#c0392b" stroke-width="7"/>'
               f'<rect x="-108" y="-44" width="216" height="88" rx="5" fill="none" stroke="#c0392b" stroke-width="2"/>'
               f'<text x="0" y="16" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="56" letter-spacing="4" fill="#c0392b">1964</text>'
               f'<text x="0" y="40" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="15" letter-spacing="5" fill="#c0392b">IN SERVICE</text></g>')
        on_back(F, art, al, bias=-0.5)
    if t_hit - 0.6 < tl < t_hit + 0.9:
        pivot, target = (520.0, 1300.0), (-175.0, 652.0)
        Ls = math.hypot(target[0] - pivot[0], target[1] - pivot[1])
        a_hit = math.atan2(target[1] - pivot[1], target[0] - pivot[0])
        a_out = a_hit + math.radians(50)
        a = lerp(a_out, a_hit, ease_in(prog(tl, t_hit - 0.6, t_hit))) if tl < t_hit else lerp(a_hit, a_out, smooth(prog(tl, t_hit + 0.2, t_hit + 0.9)))
        hx, hz = pivot[0] + Ls * math.cos(a), pivot[1] + Ls * math.sin(a)
        press = 0.85 if t_hit <= tl < t_hit + 0.15 else 1.0
        art = (f'<line x1="{pivot[0]}" y1="{-pivot[1]}" x2="{hx:.1f}" y2="{-hz:.1f}" stroke="{BRASS_D}" stroke-width="10"/>'
               f'<line x1="{pivot[0]}" y1="{-pivot[1]}" x2="{hx:.1f}" y2="{-hz:.1f}" stroke="{BRASS}" stroke-width="5.5"/>'
               f'<g transform="translate({hx:.1f} {-hz:.1f}) rotate(-9) scale({press:.2f})">'
               f'<rect x="-128" y="-64" width="256" height="128" rx="10" fill="#6b3b22" stroke="{INK}" stroke-width="2.4"/>'
               f'<rect x="-112" y="-48" width="224" height="96" rx="6" fill="#8a4b2c" stroke="{INK}" stroke-width="1.4"/>'
               f'<ellipse cx="0" cy="0" rx="40" ry="30" fill="#3a2016" stroke="{INK}" stroke-width="1.6"/></g>')
        fplace(F, -60.0, art, al)


def sc7(F, tl, al, c):
    L = c.L
    vbanner(F, "GPS · TODAY", tl, max(FLIP + 0.2, L[1] - 0.3), al)
    fold = smooth(prog(tl, L[2] - 0.3, L[2] + 0.2))
    if fold < 0.999:   # the globe and all its orbits fold down flat together, making room for the phone
        th = OPEN * (1 - fold) if al >= OPEN - 0.01 else al * (1 - fold)
        globe(F, al, theta=th if fold > 0 else None)
        C = globe_center()
        A = v.attach(min(th, al))
        idx = 0
        for k, basis in enumerate(fh.GPS_ORBITS):
            g = back(prog(tl, 0.55 + 0.08 * k, 1.25 + 0.08 * k), 1.4)
            R = 330 * g
            if R > 5:
                s1.wire3d(F, [A(orbit(C, basis, R, 2 * math.pi * j / 96)) for j in range(97)], width=2.4)
            for j in range(fh.GPS_COUNTS[k]):
                ta = L[1] + 0.05 + idx * 0.068
                idx += 1
                sc = back(prog(tl, ta, ta + 0.3), 2.0)
                if sc > 0.01 and R > 5:
                    p = A(orbit(C, basis, R, 2 * math.pi * j / fh.GPS_COUNTS[k] + k * 0.5 + 0.35 * tl))
                    F.stage.append((p[1] - 0.5, place((0, p[1], 0), (1, 0, 0), (0, 0, -1), f'<g transform="translate({p[0]:.1f} {-p[2]:.1f})">{fh.gps_art(1.05 * sc)}</g>')))
    # the counter card counts the satellites as they arrive
    if tl > L[1] - 0.45:
        n = sum(1 for i in range(31) if tl >= L[1] + 0.05 + i * 0.068 + 0.12)
        prev = sum(1 for i in range(31) if tl - 0.05 >= L[1] + 0.05 + i * 0.068 + 0.12)
        flipping = [f"{n:02d}"[j] != f"{prev:02d}"[j] for j in range(2)]
        th = pull(tl, L[1] - 0.45, 0.55) * (1 - fold)
        art = f'<g transform="translate(110 0)">{fh.counter_art(n, flipping)}</g>'
        piece(F, 660, -345, 220, 200, art, "M0,0 H220 V146 H0 Z", al, theta=th, scale=0.95, lift=180, stalk=True, tabs=False)
    # a paper phone rises with a map, and a blue dot drops onto it
    if tl > L[2] - 0.1:
        piece(F, 480, -174, 240, 420, fh.phone_art(tl, L[2] + 0.55), "M0,0 H240 V420 H0 Z", al, theta=pull(tl, L[2] - 0.05, 0.6),
              scale=1.45, lift=55, stalk=True, op=0.35)


# ================================================================ scene 8: the end
def sc8(F, tl, al, c):
    crest = (40, 140)
    art, d = hills_art(800, 330, 81, crest)
    piece(F, 130, -400, 800, 330, art, d, al, struts=((-382, 150), (382, 150)))
    piece(F, 120, -380, 250, 215, fh.lab_art(1.0, 1.0), fh.LAB_SIL, al, scale=1.5, lift=crest_z(330, crest, 0.2) - 20, tabs=False)
    if tl > 0.5:
        q0, q1, q2 = (-330.0, 560.0), (0.0, 720.0), (330.0, 560.0)
        u = prog(tl, 0.5, c.E[0] + 0.6)
        x = (1 - u) ** 2 * q0[0] + 2 * (1 - u) * u * q1[0] + u * u * q2[0]
        s_ = (1 - u) ** 2 * q0[1] + 2 * (1 - u) * u * q1[1] + u * u * q2[1]
        groove = f'M{q0[0]},{-q0[1]} Q{q1[0]},{-q1[1]} {q2[0]},{-q2[1]}'
        art = (f'<path d="{groove}" stroke="#0a1220" stroke-width="8" fill="none" opacity="0.9"/>'
               f'<g transform="translate({x:.1f} {-s_ - 34:.1f})">{fh.sputnik_art(0.8, 0, 1.0, fh.beep_rings(tl, 0.85, 0.6))}</g>')
        on_back(F, art, al)
    piece(F, 560, -175, 150, 110, fh.physicists_art(), fh.PHYS_SIL, al, theta=pull(tl, FLIP, 0.65), scale=2.3, lift=110, stalk=True)


STAGE = {2: sc2, 3: sc3, 4: sc4, 5: sc5, 6: sc6, 7: sc7, 8: sc8}


def build_stage(k, st, t, al):
    if k == 1:
        vs.stage(st, t, al)
    else:
        STAGE[k](st, t - SC[k]["t0"], al, CTX[k])


# ================================================================ drawing a spread, a flip, the ending
def open_state(F, k, t, alpha, floor_art=None, back_art=None):
    floor_block(F, floor_art or FLOOR[k])
    P, Vv = v.hinge(alpha)
    inside = alpha > 1.0 and facing(Vv((0, 0, -1)))
    st = new_stage()
    if inside:
        build_stage(k, st, t, alpha)
    fl, bk = v.surfaces(alpha)
    F.add(clipped(fl, st.sh["floor"]))
    lid_block(F, alpha, back_art or BACK[k])
    if inside:
        F.add(clipped(bk, st.sh["back"]))
        for _, svg in sorted(st.stage, key=lambda s: -s[0]):
            F.add(svg)


def old_pass(F, kp, phi0):
    """The previous spread folding shut against its own backdrop as the leaf rises: drawn in the leaf's
    frame (camera tilted down by phi0), where the leaf is the floor and the backdrop closes to OPEN - phi0."""
    save = dict(mp.CAM)
    az = math.degrees(math.atan2(save["sa"], save["ca"]))
    el = math.degrees(math.asin(save["se"]))
    mp.set_cam(az, el - phi0)
    mp.CAM.update(S=save["S"], CX=save["CX"], CY=save["CY"])
    al = OPEN - phi0
    lid_block(F, al, BACK[kp])
    if al > 0.5:
        st = new_stage()
        build_stage(kp, st, SC[kp]["end"], al)
        fl, bk = v.surfaces(al)
        F.add(clipped(bk, st.sh["back"]))
        if facing((0, 0, 1)):        # the leaf's top face (the old floor page) is still in view
            F.add(place((-PWV / 2, 0, 0), (1, 0, 0), (0, -1, 0), FLOOR[kp]))
            F.add(clipped(fl, st.sh["floor"]))
        for _, svg in sorted(st.stage, key=lambda s: -s[0]):
            F.add(svg)
    mp.CAM.clear()
    mp.CAM.update(save)


def flip_state(F, k, t):
    s = SC[k]
    tl = t - s["t0"]
    pages = s["pages"]
    ang = [OPEN * ease_io(prog(tl, RIFFLE * j, RIFFLE * j + FLIP)) for j in range(pages)]
    us = [prog(tl, RIFFLE * j, RIFFLE * j + FLIP) for j in range(pages)]
    floor_block(F, FLOOR[k])
    phiL = ang[-1]
    PL, VL = v.hinge(phiL)
    new_vis = phiL > 0.5 and facing(VL((0, 0, -1)))
    stN = new_stage()
    if new_vis:
        build_stage(k, stN, t, phiL)
        F.add(clipped(floor_poly(), stN.sh["floor"]))
    for j in sorted(range(1, pages), key=lambda j: ang[j]):          # low riffle leaves, top faces
        P, Vv = v.hinge(ang[j])
        if facing(Vv((0, 0, 1))):
            F.add(leaf_top(P, Vv, BLANK_TOP))
    old_pass(F, k - 1, ang[0])
    for j in sorted(range(pages), key=lambda j: -ang[j]):             # standing leaves, undersides
        P, Vv = v.hinge(ang[j])
        if ang[j] > 0.5 and facing(Vv((0, 0, -1))):
            F.add(leaf_under(P, Vv, BACK[k] if j == pages - 1 else BLANK_UNDER))
            shade = 0.16 * math.sin(math.pi * us[j])
            if shade > 0.005:
                F.add(f'<polygon points="{leaf_poly(ang[j])}" fill="#000" opacity="{shade:.3f}"/>')
            if j == pages - 1 and new_vis:
                F.add(clipped(leaf_poly(phiL), stN.sh["back"]))
    if new_vis:
        for _, svg in sorted(stN.stage, key=lambda s: -s[0]):
            F.add(svg)


def ending(F, t):
    s, c = SC[8], CTX[8]
    tl = t - s["t0"]
    tc = tl - (c.E[0] + CLOSE0)
    if tc < CLOSE:
        open_state(F, 8, t, OPEN * (1 - ease_in(prog(tc, 0, CLOSE))))
    else:
        g = 90 * ease_out(prog(tc, CLOSE + 0.05, CLOSE + STAND))
        g += 2.5 * math.sin(math.pi * prog(tc, CLOSE + STAND - 0.15, CLOSE + STAND + 0.2)) * (g > 89)
        vs.closed_book_at(F, min(g, 92.0))
    return shake_at(tc, CLOSE, 9)


def shake_at(tau, t_hit, amp):
    """A short bounce after a hit: slow enough (about 3 Hz) to read as a bounce at 30 fps, never as flicker."""
    d = tau - t_hit
    if 0 <= d < 0.7:
        return (0.5 * amp * math.exp(-5 * d) * math.sin(17 * d), amp * math.exp(-5 * d) * math.sin(21 * d))
    return (0.0, 0.0)


# ================================================================ captions: big, on the voice's own timings, never blinking between lines
def balanced(words):
    """Split a line into as few rows as fit, with the rows as even as possible (no lone last word)."""
    f = v.CAP_FONT
    n = len(words)
    width = lambda a, b: f.getlength(" ".join(words[a:b]))  # noqa: E731
    if width(0, n) <= 800:
        return [list(range(n))]
    best = None
    for i in range(1, n):
        w_ = max(width(0, i), width(i, n))
        if w_ <= 860 and (best is None or w_ < best[0]):
            best = (w_, [list(range(0, i)), list(range(i, n))])
    if best:
        return best[1]
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            w_ = max(width(0, i), width(i, j), width(j, n))
            if best is None or w_ < best[0]:
                best = (w_, [list(range(0, i)), list(range(i, j)), list(range(j, n))])
    return best[1]


def caption(t):
    idx = None
    for i, (st, m) in enumerate(ALL):
        nxt = ALL[i + 1][0] if i + 1 < len(ALL) else DUR + 1
        until = min(nxt - 0.02, st + m["dur"] + 0.6)
        if st - 0.05 <= t < until:
            idx = i
    if idx is None:
        return ""
    st, m = ALL[idx]
    f = v.CAP_FONT
    space = f.getlength(" ")

    def layout(mm):
        words = [w for w, _ in mm["words"]]
        rows = balanced(words)
        widths = [f.getlength(" ".join(words[j] for j in r)) for r in rows]
        return words, rows, widths
    words, rows, widths = layout(m)
    times = [st + wt - 0.04 for _, wt in m["words"]]
    lh = v.CAP_SIZE * 1.18
    sw, sh = max(widths) + 110, lh * len(rows) + 46
    # a line that follows straight on from the last one keeps the strip up and just resizes it
    follows = idx > 0 and st - (ALL[idx - 1][0] + ALL[idx - 1][1]["dur"]) < 0.3
    if follows:
        pw_, pr_, pwd = layout(ALL[idx - 1][1])
        psw, psh = max(pwd) + 110, lh * len(pr_) + 46
        u = smooth(prog(t, st - 0.05, st + 0.05))
        sw, sh = lerp(psw, sw, u), lerp(psh, sh, u)
        pop = 1.0
    else:
        pop = back(prog(t, st - 0.05, st + 0.2), 1.6)
    rnd = random.Random(int(st * 10))
    top = " ".join(f"L{x:.0f},{-sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(-sw / 2) + 30, int(sw / 2), 30))
    bot = " ".join(f"L{x:.0f},{sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(sw / 2) - 30, int(-sw / 2), -30))
    strip = f"M{-sw / 2:.0f},{-sh / 2:.0f} {top} L{sw / 2:.0f},{-sh / 2:.0f} L{sw / 2:.0f},{sh / 2:.0f} {bot} L{-sw / 2:.0f},{sh / 2:.0f} Z"
    out = [f'<g transform="translate({W / 2 - 25} {v.CAP_Y}) scale(1 {max(pop, 0.01):.3f})">',
           f'<path d="{strip}" fill="#1c1008" opacity="0.35" transform="translate(6 8)" filter="url(#sblur)"/>',
           f'<path d="{strip}" fill="#f1e6c9" stroke="{INK}" stroke-width="2"/>',
           f'<path d="M{-sw / 2 + 12:.0f},{-sh / 2 + 10:.0f} H{sw / 2 - 12:.0f} M{-sw / 2 + 12:.0f},{sh / 2 - 10:.0f} H{sw / 2 - 12:.0f}" stroke="{INK}" stroke-width="0.8" opacity="0.45"/>']
    for li, (r, wd) in enumerate(zip(rows, widths)):
        x = max(-wd / 2, -sw / 2 + 34)      # inside the strip even while it is still widening
        y = -sh / 2 + 23 + lh * li + v.CAP_SIZE * 0.86
        for j in r:
            ww = f.getlength(words[j])
            sc = back(prog(t, times[j], times[j] + 0.18), 2.2)
            if follows and j == 0 and t >= st - 0.05:
                sc = 1.0               # the strip never stands empty between two lines of one read
            if sc > 0.01:
                cx, cy = x + ww / 2, y - v.CAP_SIZE * 0.3
                out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Baskerville, serif" font-size="{v.CAP_SIZE}" fill="{INK}" '
                           f'transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})">{words[j]}</text>')
            x += ww + space
    out.append("</g>")
    return "".join(out)


# ================================================================ frame
def frame(t):
    fh._uid[0] = 0
    k = scene_at(t)
    apply(cam_params(t))
    F = v.new_frame()
    shake = (0.0, 0.0)
    if k == 1:
        if t < vs.T_OPEN0:
            vs.closed_book(F, t)
        else:
            open_state(F, 1, t, vs.lid_angle(t))
        F.add(vs.dust(t))
        shake = shake_at(t, vs.T_LAND, 8)
    else:
        s, c = SC[k], CTX[k]
        tl = t - s["t0"]
        if k == 8 and tl >= c.E[0] + CLOSE0:
            shake = ending(F, t)
        elif tl < flip_len(s["pages"]):
            flip_state(F, k, t)
        else:
            open_state(F, k, t, OPEN)
        if k == 6:
            shake = shake_at(tl, c.L[2] + 0.45, 9)
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
                      fh.film_defs(), v.EXTRA, DEFS_V,
                      f'<g filter="url(#grain)"><g transform="translate({shake[0]:.1f} {shake[1]:.1f})">'] + F.o +
                     ["</g></g>", f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>',
                      f'<rect width="{W}" height="{H}" fill="url(#vignette)"/>', caption(t), "</svg>"])


if __name__ == "__main__":
    print("timeline:", {k: (round(v_["t0"], 2), round(v_["end"], 2)) for k, v_ in SC.items()}, "DUR", round(DUR, 2))
    if len(sys.argv) > 1:
        out = HERE / "vtestF"
        out.mkdir(exist_ok=True)
        for a in sys.argv[1:]:
            (out / f"t_{float(a):06.2f}.svg").write_text(frame(float(a)))
        print("wrote test moments to", out)
    else:
        out = HERE / "vsvgF"
        out.mkdir(exist_ok=True)
        n = int(round(DUR * FPS))
        for i in range(n):
            (out / f"f{i:04d}.svg").write_text(frame(i / FPS))
        for folder, ext in ((out, "svg"), (HERE / "vpngF", "png")):
            for old in folder.glob(f"f*.{ext}"):
                if old.stem[1:].isdigit() and int(old.stem[1:]) >= n:
                    old.unlink()
        print("wrote", n, "frames to", out)
