"""Vertical (9:16, 1080x1920) test frames for Instagram Stories/Reels and YouTube Shorts.

The book is bound at the top, like a pop-up theatre: it lies on the desk with the spine at the
back, the lower page flat as the stage floor and the upper page standing up as a tall backdrop.
Paper layers stand in front of the backdrop on parallel folds (each one tied to the backdrop by
paper struts), so opening the upper page is what lifts them. Sky and satellites stack at the top,
the Earth and clouds at the bottom.

  python3 vertical.py            test frames into vtest/ (cover, opening, scene 1 full)
"""
import math
import random
import sys
from html import escape
from pathlib import Path

from PIL import ImageFont

import scene1 as s1
from scene1 import (mp, INK, CREAM, RED, HEAD, BRASS, BRASS_D, star4, defs, place, facing, box, corners,
                    edges, solid, blob, cloud_art, sputnik_art, back, ease_out, prog, smooth, lerp)

W, H = 1080, 1920
HERE = Path(__file__).resolve().parent
DZ = -45.0
K = 1.25                                   # the GPS cover art, scaled up for the taller book
CWV, CHV = 652 * K, 864 * K                # cover boards: 815 wide (along the spine) x 1080
PWV, PHV = 785.0, 1050.0                   # pages: 785 along the spine x 1050 from spine to fore-edge
OPEN = 98.0                                # the backdrop leans back 8 degrees when fully open
LIGHT = (0.25, 1.0, -0.35)                 # the lamp is in front, up and to the left
CAP_SIZE = 68
CAP_FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Baskerville.ttc", CAP_SIZE, index=0)
CAP_Y, CAP_MAXW = 1420, 780                # caption centre and widest line, clear of the app's buttons

EXTRA = """<defs>
<linearGradient id="skyV" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1050">
  <stop offset="0" stop-color="#0f1a2e"/><stop offset="0.6" stop-color="#22385a"/><stop offset="1" stop-color="#4a6a88"/></linearGradient>
<linearGradient id="seaV" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#4f86a6"/><stop offset="1" stop-color="#2f5a78"/></linearGradient>
</defs>"""


# ---------------------------------------------------------------- camera and the book's hinge
def camera(az, el, S, look, at):
    """Point the camera so the world point `look` lands on screen point `at`."""
    mp.set_cam(az, el)
    mp.CAM["S"] = S
    l = mp.lin(look)
    mp.CAM["CX"], mp.CAM["CY"] = at[0] - l[0], at[1] - l[1]


def hinge(alpha):
    """Rotation of the upper half about the spine (the x axis): 0 = closed on the floor half, 90 = upright."""
    a = math.radians(alpha)
    ca, sa = math.cos(a), math.sin(a)

    def P(p):
        return (p[0], p[1] * ca + p[2] * sa, -p[1] * sa + p[2] * ca)
    return P, P            # points and directions rotate the same way (the hinge passes through the origin)


def up(alpha):
    """The backdrop's 'up' direction, from the spine toward its top edge."""
    a = math.radians(alpha)
    return (0.0, -math.cos(a), math.sin(a))


def add(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


# ---------------------------------------------------------------- shadows on the floor and on the backdrop
def to_floor(p):
    t = p[2] / -LIGHT[2]
    return (p[0] + t * LIGHT[0], p[1] + t * LIGHT[1], 0.4)


def to_backdrop(alpha):
    a = math.radians(alpha)
    n = (0.0, math.sin(a), math.cos(a))
    ln = sum(x * y for x, y in zip(LIGHT, n))

    def f(p):
        t = -sum(x * y for x, y in zip(p, n)) / ln
        q = add(p, LIGHT, t)
        return add(q, n, -0.6)
    return f


def cast(F, O, U, V, sil, alpha, op=0.32):
    """Shadow of a flat piece on both surfaces; each copy is clipped to its own surface later."""
    for key, f in (("floor", to_floor), ("back", to_backdrop(alpha))):
        o = f(O)
        u, v = add(f(add(O, U)), o, -1), add(f(add(O, V)), o, -1)
        F.sh[key].append(f'<g transform="{mp.mat(o, u, v)}"><path d="{sil}" fill="#140a05" opacity="{op}" filter="url(#sblur)"/></g>')


# ---------------------------------------------------------------- the book
def floor_page_art(w, h):
    rnd = random.Random(4)
    s = [f'<rect width="{w}" height="{h}" fill="url(#pageL)"/>']
    s += [f'<circle cx="{rnd.uniform(20, w - 20):.0f}" cy="{rnd.uniform(20, h - 20):.0f}" r="{rnd.uniform(3, 14):.1f}" fill="#b08a4e" opacity="{rnd.uniform(0.05, 0.12):.2f}"/>' for _ in range(16)]
    s.append(f'<rect x="22" y="22" width="{w - 44}" height="{h - 44}" fill="none" stroke="{INK}" stroke-width="1.6" opacity="0.6"/>')
    s.append(f'<g transform="translate(40 {h - 210})">'
             f'<text x="0" y="38" font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2" fill="{INK}">SPUTNIK,'
             f'<tspan font-style="italic" font-size="28"> n.</tspan></text>'
             f'<line x1="0" y1="52" x2="{w - 80}" y2="52" stroke="{INK}" stroke-width="1.4"/>')
    for i, line in enumerate(["The first artificial satellite, launched by the Soviet Union",
                              "on 4 October 1957: a polished metal ball about 58 cm across,",
                              "trailing four long antennas. It did one thing. It beeped."]):
        s.append(f'<text x="0" y="{84 + i * 27}" font-family="Baskerville, serif" font-size="20.5" fill="{INK}">{line}</text>')
    s.append("</g>")
    return "".join(s)


def backdrop_art(w, h):
    """The upper page: an engraved plate of the night sky in a cream margin."""
    m = 26
    rs = random.Random(17)
    s = [f'<rect width="{w}" height="{h}" fill="url(#pageR)"/>',
         f'<clipPath id="plate"><rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}"/></clipPath><g clip-path="url(#plate)">',
         f'<rect width="{w}" height="{h}" fill="url(#skyV)"/><rect width="{w}" height="{h}" fill="url(#hatchH)" opacity="0.45"/>',
         f'<ellipse cx="{w * 0.55}" cy="{h * 0.42}" rx="{w * 0.9}" ry="70" fill="#e9e2cf" opacity="0.09" transform="rotate(-58 {w * 0.55} {h * 0.42})" filter="url(#soft)"/>']
    for _ in range(170):
        x, y = rs.uniform(m, w - m), rs.uniform(m, h - m)
        s.append(f'<path d="{star4(x, y, rs.choice([2.5, 3, 3.5, 4, 5, 7, 9]))}" fill="#f5ecd2" opacity="{rs.uniform(0.5, 1):.2f}"/>')
    # a faint engraved constellation, like an old star atlas
    pts = [(120, 300), (190, 250), (260, 290), (330, 240), (360, 330)]
    s.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" stroke="#f5ecd2" stroke-width="1" fill="none" opacity="0.35" stroke-dasharray="3 5"/>')
    s.append("</g>")
    s.append(f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" fill="none" stroke="{INK}" stroke-width="2"/>')
    s.append(f'<rect x="{m - 8}" y="{m - 8}" width="{w - 2 * m + 16}" height="{h - 2 * m + 16}" fill="none" stroke="{INK}" stroke-width="0.8" opacity="0.6"/>')
    return "".join(s)


def edges_v(w, h):
    """Page edges seen from the side of a standing book: one line per leaf, running top to bottom."""
    s = [f'<rect width="{w}" height="{h}" fill="#e6d8b6"/>']
    x = 12.5
    while x < w - 12:
        s.append(f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="{h}" stroke="#b9a57d" stroke-width="0.8"/>')
        x += 3
    s.append(f'<rect width="10" height="{h}" fill="#3e110d"/><rect x="{w - 10}" width="10" height="{h}" fill="#3e110d"/>')
    return "".join(s)


def spine_top(w, h, *, title="GPS"):
    s = [f'<rect width="{w}" height="{h}" fill="#4a1410"/>', f'<rect width="{w}" height="{h}" filter="url(#mottle)"/>']
    for xb in (70, 150, w - 166, w - 86):
        s.append(f'<rect x="{xb}" width="16" height="{h}" fill="#6a2219"/><rect x="{xb}" width="4" height="{h}" fill="#8a3a2c"/>')
    size = 34 if title == "GPS" else min(34, (w - 190) / max(1, len(title)) / .78)
    spacing = 6 if title == "GPS" else min(6, size * .15)
    s.append(f'<text x="{w / 2}" y="{h / 2 + 12}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="{size:g}" letter-spacing="{spacing:g}" fill="url(#gold)">{escape(title)}</text>')
    return "".join(s)


def standing_book(F):
    """The closed book standing on the desk, cover to camera, spine on top (the opening shot)."""
    x0, x1, y0, y1, z0, z1 = -CWV / 2, CWV / 2, 0.0, 90.0, DZ, DZ + CHV
    F.add(f'<polygon points="{mp.poly([(x0 + 30, y1, DZ), (x1 + 60, y1, DZ), (x1 + 200, y1 + 380, DZ), (x0 + 120, y1 + 380, DZ)])}" fill="#0c0604" opacity="0.5" filter="url(#bigblur)"/>')
    F.add(f'<polygon points="{mp.poly([(x0 - 6, y0 - 4, DZ), (x1 + 6, y0 - 4, DZ), (x1 + 6, y1 + 4, DZ), (x0 - 6, y1 + 4, DZ)])}" fill="#0c0604" opacity="0.6" filter="url(#sblur)"/>')
    I = lambda p: p  # noqa: E731
    cover = lambda w, h: f'<g transform="scale({K})">{s1.cover_art(652, 864)}</g>'  # noqa: E731
    box(F, x0, x1, y0, y1, z0, z1, {"tail": cover, "top": spine_top, "right": edges_v, "left": edges_v}, I, I)


def open_book(F, alpha):
    """The floor half on the desk and the upper half standing at `alpha` degrees."""
    I = lambda p: p  # noqa: E731
    F.add(f'<polygon points="{mp.poly([(-CWV / 2 - 10, -PHV - 30, DZ), (CWV / 2 + 10, -PHV - 30, DZ), (CWV / 2 + 40, 60, DZ), (-CWV / 2 + 30, 60, DZ)])}" '
          f'fill="#0c0604" opacity="0.55" filter="url(#sblur)"/>')
    box(F, -CWV / 2, CWV / 2, -PHV - 16, 12, DZ, -35, {"top": solid("#5c1d17"), "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, I, I)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, -35, 0, {"tail": edges(), "left": edges(), "right": edges()}, I, I)
    F.add(place((-PWV / 2, 0, 0), (1, 0, 0), (0, -1, 0), floor_page_art(PWV, PHV)))
    P, Vv = hinge(alpha)
    box(F, -CWV / 2, CWV / 2, -PHV - 16, 12, 35, 45, {"tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, P, Vv)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, 0, 35, {"tail": edges(), "left": edges(), "right": edges()}, P, Vv)
    if facing(Vv((0, 0, -1))):
        F.add(place(P((-PWV / 2, -PHV, 0)), Vv((1, 0, 0)), Vv((0, 1, 0)), backdrop_art(PWV, PHV)))


def surfaces(alpha):
    """Screen polygons of the floor page and of the backdrop page (the shadow clips)."""
    P, _ = hinge(alpha)
    floor = [(-PWV / 2, 0, 0), (PWV / 2, 0, 0), (PWV / 2, -PHV, 0), (-PWV / 2, -PHV, 0)]
    backd = [P((-PWV / 2, 0, 0)), P((PWV / 2, 0, 0)), P((PWV / 2, -PHV, 0)), P((-PWV / 2, -PHV, 0))]
    return mp.poly(floor), mp.poly(backd)


# ---------------------------------------------------------------- pop-up pieces on parallel folds
def layer(F, d, x0, w, h, art, sil, alpha, struts=(), tabs=True, op=0.32):
    """A paper layer whose base is glued across the floor `d` in front of the spine. It stays parallel
    to the backdrop, so it lies flat when the book is shut and stands as the backdrop rises."""
    e = up(alpha)
    base = (x0, -d, 0.0)
    O = add(base, e, h)
    U, V = (1.0, 0.0, 0.0), (0.0, -e[1], -e[2])
    a = math.radians(alpha)
    body = art if facing((0.0, -math.sin(a), -math.cos(a))) else f'<path d="{sil}" fill="#e3d6b3" stroke="{INK}" stroke-width="1.4"/>'
    F.stage.append((-d, place(O, U, V, body)))
    cast(F, O, U, V, sil, alpha, op)
    if tabs:
        for xa in (x0 + 26, x0 + w - 86):
            F.stage.append((-d + 1, f'<polygon points="{mp.poly([(xa, -d, 0.4), (xa + 60, -d, 0.4), (xa + 50, -d - 26, 0.4), (xa + 10, -d - 26, 0.4)])}" '
                                    f'fill="#e8dcbc" stroke="{INK}" stroke-width="1.1"/>'))
    for (xs, hs) in struts:          # paper platforms from the layer back to the backdrop
        p0 = add((xs, -d, 0.0), e, hs)
        p1 = add((xs, 0.0, 0.0), e, hs)
        hw = 12
        a0, a1 = (p0[0] - hw, p0[1], p0[2]), (p1[0] - hw, p1[1], p1[2])
        m0, m1 = (p0[0], p0[1], p0[2] + 7), (p1[0], p1[1], p1[2] + 7)
        b0, b1 = (p0[0] + hw, p0[1], p0[2]), (p1[0] + hw, p1[1], p1[2])
        F.stage.append((-d / 2, f'<polygon points="{mp.poly([a0, m0, m1, a1])}" fill="#f1e7cf" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
                                f'<polygon points="{mp.poly([m0, b0, b1, m1])}" fill="#d9caa6" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'))
    return O, U, V


def bracket(F, p, alpha, depth_bias=0.0):
    """A short brass arm from the backdrop straight out to point p, with a paper tab glued to the page."""
    a = math.radians(alpha)
    yb = -p[2] * math.cos(a) / math.sin(a)       # where the backdrop is at that height
    q = (p[0], yb, p[2])
    s1.wire3d(F, [q, p], depth_bias=depth_bias, width=2.6)
    F.stage.append((yb - 1, f'<polygon points="{mp.poly([(p[0] - 14, yb - 0.5, p[2] + 14), (p[0] + 14, yb - 0.5, p[2] + 14), (p[0] + 14, yb - 0.5, p[2] - 14), (p[0] - 14, yb - 0.5, p[2] - 14)])}" '
                            f'fill="#e8dcbc" stroke="{INK}" stroke-width="1"/>'))


def earth_arc(w, h):
    """The Earth's curved edge, tall enough to read as a horizon on a phone."""
    shape = f"M0,{h} L0,{h * 0.52} Q{w / 2},{-h * 0.42} {w},{h * 0.52} L{w},{h} Z"
    s = [f'<path d="{shape}" fill="{CREAM}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round"/>',
         f'<path d="{shape}" fill="url(#seaV)"/>',
         f'<clipPath id="earthV"><path d="{shape}"/></clipPath><g clip-path="url(#earthV)">']
    for k in range(1, 7):
        s.append(f'<path d="M0,{h * 0.52 + k * 34} Q{w / 2},{-h * 0.42 + k * 50} {w},{h * 0.52 + k * 34}" stroke="#d6e6ee" stroke-width="1.1" fill="none" opacity="0.35"/>')
    for k in range(-4, 5):
        s.append(f'<path d="M{w / 2 + k * 60},{h * 0.08 + abs(k) * 10} Q{w / 2 + k * 85},{h * 0.6} {w / 2 + k * 115},{h}" stroke="#d6e6ee" stroke-width="1" fill="none" opacity="0.3"/>')
    for (cx, cy, rx, ry, seed) in [(470, 150, 170, 52, 3), (250, 250, 95, 46, 5), (640, 290, 80, 40, 9), (120, 330, 70, 30, 4), (400, 72, 34, 12, 12)]:
        land = blob(cx, cy, rx, ry, seed)
        s.append(f'<path d="{land}" fill="none" stroke="#d6e6ee" stroke-width="7" opacity="0.22"/>')
        s.append(f'<path d="{land}" fill="#8ea676" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>')
    s.append(f'<rect width="{w}" height="{h}" fill="url(#hatch)" opacity="0.22"/></g>')
    s.append(f'<path d="M0,{h * 0.52} Q{w / 2},{-h * 0.42} {w},{h * 0.52}" stroke="#a9d6ea" stroke-width="8" fill="none" opacity="0.85"/>')
    s.append(f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    return "".join(s), shape


def cloud_bank(w, h, seed):
    rnd = random.Random(seed)
    d = f"M0,{h} L0,{h * 0.45} "
    x = 0.0
    while x < w - 10:
        step = rnd.uniform(55, 95)
        top = rnd.uniform(0, h * 0.3)
        d += f"C{x + step * 0.1:.0f},{top:.0f} {x + step * 0.9:.0f},{top:.0f} {min(w, x + step):.0f},{rnd.uniform(h * 0.32, h * 0.5):.0f} "
        x += step
    d += f"L{w},{h} Z"
    art = (f'<path d="{d}" fill="#efe6d0" stroke="{INK}" stroke-width="1.5"/>'
           f'<clipPath id="cb{seed}"><path d="{d}"/></clipPath><g clip-path="url(#cb{seed})">'
           f'<rect y="{h * 0.55}" width="{w}" height="{h}" fill="url(#hatch)" opacity="0.35"/>'
           + "".join(f'<path d="M{rnd.uniform(0, w):.0f},{rnd.uniform(h * 0.4, h * 0.8):.0f} q30,-16 60,0" stroke="#bfb194" stroke-width="2" fill="none"/>' for _ in range(6))
           + "</g>")
    return art, d


def banner(label, zc, wire_top):
    """A paper banner on two wires that run up to brass eyelets at the top of the backdrop."""
    w2 = 190
    s = [f'<g transform="translate(0 {-zc:.1f})">']
    for x in (-w2 + 20, w2 - 20):
        s.append(f'<line x1="{x}" y1="-22" x2="{x}" y2="{-(wire_top - zc):.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>')
        s.append(f'<circle cx="{x}" cy="-22" r="3.4" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1"/>')
    s.append(f'<path d="M{-w2},-26 L{w2},-26 L{w2},26 L{-w2},26 Z" fill="#efe2c2" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M{-w2},-14 L{-w2 - 44},-14 L{-w2 - 28},8 L{-w2 - 44},30 L{-w2 + 15},30 L{-w2 + 15},26 L{-w2},26 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M{w2},-14 L{w2 + 44},-14 L{w2 + 28},8 L{w2 + 44},30 L{w2 - 15},30 L{w2 - 15},26 L{w2},26 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<text x="0" y="12" text-anchor="middle" font-family="{HEAD}" font-size="34" font-weight="bold" letter-spacing="5" fill="{INK}">{label}</text>')
    s.append("</g>")
    return "".join(s)


# the orbit: a tilted brass ring hung from the backdrop on two arms, and the launch wire up to it
RC, RX, RY, RZ, TILT = (0.0, -380.0), 280.0, 210.0, 690.0, 110.0


def ring_pt(phi):
    return (RC[0] + RX * math.cos(phi), RC[1] + RY * math.sin(phi), RZ + TILT * math.sin(phi))


LAUNCH = [(-150, -500, 140), (-230, -500, 430), (-330, -450, 640)]


def launch_pt(s):
    pts = LAUNCH + [ring_pt(math.pi)]
    c = ((1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3)
    return tuple(sum(k * p[i] for k, p in zip(c, pts)) for i in range(3))


def scene1_stage(F, t, alpha):
    full = alpha >= OPEN - 0.01
    # the Earth's edge and a bank of clouds, on parallel folds with struts back to the backdrop
    art, shape = earth_arc(800, 430)
    layer(F, 560, -400, 800, 430, art, shape, alpha, struts=((-372, 205), (372, 205)))
    art, d = cloud_bank(820, 240, 7)
    layer(F, 770, -410, 820, 240, art, d, alpha, struts=((-380, 120), (380, 120)), op=0.25)
    if not full:
        return
    # the moon hangs on a pendulum wire from a bracket near the top of the backdrop
    piv = (-150.0, -40.0, 1000.0)
    bracket(F, piv, alpha)
    th = math.radians(16)
    L = 250.0
    mc = (piv[0] - L * math.sin(th), piv[2] - L * math.cos(th))
    moon_d = "M-12,-48 A50,50 0 1 0 37,28 A41,41 0 1 1 -12,-48 Z"
    moon = (f'<line x1="{piv[0]}" y1="{-piv[2]}" x2="{mc[0]:.1f}" y2="{-mc[1] - 48:.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
            f'<circle cx="{mc[0]:.1f}" cy="{-mc[1] - 48:.1f}" r="3.4" fill="{BRASS}" stroke="{BRASS_D}"/>'
            f'<path transform="translate({mc[0]:.1f} {-mc[1]:.1f}) rotate(8)" d="{moon_d}" fill="#f2e6c4" stroke="{INK}" stroke-width="1.5"/>')
    F.stage.append((-40, place((0, -40, 0), (1, 0, 0), (0, 0, -1), moon)))
    cast(F, (mc[0], -40, mc[1]), (1, 0, 0), (0, 0, -1), moon_d, alpha, 0.28)
    # the banner hangs from two eyelets at the top of the backdrop
    zc, ytop = 905.0, 1035.0
    for x in (-170, 170):
        bracket(F, (x, -80.0, ytop), alpha)
    F.stage.append((-80, place((0, -80, 0), (1, 0, 0), (0, 0, -1), banner("OCTOBER 1957", zc, ytop))))
    cast(F, (-190, -80, zc + 26), (1, 0, 0), (0, 0, -1), "M0,0 H380 V52 H0 Z", alpha, 0.3)
    # the orbit ring on two arms from the backdrop, and the launch wire rising into it
    ring = [ring_pt(2 * math.pi * k / 120) for k in range(121)]
    s1.wire3d(F, ring)
    for phi in (math.radians(60), math.radians(120)):
        bracket(F, ring_pt(phi), alpha, depth_bias=0.5)
    s1.wire3d(F, [launch_pt(k / 40) for k in range(41)], depth_bias=0.5)
    # Sputnik rides the front of the ring, beeping
    phi = math.radians(-90)
    p = ring_pt(phi)
    scale = 1.75
    art = f'<g transform="translate({p[0]:.1f} {-(p[2] + 64 * scale):.1f})">{sputnik_art(t, scale, 0.0)}</g>'
    F.stage.append((p[1] - 0.5, place((0, p[1], 0), (1, 0, 0), (0, 0, -1), art)))
    r = 37 * scale
    cast(F, (p[0] - r, p[1], p[2] + 64 * scale + r), (1, 0, 0), (0, 0, -1), f"M0,{r} A{r},{r} 0 1 0 {2 * r},{r} A{r},{r} 0 1 0 0,{r} Z", alpha, 0.35)


# ---------------------------------------------------------------- caption: big, short lines, above the app's buttons
def caption(text_, shown=1.0):
    words = text_.split()
    space = CAP_FONT.getlength(" ")
    lines, cur = [], []
    for w_ in words:
        trial = " ".join(cur + [w_])
        if cur and CAP_FONT.getlength(trial) > CAP_MAXW:
            lines.append(cur)
            cur = [w_]
        else:
            cur.append(w_)
    lines.append(cur)
    lh = CAP_SIZE * 1.18
    widths = [CAP_FONT.getlength(" ".join(l_)) for l_ in lines]
    sw, sh = max(widths) + 110, lh * len(lines) + 46
    rnd = random.Random(len(text_))
    top = " ".join(f"L{x:.0f},{-sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(-sw / 2) + 30, int(sw / 2), 30))
    bot = " ".join(f"L{x:.0f},{sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(sw / 2) - 30, int(-sw / 2), -30))
    strip = f"M{-sw / 2:.0f},{-sh / 2:.0f} {top} L{sw / 2:.0f},{-sh / 2:.0f} L{sw / 2:.0f},{sh / 2:.0f} {bot} L{-sw / 2:.0f},{sh / 2:.0f} Z"
    out = [f'<g transform="translate({W / 2 - 25} {CAP_Y})">',
           f'<path d="{strip}" fill="#1c1008" opacity="0.35" transform="translate(6 8)" filter="url(#sblur)"/>',
           f'<path d="{strip}" fill="#f1e6c9" stroke="{INK}" stroke-width="2"/>',
           f'<path d="M{-sw / 2 + 12:.0f},{-sh / 2 + 10:.0f} H{sw / 2 - 12:.0f} M{-sw / 2 + 12:.0f},{sh / 2 - 10:.0f} H{sw / 2 - 12:.0f}" stroke="{INK}" stroke-width="0.8" opacity="0.45"/>']
    n = max(1, round(shown * len(words)))
    k = 0
    for i, (l_, wd) in enumerate(zip(lines, widths)):
        x = -wd / 2
        y = -sh / 2 + 23 + lh * i + CAP_SIZE * 0.86
        for w_ in l_:
            if k < n:
                out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Baskerville, serif" font-size="{CAP_SIZE}" fill="{INK}">{escape(w_)}</text>')
            x += CAP_FONT.getlength(w_) + space
            k += 1
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- frames
def compose(F, cap, alpha=None):
    body = list(F.o)
    if alpha is not None:
        fl, bk = surfaces(alpha)
        body.append(f'<clipPath id="clipF"><polygon points="{fl}"/></clipPath><g clip-path="url(#clipF)">{"".join(F.sh["floor"])}</g>')
        body.append(f'<clipPath id="clipB"><polygon points="{bk}"/></clipPath><g clip-path="url(#clipB)">{"".join(F.sh["back"])}</g>')
        body += [svg for _, svg in sorted(F.stage, key=lambda s: -s[0])]
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', defs(), EXTRA,
                      '<g filter="url(#grain)">'] + body +
                     ["</g>", f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>',
                      f'<rect width="{W}" height="{H}" fill="url(#vignette)"/>', cap, "</svg>"])


def new_frame():
    F = mp.Frame()
    F.sh = {"floor": [], "back": []}
    F.add(f'<g transform="{mp.mat((-6000, 1500, 7000), (1, 0, 0), (0, 0, -1))}"><rect width="12000" height="{7000 - DZ}" fill="url(#wallpaper)"/></g>')
    F.add(f'<g transform="{mp.mat((-9000, 1500, DZ), (1, 0, 0), (0, -1, 0))}"><rect width="18000" height="30000" fill="url(#planks)"/>'
          f'<rect width="18000" height="60" fill="#000" opacity="0.45"/></g>')
    return F


def frame_cover():
    camera(14, 6, 1.0, (0, 45, DZ + CHV / 2), (W / 2 + 10, 820))
    F = new_frame()
    standing_book(F)
    return compose(F, caption("October 1957."))


def frame_opening(alpha=58.0):
    camera(22, 26, 0.98, (0, -430, 300), (W / 2 - 20, 900))
    F = new_frame()
    open_book(F, alpha)
    scene1_stage(F, 2.0, alpha)
    return compose(F, caption("October 1957."), alpha)


def frame_full(t=8.62):
    camera(0, 14, 1.42, (0, 146, 1040), (W / 2, 55))
    F = new_frame()
    open_book(F, OPEN)
    scene1_stage(F, t, OPEN)
    return compose(F, caption("It beeps."), OPEN)


if __name__ == "__main__":
    out = HERE / "vtest"
    out.mkdir(exist_ok=True)
    for name, svg in (("v1_cover", frame_cover()), ("v2_opening", frame_opening()), ("v3_full", frame_full())):
        (out / f"{name}.svg").write_text(svg)
    print("wrote test frames to", out)


# ---------------------------------------------------------------- pieces attached to the backdrop move with it
def attach(alpha):
    """Maps a point laid out for the fully open book to where it is when the backdrop stands at `alpha`.
    Every point rides an imaginary layer parallel to the backdrop (a parallel fold), so things in front
    of the backdrop fold flat with the page instead of swinging through it. Linear, so it maps vectors too."""
    so, co = math.sin(math.radians(OPEN)), math.cos(math.radians(OPEN))
    sa, ca = math.sin(math.radians(alpha)), math.cos(math.radians(alpha))

    def P(p):
        s_ = p[2] / so
        return (p[0], p[1] + s_ * (co - ca), s_ * sa)
    return P


def aplace(F, O, U, V, art, alpha, bias=0.0):
    P = attach(alpha)
    F.stage.append((P(O)[1] + bias, place(P(O), P(U), P(V), art)))


def abracket(F, p, alpha, depth_bias=0.0):
    """A brass arm from the backdrop out to p (p given for the fully open book)."""
    P = attach(alpha)
    a = math.radians(OPEN)
    yb = -p[2] * math.cos(a) / math.sin(a)
    q = (p[0], yb, p[2])
    s1.wire3d(F, [P(q), P(p)], depth_bias=depth_bias, width=2.6)
    tab = [P((p[0] + dx, yb - 0.5, p[2] + dz)) for dx, dz in ((-14, 14), (14, 14), (14, -14), (-14, -14))]
    F.stage.append((P(q)[1] - 1, f'<polygon points="{mp.poly(tab)}" fill="#e8dcbc" stroke="{INK}" stroke-width="1"/>'))


def acast(F, O, U, V, sil, alpha, op=0.32):
    P = attach(alpha)
    cast(F, P(O), P(U), P(V), sil, alpha, op)
