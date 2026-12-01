"""Scene 1 (about 9 s): "October 1957. The Soviets launch Sputnik. It does one thing. It beeps."

The GPS book stands on the desk, falls flat (camera shake, a puff of paper flecks) and opens.
The camera pushes in until the paper fills the frame, and the world rises on visible pop-up
mechanisms: the night sky on paper struts, the OCTOBER 1957 banner dropping on two wires, a
paper moon swinging in on a pendulum wire, a brass orbit ring lifting off the page on support
wires, clouds sliding in on PULL strips. A rocket rides a curved launch wire across the sky,
pops its nose cone, and Sputnik transfers onto the orbit ring, swings round to the front and
beeps. The narration is shown word by word on a paper strip, in time with the voice.

Writes one SVG per frame into svg1/ (or test frames into svg1test/ for times given in seconds).
"""
import math
import random
import sys
from html import escape
from pathlib import Path

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "frame"))
import make_popup_frame as mp  # noqa: E402
from make_popup_frame import INK, CREAM, RED, FONT, HEAD, LX, LY, star4, text, defs  # noqa: E402

FPS, DUR = 30, 9.0
W, H = 1920, 1080
DZ, PZ = -45.0, -35.0                  # desk level; underside of the page blocks when open
CW, CY0, CY1 = 652.0, -22.0, 842.0     # cover boards: x 0..652 (spine at x=0), y -22..842
PW, PD = 620.0, 820.0                  # page block: x 0..620, y 0..820
T_FALL, T_LAND, T_OPEN0, T_OPEN = 1.05, 1.85, 2.0, 2.8
OUT = HERE / "svg1"
BRASS, BRASS_D = "#d8b24f", "#5a4316"

# narration: start time, spoken length of the stand-in read, and the words shown with
# rough spoken weights (syllables) so each word appears as it is said
LINES = [(1.95, 2.15, [("October", 3), ("1957.", 6)]),
         (4.15, 1.95, [("The", 1), ("Soviets", 3), ("launch", 1), ("Sputnik.", 2)]),
         (6.2, 1.30, [("It", 1), ("does", 1), ("one", 1), ("thing.", 1)]),
         (7.5, 0.86, [("It", 1), ("beeps.", 1)])]
CAP_FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Baskerville.ttc", 56, index=0)


# ---------------------------------------------------------------- easing
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def prog(t, a, b):
    return clamp01((t - a) / (b - a))


def smooth(u):
    return u * u * (3 - 2 * u)


def ease_in(u):
    return u * u


def ease_out(u):
    return 1 - (1 - u) ** 3


def ease_io(u):
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def back(u, s=1.8):
    u -= 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- camera
KEYS = [(0.0, 24, 12, 0.92, (326, -67, 380)),
        (1.0, 24, 12, 0.98, (326, -67, 380)),
        (2.0, 12, 21, 1.22, (326, 420, -30)),
        (3.0, 6, 9, 1.66, (0, 560, 215)),
        (4.3, 6, 9, 1.70, (0, 560, 225)),
        (5.7, 5, 8, 1.74, (140, 545, 250)),
        (6.9, 4, 9, 1.86, (0, 520, 225)),
        (9.0, 4, 9, 1.98, (0, 520, 228))]


def set_camera(t):
    for i in range(len(KEYS) - 1):
        t0, *a = KEYS[i]
        t1, *b = KEYS[i + 1]
        if t <= t1 or i == len(KEYS) - 2:
            break
    u = smooth(prog(t, t0, t1))
    mp.set_cam(lerp(a[0], b[0], u), lerp(a[1], b[1], u))
    mp.CAM["S"] = lerp(a[2], b[2], u)
    look = tuple(lerp(p, q, u) for p, q in zip(a[3], b[3]))
    l = mp.lin(look)
    mp.CAM["CX"], mp.CAM["CY"] = W / 2 - l[0], H / 2 - l[1]


def facing(n):
    c = mp.CAM
    return n[0] * -c["sa"] * c["ce"] + n[1] * -c["ca"] * c["ce"] + n[2] * c["se"] > 1e-4


def place(O, U, V, art):
    return f'<g transform="{mp.mat(O, U, V)}">{art}</g>'


def inplane(y, art):
    """Art drawn in a vertical plane at depth y, in coordinates (x, -z)."""
    return place((0, y, 0), (1, 0, 0), (0, 0, -1), art)


def wire3d(F, pts, depth_bias=0.0, width=3.2):
    """A brass wire through 3D points, split into segments so it sorts correctly with the paper."""
    for p, q in zip(pts, pts[1:]):
        a, b = mp.proj(p), mp.proj(q)
        F.stage.append(((p[1] + q[1]) / 2 + depth_bias,
                        f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{BRASS_D}" stroke-width="{width + 2.4:.1f}" stroke-linecap="round"/>'
                        f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{BRASS}" stroke-width="{width:.1f}" stroke-linecap="round"/>'))


# ---------------------------------------------------------------- book surfaces
def cover_art(w, h, *, title="GPS", subtitle="THE GLOBAL POSITIONING SYSTEM", volume="G", emblem=None):
    """Canonical tooled leather cover. No arguments beyond w/h reproduce the GPS artwork exactly.

    New volumes supply only title, subtitle, volume mark and a centered gold SVG engraving.
    The title area, border, mottle, gold gradient and decorative rules stay fixed.
    """
    cv = [f'<rect width="{w}" height="{h}" fill="#5c1a15"/>', f'<rect width="{w}" height="{h}" filter="url(#mottle)"/>',
          f'<rect x="0" y="0" width="14" height="{h}" fill="#3e110d" opacity="0.6"/>',
          f'<rect x="34" y="34" width="{w - 68}" height="{h - 68}" fill="none" stroke="url(#gold)" stroke-width="4"/>',
          f'<rect x="46" y="46" width="{w - 92}" height="{h - 92}" fill="none" stroke="url(#gold)" stroke-width="1.6"/>']
    for cx, cy, sx, sy in [(46, 46, 1, 1), (w - 46, 46, -1, 1), (46, h - 46, 1, -1), (w - 46, h - 46, -1, -1)]:
        cv.append(f'<g transform="translate({cx},{cy}) scale({sx},{sy})"><path d="M0,0 L46,0 C30,8 18,18 12,30 C8,18 6,10 0,0 Z M0,0 L0,46 C8,30 18,18 30,12 C18,8 10,6 0,0 Z" fill="url(#gold)"/>'
                  f'<circle cx="22" cy="22" r="5" fill="url(#gold)"/></g>')
    if emblem is None:
        gx, gy, gr = w / 2, 268, 104
        cv.append(f'<g fill="none" stroke="url(#gold)">'
                  f'<circle cx="{gx}" cy="{gy}" r="{gr}" stroke-width="4"/>'
                  f'<ellipse cx="{gx}" cy="{gy}" rx="{gr * 0.45}" ry="{gr}" stroke-width="2"/><ellipse cx="{gx}" cy="{gy}" rx="{gr * 0.8}" ry="{gr}" stroke-width="2"/>'
                  f'<line x1="{gx}" y1="{gy - gr}" x2="{gx}" y2="{gy + gr}" stroke-width="2"/><line x1="{gx - gr}" y1="{gy}" x2="{gx + gr}" y2="{gy}" stroke-width="2"/>'
                  f'<path d="M{gx - gr * 0.92},{gy - 40} H{gx + gr * 0.92} M{gx - gr * 0.92},{gy + 40} H{gx + gr * 0.92}" stroke-width="1.6"/>'
                  f'<ellipse cx="{gx}" cy="{gy}" rx="{gr * 1.55}" ry="{gr * 0.42}" stroke-width="3" transform="rotate(-16 {gx} {gy})"/></g>')
        sx, sy = gx + gr * 1.45, gy - 52
        cv.append(f'<g transform="translate({sx:.0f},{sy:.0f}) rotate(-16)" fill="url(#gold)">'
                  f'<rect x="-9" y="-9" width="18" height="18"/><rect x="-44" y="-6" width="30" height="12"/><rect x="14" y="-6" width="30" height="12"/>'
                  f'<rect x="-16" y="-1.5" width="32" height="3"/></g>')
    else:
        cv.append(f'<g transform="translate({w / 2} 268)">{emblem}</g>')
    cv.append(f'<line x1="110" y1="418" x2="{w - 110}" y2="418" stroke="url(#gold)" stroke-width="2"/>')
    if title == "GPS":
        # Exact original type treatment, retained for the original film and GPS remake.
        for dy, col in ((3, "#260705"), (0, "url(#gold)")):
            cv.append(f'<text x="{w / 2}" y="{580 + dy}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="178" letter-spacing="22" fill="{col}">GPS</text>')
    else:
        # One or two short subject lines fit between the unchanged decorative rules.
        rows = title.splitlines()
        if not 1 <= len(rows) <= 2 or any(not row.strip() for row in rows):
            raise ValueError("Cover title must have one or two nonempty lines")
        longest = max(map(len, rows))
        size = min(150, 432 / max(1, longest) / .78, 155 / len(rows))
        spacing = min(22, size * .08)
        line_height = size * 1.08
        baseline = 515 + size * .32 - (len(rows) - 1) * line_height / 2
        for i, row in enumerate(rows):
            for dy, col in ((3, "#260705"), (0, "url(#gold)")):
                cv.append(f'<text x="{w / 2}" y="{baseline + i * line_height + dy:.2f}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="{size:.2f}" letter-spacing="{spacing:.2f}" fill="{col}">{escape(row)}</text>')
    cv.append(f'<line x1="110" y1="612" x2="{w - 110}" y2="612" stroke="url(#gold)" stroke-width="2"/>')
    subsize = 21 if subtitle == "THE GLOBAL POSITIONING SYSTEM" else min(21, 420 / max(1, len(subtitle)) / .75)
    subspace = 3 if subtitle == "THE GLOBAL POSITIONING SYSTEM" else min(3, subsize * .14)
    cv.append(f'<text x="{w / 2}" y="660" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="{subsize:g}" letter-spacing="{subspace:g}" fill="url(#gold)">{escape(subtitle)}</text>')
    cv.append(f'<text x="{w / 2}" y="712" text-anchor="middle" font-family="{FONT}" font-style="italic" font-size="31" fill="url(#gold)">An Illustrated Encyclopedia</text>')
    cv.append(f'<text x="{w / 2}" y="790" text-anchor="middle" font-family="{HEAD}" font-size="21" letter-spacing="8" fill="url(#gold)">VOLUME {escape(str(volume))}</text>')
    cv.append(f'<rect width="{w}" height="{h}" fill="none" stroke="#2a0806" stroke-width="3"/>')
    return "".join(cv)


def spine_art(w, h):
    sp = [f'<rect width="{w}" height="{h}" fill="#4a1410"/>', f'<rect width="{w}" height="{h}" filter="url(#mottle)"/>']
    for yb in (110, 230, 600, 720):
        sp.append(f'<rect x="0" y="{yb}" width="{w}" height="16" fill="#6a2219"/><rect x="0" y="{yb}" width="{w}" height="4" fill="#8a3a2c"/>'
                  f'<rect x="0" y="{yb + 13}" width="{w}" height="3" fill="#2a0806"/>')
    sp.append(f'<rect x="8" y="270" width="{w - 16}" height="300" fill="none" stroke="url(#gold)" stroke-width="2"/>')
    sp.append(f'<text x="{w / 2}" y="440" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2" fill="url(#gold)">GPS</text>')
    sp.append(f'<text x="{w / 2}" y="680" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="22" fill="url(#gold)">G</text>')
    return "".join(sp)


def edges(top=0, bot=0):
    def art(w, h):
        s = [f'<rect width="{w}" height="{h}" fill="#e6d8b6"/>']
        k = top + 2.5
        while k < h - bot - 1:
            s.append(f'<line x1="0" y1="{k:.1f}" x2="{w}" y2="{k:.1f}" stroke="#b9a57d" stroke-width="0.8"/>')
            k += 3
        if top:
            s.append(f'<rect width="{w}" height="{top}" fill="#3e110d"/>')
        if bot:
            s.append(f'<rect y="{h - bot}" width="{w}" height="{bot}" fill="#3e110d"/>')
        return "".join(s)
    return art


def solid(col):
    return lambda w, h: f'<rect width="{w}" height="{h}" fill="{col}"/>'


ENTRIES = {
    "L": ("SPUTNIK,", " n.", ["The first artificial satellite, launched by the",
                             "Soviet Union on 4 October 1957: a polished metal",
                             "ball about 58 cm across, trailing four long",
                             "antennas. It did one thing. It beeped."]),
    "R": ("SPACE AGE,", " beginning of.", ["Sputnik circled the Earth every 96 minutes,",
                                          "sending down a simple radio beep that anyone",
                                          "with a receiver could hear."]),
}


def page_art(side):
    def art(w, h):
        rnd = random.Random(1 if side == "L" else 2)
        grad = "pageL" if side == "L" else "pageR"
        head, tail, lines = ENTRIES[side]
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


def box(F, x0, x1, y0, y1, z0, z1, arts, P, Vv):
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    spec = {"top": ((x0, y1, z1), (1, 0, 0), (0, -1, 0), (w, d), (0, 0, 1)),
            "bottom": ((x1, y1, z0), (-1, 0, 0), (0, -1, 0), (w, d), (0, 0, -1)),
            "left": ((x0, y1, z0), (0, 0, 1), (0, -1, 0), (h, d), (-1, 0, 0)),
            "right": ((x1, y1, z1), (0, -1, 0), (0, 0, -1), (d, h), (1, 0, 0)),
            "head": ((x0, y1, z1), (1, 0, 0), (0, 0, -1), (w, h), (0, 1, 0)),
            "tail": ((x0, y0, z1), (1, 0, 0), (0, 0, -1), (w, h), (0, -1, 0))}
    for name, fn in arts.items():
        O, U, V, (aw, ah), n = spec[name]
        if facing(Vv(n)):
            F.add(place(P(O), Vv(U), Vv(V), fn(aw, ah)))


def corners(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def desk_shadow(F, pts3d, op=0.5, blur="bigblur"):
    flat = [(p[0] + (p[2] - DZ) * LX, p[1] + (p[2] - DZ) * LY) for p in pts3d]
    h2 = hull([(round(x, 1), round(y, 1)) for x, y in flat])
    F.add(f'<polygon points="{mp.poly([(x, y, DZ + 0.2) for x, y in h2])}" fill="#0c0604" opacity="{op}" filter="url(#{blur})"/>')


def fall_angle(t):
    if t < T_FALL:
        return 90.0
    if t < 1.3:
        return 90 - 6 * smooth(prog(t, T_FALL, 1.3))
    if t < T_LAND:
        return 84 * (1 - ease_in(prog(t, 1.3, T_LAND)))
    if t < T_OPEN0:
        return 4.0 * math.sin(math.pi * prog(t, T_LAND, T_OPEN0))
    return 0.0


def closed_book(F, t):
    a = math.radians(fall_angle(t))
    ca_, sa_ = math.cos(a), math.sin(a)

    def P(p):
        y, z = p[1] - CY0, p[2] - DZ
        return (p[0], CY0 + y * ca_ - z * sa_, DZ + y * sa_ + z * ca_)

    def Vv(v):
        return (v[0], v[1] * ca_ - v[2] * sa_, v[1] * sa_ + v[2] * ca_)

    desk_shadow(F, [P(c) for c in corners(0, CW, CY0, CY1, -45, 45)], op=0.45)
    desk_shadow(F, [P(c) for c in corners(-8, CW + 8, CY0 - 8, CY1 + 8, -45, -40)], op=0.55, blur="sblur")
    box(F, 0, CW, CY0, CY1, -45, 45,
        {"top": cover_art, "left": spine_art, "head": edges(10, 10), "tail": edges(10, 10), "right": edges(10, 10)}, P, Vv)
    if t < 1.1:  # the little paper Sputnik peeking out of the top of the pages
        sink = 72 * smooth(prog(t, 0.82, 1.04))
        bob = 10 * math.sin(2 * math.pi * 1.4 * t) * (1 - prog(t, 0.7, 0.82))
        ztop = 819 + 36 - sink + bob
        vis = max(0.0, ztop - 819)
        pulse = prog(t, 0.3, 0.42) * (1 - prog(t, 0.62, 0.72))
        sk = [f'<clipPath id="peek"><rect x="-60" y="-90" width="240" height="{90 + vis:.1f}"/></clipPath><g clip-path="url(#peek)">']
        for (x2, y2) in ((120, -40), (138, -6), (104, -66)):
            sk.append(f'<line x1="40" y1="20" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/>'
                      f'<line x1="40" y1="20" x2="{x2}" y2="{y2}" stroke="#e4e7ea" stroke-width="2" stroke-linecap="round"/>')
        sk.append(f'<circle cx="34" cy="34" r="30" fill="url(#metal)" stroke="{INK}" stroke-width="2"/></g>')
        if pulse > 0:
            sk.append(f'<g opacity="{pulse:.2f}"><path d="M-10,4 A36,36 0 0 1 4,-22 M-26,2 A54,54 0 0 1 -8,-36" stroke="#d9503c" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
        F.add(place((470, -67, ztop), (1, 0, 0), (0, 0, -1), "".join(sk)))


def opening_book(F, t):
    u = prog(t, T_OPEN0, T_OPEN)
    b = math.radians(180 * ease_io(u))
    cb, sb = math.cos(b), math.sin(b)

    def P(p):
        return (p[0] * cb - p[2] * sb, p[1], p[0] * sb + p[2] * cb)

    def Vv(v):
        return (v[0] * cb - v[2] * sb, v[1], v[0] * sb + v[2] * cb)

    def I(p):
        return p

    desk_shadow(F, corners(0, CW, CY0, CY1, -45, 0) + [P(c) for c in corners(0, CW, CY0, CY1, 0, 45)], op=0.45)
    box(F, 0, CW, CY0, CY1, -45, PZ, {"top": solid("#5c1d17"), "tail": solid("#3a110d"), "right": solid("#3a110d")}, I, I)
    box(F, 0, PW, 0, PD, PZ, 0, {"top": page_art("R"), "tail": edges(), "right": edges()}, I, I)

    def board():
        box(F, 0, CW, CY0, CY1, -PZ, 45, {"top": cover_art, "bottom": solid("#5c1d17"), "tail": solid("#3a110d"),
                                          "right": solid("#3a110d"), "head": solid("#3a110d")}, P, Vv)

    def pages():
        box(F, 0, PW, 0, PD, 0, -PZ, {"bottom": page_art("L"), "tail": edges(), "right": edges(), "head": edges()}, P, Vv)
    if b < math.pi / 2:
        pages()
        board()
    else:
        board()
        pages()


def open_book(F):
    poly = mp.poly
    desk_shadow(F, corners(-CW, CW, CY0, CY1, DZ, PZ), op=0.5, blur="sblur")
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (CW, CY0, PZ), (CW, CY1, PZ), (-CW, CY1, PZ)])}" fill="#5c1d17"/>')
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (CW, CY0, PZ), (CW, CY0, DZ), (-CW, CY0, DZ)])}" fill="#3a110d"/>')
    F.add(f'<polygon points="{poly([(-CW, CY0, PZ), (-CW, CY1, PZ), (-CW, CY1, DZ), (-CW, CY0, DZ)])}" fill="#46150f"/>')
    for x0 in (-PW, 0.0):
        F.add(place((x0, 0, 0), (1, 0, 0), (0, 0, -1), edges()(PW, -PZ)))
    F.add(place((-PW, PD, 0), (0, -1, 0), (0, 0, -1), edges()(PD, -PZ)))
    F.add(place((-PW, PD, 0), (1, 0, 0), (0, -1, 0), page_art("L")(PW, PD)))
    F.add(place((0, PD, 0), (1, 0, 0), (0, -1, 0), page_art("R")(PW, PD)))
    F.add(f'<polyline points="{poly([(0, 0, 0.3), (0, PD, 0.3)])}" stroke="#7d6845" stroke-width="2" fill="none" opacity="0.7"/>')


def dust(t):
    """Paper flecks thrown out from under the book when it lands (screen space)."""
    if not (T_LAND <= t < T_LAND + 0.8):
        return ""
    tau = t - T_LAND
    rnd = random.Random(21)
    out = []
    for k in range(34):
        side = rnd.random()
        if side < 0.6:
            p = (rnd.uniform(0, CW), CY0, DZ)
        elif side < 0.8:
            p = (0, rnd.uniform(CY0, CY1 * 0.5), DZ)
        else:
            p = (CW, rnd.uniform(CY0, CY1 * 0.5), DZ)
        sx, sy = mp.proj(p)
        vx = rnd.uniform(-260, 260) + (-160 if p[0] == 0 else 160 if p[0] == CW else 0)
        vy = rnd.uniform(-420, -160)
        x, y = sx + vx * tau, sy + vy * tau + 0.5 * 1300 * tau * tau
        size = rnd.uniform(3, 7) * (1 - tau / 0.8)
        if size <= 0.3:
            continue
        ang = rnd.uniform(0, 180) + 720 * tau
        out.append(f'<rect x="{x - size:.1f}" y="{y - size * 0.6:.1f}" width="{2 * size:.1f}" height="{1.2 * size:.1f}" fill="#efe4c8" stroke="#8f7c5a" stroke-width="0.6" transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>')
    return "".join(out)


# ---------------------------------------------------------------- pop-up pieces
def rising(F, x0, y0, w, h, art, sil, lean_deg, shadow_op=0.3):
    """A piece hinged at its base: folded flat toward the viewer at 90 degrees, standing at 0."""
    l = math.radians(lean_deg)
    O = (x0, y0 - h * math.sin(l), h * math.cos(l))
    U, V = (1, 0, 0), (0, math.sin(l), -math.cos(l))
    body = art if facing((0, -math.cos(l), -math.sin(l))) else f'<path d="{sil}" fill="#e3d6b3" stroke="{INK}" stroke-width="1.4"/>'
    F.stage.append((y0, place(O, U, V, body)))
    if lean_deg < 88:
        F.shadows.append(f'<g transform="{mp.shadow_mat(O, U, V)}"><path d="{sil}" fill="#1c1008" opacity="{shadow_op}" filter="url(#sblur)"/></g>')
    return O, U, V


def lean_at(t, t0, t1, s=2.3):
    return 90 * (1 - back(prog(t, t0, t1), s))


def glue_tabs(F, x0, y0, w):
    for xa in (x0 + 26, x0 + w - 86):
        F.stage.append((y0 + 1, f'<polygon points="{mp.poly([(xa, y0, 0.4), (xa + 60, y0, 0.4), (xa + 50, y0 - 26, 0.4), (xa + 10, y0 - 26, 0.4)])}" '
                                 f'fill="#e8dcbc" stroke="{INK}" stroke-width="1.1"/>'))


def strut(F, page_pt, top_pt, depth):
    """A folded paper strut from the page up to a standing piece."""
    hw = 14
    quad = [(page_pt[0] - hw, page_pt[1], 0.5), (page_pt[0] + hw, page_pt[1], 0.5),
            (top_pt[0] + hw, top_pt[1], top_pt[2]), (top_pt[0] - hw, top_pt[1], top_pt[2])]
    mid = [((quad[0][i] + quad[3][i]) / 2) for i in range(3)], [((quad[1][i] + quad[2][i]) / 2) for i in range(3)]
    F.stage.append((depth, f'<polygon points="{mp.poly(quad)}" fill="#eadfc2" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
                           f'<polyline points="{mp.poly([tuple(mid[0]), tuple(mid[1])])}" stroke="#a8946c" stroke-width="1.2" fill="none"/>'))


BD_W, BD_H = 1320, 540   # the sky panel is wider than the pages so the close camera never sees past it


def backdrop_art():
    bw, bh = BD_W, BD_H
    shape = f"M0,{bh} L0,90 C230,40 430,18 {bw / 2},16 C{bw - 430},18 {bw - 230},40 {bw},90 L{bw},{bh} Z"
    s = [f'<path d="{shape}" fill="{CREAM}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round"/>',
         f'<clipPath id="bdclip"><path d="{shape}"/></clipPath><g clip-path="url(#bdclip)">',
         f'<rect width="{bw}" height="{bh}" fill="url(#skyg)"/><rect width="{bw}" height="{bh}" fill="url(#hatchH)" opacity="0.5"/>',
         f'<ellipse cx="580" cy="200" rx="540" ry="60" fill="#e9e2cf" opacity="0.10" transform="rotate(-12 580 200)" filter="url(#soft)"/>']
    rs = random.Random(11)
    for _ in range(150):
        x, y = rs.uniform(15, bw - 15), rs.uniform(30, bh - 10)
        s.append(f'<path d="{star4(x, y, rs.choice([2.5, 3, 3.5, 4, 5, 7, 9]))}" fill="#f5ecd2" opacity="{rs.uniform(0.55, 1):.2f}"/>')
    s.append("</g>")
    s.append(f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    return "".join(s), shape


def blob(cx, cy, rx, ry, seed, n=30):
    """A closed, smooth, irregular coastline around an ellipse (Catmull-Rom through jittered points)."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.3) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + 0.22 * math.sin(3 * a + ph[0]) + 0.14 * math.sin(5 * a + ph[1]) + 0.09 * math.sin(9 * a + ph[2]) + rnd.uniform(-0.06, 0.06)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f} "
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} "
    return d + "Z"


def earth_art():
    ew, eh = 1120, 160
    shape = f"M0,{eh} L0,120 Q{ew / 2},-60 {ew},120 L{ew},{eh} Z"
    s = [f'<path d="{shape}" fill="{CREAM}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round"/>',
         f'<path d="{shape}" fill="#3f6f8d"/>',
         f'<clipPath id="earthclip"><path d="{shape}"/></clipPath><g clip-path="url(#earthclip)">']
    for k in (28, 56, 84, 112):
        s.append(f'<path d="M0,{120 + k} Q{ew / 2},{-60 + k * 1.4} {ew},{120 + k}" stroke="#d6e6ee" stroke-width="1.2" fill="none" opacity="0.4"/>')
    for k in range(-5, 6):
        s.append(f'<path d="M{ew / 2 + k * 70},{30 + abs(k) * 4} Q{ew / 2 + k * 95},{100} {ew / 2 + k * 120},{eh}" stroke="#d6e6ee" stroke-width="1" fill="none" opacity="0.3"/>')
    for (cx, cy, rx, ry, seed) in [(650, 78, 210, 34, 3), (470, 128, 80, 34, 5), (820, 120, 70, 22, 9),
                                   (230, 132, 95, 22, 4), (1000, 150, 60, 18, 6), (585, 62, 26, 9, 12), (330, 96, 24, 8, 14)]:
        land = blob(cx, cy, rx, ry, seed)
        s.append(f'<path d="{land}" fill="none" stroke="#d6e6ee" stroke-width="7" opacity="0.22"/>')
        s.append(f'<path d="{land}" fill="#8ea676" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>')
    s.append(f'<rect width="{ew}" height="{eh}" fill="url(#hatch)" opacity="0.25"/></g>')
    s.append(f'<path d="M0,120 Q{ew / 2},-60 {ew},120" stroke="#a9d6ea" stroke-width="7" fill="none" opacity="0.85"/>')
    s.append(f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    return "".join(s), shape


def cloud_art(w, seed):
    rnd = random.Random(seed)
    d = "M0,70 L0,40 "
    x = 0.0
    while x < w - 10:
        step = rnd.uniform(40, 70)
        top = rnd.uniform(4, 22)
        d += f"C{x + step * 0.1:.0f},{top:.0f} {x + step * 0.9:.0f},{top:.0f} {min(w, x + step):.0f},{rnd.uniform(30, 42):.0f} "
        x += step
    d += f"L{w},70 Z"
    return (f'<path d="{d}" fill="#efe6d0" stroke="{INK}" stroke-width="1.5"/>'
            f'<clipPath id="cc{seed}"><path d="{d}"/></clipPath><rect y="40" width="{w}" height="30" fill="url(#hatch)" opacity="0.4" clip-path="url(#cc{seed})"/>'), d


def rocket_body(t, flame, with_cone):
    """The rocket drawn nose-up with its middle at (0, 0)."""
    s = ['<g transform="translate(-45 -150)">']
    if flame:
        k = int(t * FPS) % 2
        outer = ("M14,258 L76,258 L68,300 L59,282 L52,350 L45,310 L38,356 L31,286 L22,304 Z" if k == 0 else
                 "M14,258 L76,258 L70,292 L60,286 L54,342 L45,318 L36,346 L30,290 L20,298 Z")
        s.append(f'<path d="{outer}" fill="#f39a2b" stroke="#b85a14" stroke-width="1.5"/>')
        s.append('<path d="M28,258 L62,258 L56,288 L49,276 L45,316 L41,278 L34,290 Z" fill="#ffd66b"/>')
    s.append(f'<path d="M35,120 C28,150 20,210 18,252 L35,252 Z" fill="#cfcabd" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<path d="M55,120 C62,150 70,210 72,252 L55,252 Z" fill="#c2bdb0" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<rect x="35" y="40" width="20" height="214" fill="#dcd8cc" stroke="{INK}" stroke-width="1.6"/>')
    s.append(f'<rect x="47" y="40" width="8" height="214" fill="url(#hatch)"/>')
    s.append(f'<rect x="35" y="64" width="20" height="7" fill="{RED}"/>')
    for nx in (16, 36, 48, 66):
        s.append(f'<rect x="{nx}" y="252" width="8" height="7" fill="#4a4a4a" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<rect x="30" y="142" width="30" height="16" rx="2" fill="#efe6d0" stroke="{INK}" stroke-width="1.3"/>')  # the clip on the wire
    if with_cone:
        s.append(f'<path d="M35,40 L45,0 L55,40 Z" fill="#e8e4d8" stroke="{INK}" stroke-width="1.6"/>')
    s.append("</g>")
    return "".join(s)


# the rig: an orbit ring lifted on support wires, and a curved launch wire that joins it
RING_C, RING_RX, RING_RY, RING_Z = (0.0, 520.0), 380.0, 150.0, 255.0


def rig_rise(t):
    return back(prog(t, 3.3, 4.1), 1.6)


def ring_pt(phi, rise):
    return (RING_C[0] + RING_RX * math.cos(phi), RING_C[1] + RING_RY * math.sin(phi),
            rise * (RING_Z + RING_RY * math.sin(phi) * 0.25))


LAUNCH = [(-20, 482, 30), (-30, 474, 270), (230, 480, 365), None]


def launch_pt(s, rise):
    p0, p1, p2 = LAUNCH[0], LAUNCH[1], LAUNCH[2]
    p3 = ring_pt(0, 1.0)
    pts = [p0, p1, p2, p3]
    q = [sum(c * p[i] for c, p in zip(((1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3), pts)) for i in range(3)]
    q[2] *= rise
    return tuple(q)


def rocket_s(t):
    return ease_io(prog(t, 4.25, 5.75))


def sputnik_art(t, scale, rot):
    grow = ease_out(prog(t, 6.75, 7.25))
    p = [f'<g transform="scale({scale:.3f}) rotate({rot:.2f})">', '<g transform="translate(-75 -70)">']
    for i, r in enumerate((60, 90, 120)):  # beep rings behind the ball
        sc = back(prog(t, 8.02 + 0.06 * i, 8.24 + 0.06 * i), 2.0)
        if sc <= 0.01:
            continue
        sc *= 1 + 0.18 * math.sin(math.pi * prog(t, 8.52 + 0.06 * i, 8.8 + 0.06 * i))
        rr = r * sc
        for a0, a1 in ((140, 220), (232, 308)):
            q0 = (75 + rr * math.cos(math.radians(a0)), 70 - rr * math.sin(math.radians(a0)))
            q1 = (75 + rr * math.cos(math.radians(a1)), 70 - rr * math.sin(math.radians(a1)))
            p.append(f'<path d="M{q0[0]:.1f},{q0[1]:.1f} A{rr:.1f},{rr:.1f} 0 0 0 {q1[0]:.1f},{q1[1]:.1f}" stroke="#f1e5c4" stroke-width="8" fill="none" stroke-linecap="round"/>'
                     f'<path d="M{q0[0]:.1f},{q0[1]:.1f} A{rr:.1f},{rr:.1f} 0 0 0 {q1[0]:.1f},{q1[1]:.1f}" stroke="{RED}" stroke-width="4.4" fill="none" stroke-linecap="round"/>')
    for (x1, y1, x2, y2) in [(98, 54, 206, 20), (108, 66, 209, 54), (106, 82, 205, 100), (96, 94, 197, 132)]:
        ex, ey = x1 + (x2 - x1) * grow, y1 + (y2 - y1) * grow
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
                 f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#d9dde2" stroke-width="1.2" stroke-linecap="round"/>')
    p.append(f'<line x1="75" y1="104" x2="75" y2="128" stroke="{BRASS_D}" stroke-width="4.5"/><line x1="75" y1="104" x2="75" y2="128" stroke="{BRASS}" stroke-width="2.2"/>')
    p.append(f'<rect x="63" y="122" width="24" height="12" rx="2" fill="#efe6d0" stroke="{INK}" stroke-width="1.2"/>')
    p.append(f'<circle cx="75" cy="70" r="37" fill="url(#metal)" stroke="{INK}" stroke-width="2"/>')
    p.append('<clipPath id="spclip"><circle cx="75" cy="70" r="37"/></clipPath>'
             '<g clip-path="url(#spclip)"><path d="M75,20 A50,50 0 0 1 75,120 A37,37 0 0 0 75,20 Z" fill="url(#hatch)"/></g>')
    p.append(f'<path d="M39,74 Q75,90 111,74" stroke="{INK}" stroke-width="1.3" fill="none"/>')
    for (tx, ty, ang, t0) in ((-118, 52, -14, 8.05), (-40, 196, 10, 8.55)):
        sc = back(prog(t, t0, t0 + 0.2), 2.2)
        if sc > 0.01:
            p.append(f'<g transform="translate({tx} {ty}) rotate({ang}) scale({sc:.3f})">'
                     f'<rect x="-8" y="-28" width="92" height="38" rx="4" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>'
                     f'<text x="38" y="0" text-anchor="middle" font-family="{FONT}" font-style="italic" font-size="30" fill="{RED}">beep</text></g>')
    p.append("</g></g>")
    return "".join(p)


def banner_art(zc, swing):
    w2 = 175
    s = [f'<g transform="translate(0 {-zc:.1f}) rotate({swing:.2f})">']
    for x in (-w2 + 20, w2 - 20):
        s.append(f'<line x1="{x}" y1="-22" x2="{x}" y2="-1400" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>')
        s.append(f'<circle cx="{x}" cy="-22" r="3.4" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1"/>')
    s.append(f'<path d="M{-w2},-22 L{w2},-22 L{w2},22 L{-w2},22 Z" fill="#efe2c2" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M{-w2},-12 L{-w2 - 40},-12 L{-w2 - 26},7 L{-w2 - 40},26 L{-w2 + 15},26 L{-w2 + 15},22 L{-w2},22 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M{w2},-12 L{w2 + 40},-12 L{w2 + 26},7 L{w2 + 40},26 L{w2 - 15},26 L{w2 - 15},22 L{w2},22 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
             f'<text x="0" y="10" text-anchor="middle" font-family="{HEAD}" font-size="28" font-weight="bold" letter-spacing="5" fill="{INK}">OCTOBER 1957</text>')
    s.append("</g>")
    return "".join(s)


def stage(F, t):
    # the sky, standing on two folded struts
    art, shape = backdrop_art()
    lean = lean_at(t, T_OPEN, 3.6)
    O, U, V = rising(F, -BD_W / 2, 720, BD_W, BD_H, art, shape, lean, shadow_op=0.32)
    glue_tabs(F, -BD_W / 2, 720, BD_W)
    for u in (80, BD_W - 80):
        top = tuple(O[i] + u * U[i] + 300 * V[i] for i in range(3))
        strut(F, (u - BD_W / 2 + (80 if u < BD_W / 2 else -80), 590), top, 655)

    # the moon swings in on a long pendulum wire
    if t > 3.2:
        pivot, L = (-720.0, 860.0), 620.0
        tau = t - 3.2
        th = math.radians(36 - 80 * math.exp(-1.9 * tau) * math.cos(2 * math.pi * 0.62 * tau))
        mx, mz = pivot[0] + L * math.sin(th), pivot[1] - L * math.cos(th)
        moon = (f'<line x1="{pivot[0]}" y1="{-pivot[1]}" x2="{mx:.1f}" y2="{-mz - 44:.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
                f'<circle cx="{mx:.1f}" cy="{-mz - 44:.1f}" r="3.4" fill="{BRASS}" stroke="{BRASS_D}"/>'
                f'<path transform="translate({mx:.1f} {-mz:.1f}) rotate({math.degrees(th) * 0.4:.1f})" d="M-10,-44 A46,46 0 1 0 34,26 A38,38 0 1 1 -10,-44 Z" fill="#f2e6c4" stroke="{INK}" stroke-width="1.5"/>')
        F.stage.append((705, inplane(705, moon)))

    # the banner drops in on two wires
    if t > 3.0:
        u = prog(t, 3.0, 3.75)
        zc = 395 + 900 * (1 - back(u, 2.0))
        swing = 6 * math.exp(-3 * max(0, t - 3.7)) * math.sin(2 * math.pi * 1.3 * max(0, t - 3.7))
        F.stage.append((700, inplane(700, banner_art(zc, swing))))

    # the rig lifts off the page
    rise = rig_rise(t)
    ring = [ring_pt(2 * math.pi * k / 96, rise) for k in range(97)]
    wire3d(F, ring)
    for phi in (math.radians(a) for a in (35, 145, 215, 325)):
        p = ring_pt(phi, rise)
        wire3d(F, [(p[0], p[1], 0.5), p], width=1.6)
    wire3d(F, [launch_pt(k / 40, rise) for k in range(41)], depth_bias=0.5)

    # the Earth's edge rises, then the clouds slide in from the sides
    art, shape = earth_art()
    rising(F, -560, 470, 1120, 160, art, shape, lean_at(t, 3.1, 3.9))
    glue_tabs(F, -560, 470, 1120)
    for side, seed in ((-1, 7), (1, 8)):
        u = back(prog(t, 3.5, 4.2), 1.3)
        final = -600 if side < 0 else 130
        x0 = lerp(final + side * 900, final, u)
        art, d = cloud_art(470, seed)
        rising(F, x0, 300, 470, 70, art, d, 0.0, shadow_op=0.25)

    # the rocket rides the launch wire, pops its nose cone and falls away
    if 4.2 <= t < 6.7:
        if t < 5.8:
            s = rocket_s(t)
            p = launch_pt(s, 1.0)
            q = launch_pt(min(1.0, s + 0.01), 1.0) if s < 1 else p
            r = launch_pt(max(0.0, s - 0.01), 1.0)
            dx, dz = (q[0] - r[0]), (q[2] - r[2])
            ang = math.degrees(math.atan2(dx, dz)) if (dx or dz) else 0.0
            pos, rot, cone = p, ang, t < 5.8
            flame = t < 5.75
        else:
            u = prog(t, 5.8, 6.7)
            p = ring_pt(0, 1.0)
            pos = (p[0] + 90 * u, p[1], p[2] + 60 * u - 760 * u * u)
            rot, cone, flame = 118 + 260 * u, False, False
        body = rocket_body(t, flame, cone)
        art = (f'<clipPath id="rclip"><rect x="-2000" y="-3000" width="4000" height="3000"/></clipPath>'
               f'<g clip-path="url(#rclip)"><g transform="translate({pos[0]:.1f} {-pos[2]:.1f}) rotate({rot:.2f})">{body}</g></g>')
        F.stage.append((pos[1] - 0.5, inplane(pos[1], art)))
    if 5.8 <= t < 6.6:  # nose-cone halves
        u = prog(t, 5.8, 6.6)
        p = ring_pt(0, 1.0)
        halves = ""
        for sgn, col in ((-1, "#e8e4d8"), (1, "#d6d1c3")):
            x = p[0] + 40 + sgn * 160 * u
            z = p[2] + 30 + 140 * u - 620 * u * u
            d = "M-10,20 L0,-20 L0,20 Z" if sgn < 0 else "M0,-20 L10,20 L0,20 Z"
            halves += f'<path d="{d}" transform="translate({x:.1f} {-z:.1f}) rotate({sgn * 420 * u:.1f})" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        F.stage.append((519, inplane(519, f'<clipPath id="hclip"><rect x="-2000" y="-3000" width="4000" height="3000"/></clipPath><g clip-path="url(#hclip)">{halves}</g>')))

    # launch smoke: paper puffs that billow out from behind the horizon
    puffs = []
    rnd = random.Random(31)
    for k in range(14):
        t0 = 4.22 + 0.045 * k
        sc = back(prog(t, t0, t0 + 0.35), 1.6) * (1 - smooth(prog(t, 5.25 + 0.03 * k, 5.95 + 0.03 * k)))
        if sc <= 0.01:
            continue
        x = -20 + rnd.uniform(-1, 1) * (30 + 10 * k) * (1 + 0.35 * max(0, t - t0))
        z = 100 + rnd.uniform(0, 70) + 10 * max(0, t - t0)
        r = rnd.uniform(22, 44) * sc
        puffs.append(f'<circle cx="{x:.1f}" cy="{-z:.1f}" r="{r:.1f}" fill="#efe6d2" stroke="{INK}" stroke-width="1.4"/>'
                     f'<path d="M{x + r * 0.2:.1f},{-z + r * 0.95:.1f} A{r:.1f},{r:.1f} 0 0 0 {x + r * 0.95:.1f},{-z + r * 0.2:.1f}" stroke="#bfb194" stroke-width="{r * 0.25:.1f}" fill="none"/>')
    if puffs:
        F.stage.append((476, inplane(476, "".join(puffs))))

    # Sputnik transfers onto the ring and swings round to the front
    if t >= 5.82:
        phi = math.radians(-92 * back(prog(t, 5.85, 6.85), 1.5))
        p = ring_pt(phi, 1.0)
        scale = lerp(0.45, 1.45, smooth(prog(t, 5.82, 6.85)))
        rot = 8 * math.exp(-3 * max(0, t - 6.85)) * math.sin(2 * math.pi * 1.6 * max(0, t - 6.85))
        bob = 4 * math.sin(2 * math.pi * 0.7 * max(0, t - 6.9))
        art = f'<g transform="translate({p[0]:.1f} {-(p[2] + 64 * scale + bob):.1f})">{sputnik_art(t, scale, rot)}</g>'
        F.stage.append((p[1] - 0.5, inplane(p[1], art)))


# ---------------------------------------------------------------- captions
def caption(t):
    cur = None
    for i, (st, dur, words) in enumerate(LINES):
        nxt = LINES[i + 1][0] if i + 1 < len(LINES) else DUR + 1
        if st - 0.05 <= t < nxt - 0.05:
            cur = (st, dur, words)
    if cur is None:
        return ""
    st, dur, words = cur
    space = CAP_FONT.getlength(" ")
    widths = [CAP_FONT.getlength(w) for w, _ in words]
    total = sum(widths) + space * (len(words) - 1)
    weights = [wt for _, wt in words]
    t_a, t_b = st + 0.1, st + dur - 0.3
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
    for (word, wt), wd in zip(words, widths):
        t_w = t_a + (t_b - t_a) * acc / sum(weights)
        acc += wt
        sc = back(prog(t, t_w, t_w + 0.18), 2.2)
        if sc > 0.01:
            cx = x + wd / 2
            out.append(f'<text x="{x:.1f}" y="19" font-family="Baskerville, serif" font-size="56" fill="{INK}" '
                       f'transform="translate({cx:.1f} 0) scale({sc:.3f}) translate({-cx:.1f} 0)">{word}</text>')
        x += wd + space
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- frame
def frame(t):
    set_camera(t)
    F = mp.Frame()
    mp.environment(F, DZ, 1500)
    if t < T_OPEN0:
        closed_book(F, t)
    elif t < T_OPEN:
        opening_book(F, t)
    else:
        open_book(F)
        stage(F, t)
        F.add(f'<clipPath id="pageclip"><polygon points="{mp.poly([(-PW, 0, 0), (PW, 0, 0), (PW, PD, 0), (-PW, PD, 0)])}"/></clipPath>')
        F.add(f'<g clip-path="url(#pageclip)">{"".join(F.shadows)}</g>')
        for _, svg in sorted(F.stage, key=lambda s: -s[0]):
            F.add(svg)
    F.add(dust(t))
    tau = t - T_LAND
    shake = (9 * math.exp(-9 * tau) * math.sin(70 * tau), 12 * math.exp(-9 * tau) * math.sin(55 * tau + 1)) if 0 <= tau < 0.6 else (0, 0)
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', defs(),
                      f'<g transform="translate({shake[0]:.1f} {shake[1]:.1f})"><g filter="url(#grain)">'] + F.o +
                     ["</g>", f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#lamp)"/>',
                      f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#vignette)"/></g>',
                      caption(t), "</svg>"])


if __name__ == "__main__":
    if len(sys.argv) > 1:  # test moments go to their own folder
        test = HERE / "svg1test"
        test.mkdir(exist_ok=True)
        for arg in sys.argv[1:]:
            t = float(arg)
            (test / f"v2_{t:05.2f}.svg").write_text(frame(t))
    else:
        OUT.mkdir(exist_ok=True)
        n = int(round(DUR * FPS))
        for i in range(n):
            (OUT / f"f{i:04d}.svg").write_text(frame(i / FPS))
        print("wrote", n, "frames to", OUT)
