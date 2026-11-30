"""Living Pop-Up Encyclopedia frames, seen from a low, nearly side-on camera.

  popup-01-cover.svg  the closed GPS book standing on the desk (opening shot)
  popup-04.svg        scene 4, 'what if we flip it?'

A small 3D layout. Every planar piece is drawn flat in its own 2D coordinates and
placed with an affine matrix from the camera, so the same pieces can be animated
(rotated about their hinges) later.
"""
import math
import random
from pathlib import Path

W, H = 1920, 1080
HERE = Path(__file__).parent
CAM = {}

INK = "#2a1d14"
CREAM = "#f6eedb"
RED = "#a8321f"
FONT = "Baskerville, 'Big Caslon', 'Hoefler Text', serif"
HEAD = "'Big Caslon', Baskerville, serif"
LX, LY = 0.30, -0.50  # shadow offset per unit height (lamp behind and to the left)


# ---------------------------------------------------------------- camera
def set_cam(az, el):
    a, e = math.radians(az), math.radians(el)
    CAM.update(ca=math.cos(a), sa=math.sin(a), ce=math.cos(e), se=math.sin(e), S=1.0, CX=0.0, CY=0.0)


def lin(v):
    x, y, z = v
    c = CAM
    return (c["S"] * (x * c["ca"] - y * c["sa"]), -c["S"] * ((x * c["sa"] + y * c["ca"]) * c["se"] + z * c["ce"]))


def proj(p):
    l = lin(p)
    return (CAM["CX"] + l[0], CAM["CY"] + l[1])


def fit(points, box):
    CAM.update(S=1.0, CX=0.0, CY=0.0)
    ls = [lin(p) for p in points]
    minx, maxx = min(p[0] for p in ls), max(p[0] for p in ls)
    miny, maxy = min(p[1] for p in ls), max(p[1] for p in ls)
    x0, y0, x1, y1 = box
    S = min((x1 - x0) / (maxx - minx), (y1 - y0) / (maxy - miny))
    CAM["S"] = S
    CAM["CX"] = (x0 + x1) / 2 - S * (minx + maxx) / 2
    CAM["CY"] = (y0 + y1) / 2 - S * (miny + maxy) / 2


def mat(O, U, V):
    pu, pv, po = lin(U), lin(V), proj(O)
    return f"matrix({pu[0]:.5f},{pu[1]:.5f},{pv[0]:.5f},{pv[1]:.5f},{po[0]:.2f},{po[1]:.2f})"


def shad(p, floor=0.0):
    return (p[0] + (p[2] - floor) * LX, p[1] + (p[2] - floor) * LY, floor + 0.3)


def shad_lin(v):
    return (v[0] + v[2] * LX, v[1] + v[2] * LY, 0.0)


def shadow_mat(O, U, V, floor=0.0):
    return mat(shad(O, floor), shad_lin(U), shad_lin(V))


def poly(points3d):
    return " ".join(f"{proj(p)[0]:.1f},{proj(p)[1]:.1f}" for p in points3d)


def flat(x0, y0, art, z=0.5):
    return f'<g transform="{mat((x0, y0, z), (1, 0, 0), (0, -1, 0))}">{art}</g>'


def text(x, y, s, size, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{INK}" {extra}>{s}</text>'


def star4(cx, cy, s):
    k = s * 0.2
    return (f"M{cx:.1f},{cy - s:.1f} Q{cx + k:.1f},{cy - k:.1f} {cx + s:.1f},{cy:.1f} Q{cx + k:.1f},{cy + k:.1f} {cx:.1f},{cy + s:.1f} "
            f"Q{cx - k:.1f},{cy + k:.1f} {cx - s:.1f},{cy:.1f} Q{cx - k:.1f},{cy - k:.1f} {cx:.1f},{cy - s:.1f}Z")


class Frame:
    def __init__(self):
        self.o, self.shadows, self.stage = [], [], []

    def add(self, s):
        self.o.append(s)

    def standing(self, x0, y0, w, h, art, sil, depth=None, ztop=None, shadow_op=0.30, lean=0.0):
        O = (x0, y0, ztop if ztop is not None else h)
        U, V = (1, 0, 0), (0, 0, -1)
        if lean:  # hinged at its base, still lying back partway as it swings up
            O = (x0, y0 + h * math.sin(lean), h * math.cos(lean))
            V = (0, -math.sin(lean), -math.cos(lean))
        self.stage.append((depth if depth is not None else y0, f'<g transform="{mat(O, U, V)}">{art}</g>'))
        if sil:
            self.shadows.append(f'<g transform="{shadow_mat(O, U, V)}"><path d="{sil}" fill="#1c1008" opacity="{shadow_op}" filter="url(#sblur)"/></g>')


def defs():
    return f"""<defs>
<filter id="sblur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
<filter id="bigblur" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="5" result="n"/>
  <feColorMatrix in="n" type="saturate" values="0" result="g"/>
  <feComponentTransfer in="g" result="g2">
    <feFuncR type="linear" slope="0.24" intercept="0.83"/><feFuncG type="linear" slope="0.24" intercept="0.83"/>
    <feFuncB type="linear" slope="0.24" intercept="0.83"/><feFuncA type="linear" slope="0" intercept="1"/>
  </feComponentTransfer>
  <feBlend in="SourceGraphic" in2="g2" mode="multiply"/>
</filter>
<filter id="mottle" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="4" seed="8" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.12  0 0 0 0 0.03  0 0 0 0 0.02  0 0 0 1.5 -0.55"/>
</filter>
<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
  <line x1="0" y1="0" x2="0" y2="5" stroke="{INK}" stroke-width="1.1" opacity="0.45"/></pattern>
<pattern id="hatchH" width="6" height="5" patternUnits="userSpaceOnUse">
  <line x1="0" y1="2.5" x2="6" y2="2.5" stroke="#0b1424" stroke-width="1" opacity="0.55"/></pattern>
<pattern id="bricks" width="16" height="8" patternUnits="userSpaceOnUse">
  <rect width="16" height="8" fill="#9a4a33"/><path d="M0,7.5 H16 M8,0 V4 M0,3.75 H16 M0,4 V7.5 M16,4 V7.5" stroke="#6e2f1f" stroke-width="0.9"/></pattern>
<pattern id="planks" width="900" height="160" patternUnits="userSpaceOnUse">
  <rect width="900" height="160" fill="#3b2416"/>
  <path d="M0,46 C200,36 400,58 600,44 S800,36 900,46" stroke="#4a2e1b" stroke-width="6" fill="none"/>
  <path d="M0,104 C180,112 420,92 640,107 S820,116 900,104" stroke="#2f1c10" stroke-width="5" fill="none"/>
  <line x1="0" y1="157" x2="900" y2="157" stroke="#1d110a" stroke-width="5"/></pattern>
<pattern id="wallpaper" width="140" height="180" patternUnits="userSpaceOnUse">
  <rect width="140" height="180" fill="#1e231e"/>
  <path d="M70,18 C92,48 92,74 70,104 C48,74 48,48 70,18 Z" fill="#262d26"/>
  <path d="M0,108 C22,138 22,164 0,194 M140,108 C118,138 118,164 140,194" stroke="#262d26" stroke-width="10" fill="none"/>
  <circle cx="70" cy="140" r="6" fill="#262d26"/><line x1="0" y1="0" x2="0" y2="180" stroke="#191d19" stroke-width="3"/></pattern>
<linearGradient id="skyg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="440">
  <stop offset="0" stop-color="#14223a"/><stop offset="1" stop-color="#34506e"/></linearGradient>
<linearGradient id="pageL" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="617" y2="0">
  <stop offset="0" stop-color="#efe3c3"/><stop offset="0.82" stop-color="#f2e7cb"/><stop offset="1" stop-color="#c9b78f"/></linearGradient>
<linearGradient id="pageR" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="617" y2="0">
  <stop offset="0" stop-color="#c9b78f"/><stop offset="0.16" stop-color="#f2e7cb"/><stop offset="1" stop-color="#ede0bf"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#f6df98"/><stop offset="0.5" stop-color="#c99a3e"/><stop offset="1" stop-color="#eccb72"/></linearGradient>
<linearGradient id="curl" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#f4ead2"/><stop offset="1" stop-color="#cdbb92"/></linearGradient>
<radialGradient id="metal" cx="0.36" cy="0.32" r="0.75">
  <stop offset="0" stop-color="#fbfaf5"/><stop offset="0.45" stop-color="#b9bec4"/><stop offset="1" stop-color="#5b626b"/></radialGradient>
<radialGradient id="lamp" cx="0.14" cy="0.0" r="0.95">
  <stop offset="0" stop-color="#ffd58a" stop-opacity="0.34"/><stop offset="0.45" stop-color="#ffb860" stop-opacity="0.10"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="vignette" cx="0.5" cy="0.5" r="0.78">
  <stop offset="0.58" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.62"/></radialGradient>
</defs>"""


def environment(F, desk_z, wall_y):
    F.add(f'<g transform="{mat((-6000, wall_y, 7000), (1, 0, 0), (0, 0, -1))}">'
          f'<rect width="12000" height="{7000 - desk_z}" fill="url(#wallpaper)"/></g>')
    F.add(f'<g transform="{mat((-6000, wall_y, desk_z), (1, 0, 0), (0, -1, 0))}">'
          f'<rect width="12000" height="{wall_y + 5000}" fill="url(#planks)"/>'
          f'<rect width="12000" height="60" fill="#000" opacity="0.45"/></g>')


def finish(F, name):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           defs(), '<g filter="url(#grain)">'] + F.o + ["</g>",
           f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>',
           f'<rect width="{W}" height="{H}" fill="url(#vignette)"/>', "</svg>"]
    out = HERE / name
    out.write_text("\n".join(svg))
    print("wrote", out, "scale", round(CAM["S"], 3))


# ================================================================ frame 1: the cover
def cover_frame():
    set_cam(26, 13)
    BX0, BX1, BY0, BY1, BH = -330, 330, 380, 470, 860  # a fat encyclopedia, standing up
    fit([(BX0, BY0, 0), (BX1, BY0, 0), (BX0, BY1, 0), (BX0, BY0, BH), (BX1, BY0, BH), (BX0, BY1, BH), (BX1, BY1, BH)],
        (360, 110, 1560, 960))
    F = Frame()
    environment(F, 0, 1400)

    # magnifying glass lying on the desk
    F.add(f'<polygon points="{poly([(480, 120, 0), (900, 120, 0), (900, 420, 0), (480, 420, 0)])}" fill="#000" opacity="0.5" filter="url(#sblur)"/>')
    for (x0, x1, y0, y1, z0, z1, col, band) in [(490, 880, 140, 400, 0, 74, "#23402f", "#c99a3e"), (520, 850, 165, 385, 74, 128, "#1f2c4a", "#c99a3e")]:
        F.add(f'<polygon points="{poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)])}" fill="#e2d4b0"/>')
        for zz in range(z0 + 6, z1 - 3, 4):
            F.add(f'<polyline points="{poly([(x0, y0 + 4, zz), (x0, y1 - 4, zz)])}" stroke="#b7a37c" stroke-width="0.8" fill="none"/>')
        F.add(f'<polygon points="{poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])}" fill="{col}"/>')
        for bx in (x0 + 40, x0 + 52, x1 - 52, x1 - 40):
            F.add(f'<polyline points="{poly([(bx, y0 - 0.5, z0 + 6), (bx, y0 - 0.5, z1 - 6)])}" stroke="{band}" stroke-width="2.2" fill="none"/>')
        F.add(f'<polygon points="{poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])}" fill="{col}" opacity="0.92"/>')

    # cast shadow and contact shadow
    O, U, V = (BX0, BY1, BH), (1, 0, 0), (0, 0, -1)
    F.add(f'<g transform="{shadow_mat(O, U, V)}"><rect width="{BX1 - BX0}" height="{BH}" fill="#0c0604" opacity="0.45" filter="url(#bigblur)"/></g>')
    F.add(f'<polygon points="{poly([(BX0 - 10, BY0 - 14, 0), (BX1 + 14, BY0 - 14, 0), (BX1 + 14, BY1, 0), (BX0 - 10, BY1, 0)])}" fill="#000" opacity="0.5" filter="url(#sblur)"/>')

    # spine (left face)
    sp = [f'<rect width="{BY1 - BY0}" height="{BH}" fill="#4a1410"/>',
          f'<rect width="{BY1 - BY0}" height="{BH}" filter="url(#mottle)"/>']
    for yb in (110, 230, 600, 720):
        sp.append(f'<rect x="0" y="{yb}" width="{BY1 - BY0}" height="16" fill="#6a2219"/><rect x="0" y="{yb}" width="{BY1 - BY0}" height="4" fill="#8a3a2c"/>'
                  f'<rect x="0" y="{yb + 13}" width="{BY1 - BY0}" height="3" fill="#2a0806"/>')
    sp.append(f'<rect x="8" y="270" width="{BY1 - BY0 - 16}" height="300" fill="none" stroke="url(#gold)" stroke-width="2"/>')
    sp.append(f'<text x="{(BY1 - BY0) / 2}" y="440" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2" fill="url(#gold)">GPS</text>')
    sp.append(f'<text x="{(BY1 - BY0) / 2}" y="680" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="22" fill="url(#gold)">G</text>')
    F.add(f'<g transform="{mat((BX0, BY1, BH), (0, -1, 0), (0, 0, -1))}">{"".join(sp)}</g>')

    # top: cover boards and the page block
    tp = [f'<rect width="{BX1 - BX0}" height="{BY1 - BY0}" fill="#3e110d"/>',
          f'<rect x="4" y="9" width="{BX1 - BX0 - 14}" height="{BY1 - BY0 - 18}" fill="#e6d8b6"/>']
    for k in range(13, BY1 - BY0 - 9, 4):
        tp.append(f'<line x1="4" y1="{k}" x2="{BX1 - BX0 - 10}" y2="{k}" stroke="#bda97f" stroke-width="0.9"/>')
    F.add(f'<g transform="{mat((BX0, BY1, BH), (1, 0, 0), (0, -1, 0))}">{"".join(tp)}</g>')

    # a tiny paper Sputnik peeking out of the top of the pages
    sk = [f'<clipPath id="peek"><rect x="-60" y="-90" width="240" height="126"/></clipPath><g clip-path="url(#peek)">']
    for (x2, y2) in ((120, -40), (138, -6), (104, -66)):
        sk.append(f'<line x1="40" y1="20" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/>'
                  f'<line x1="40" y1="20" x2="{x2}" y2="{y2}" stroke="#e4e7ea" stroke-width="2" stroke-linecap="round"/>')
    sk.append(f'<circle cx="34" cy="34" r="30" fill="url(#metal)" stroke="{INK}" stroke-width="2"/></g>')
    sk.append(f'<path d="M-10,4 A36,36 0 0 1 4,-22 M-26,2 A54,54 0 0 1 -8,-36" stroke="#d9503c" stroke-width="4" fill="none" stroke-linecap="round"/>')
    F.add(f'<g transform="{mat((140, 425, BH + 36), (1, 0, 0), (0, 0, -1))}">{"".join(sk)}</g>')

    # front cover
    w, h = BX1 - BX0, BH
    cv = [f'<rect width="{w}" height="{h}" fill="#5c1a15"/>', f'<rect width="{w}" height="{h}" filter="url(#mottle)"/>',
          f'<rect x="0" y="0" width="14" height="{h}" fill="#3e110d" opacity="0.6"/>',
          f'<rect x="34" y="34" width="{w - 68}" height="{h - 68}" fill="none" stroke="url(#gold)" stroke-width="4"/>',
          f'<rect x="46" y="46" width="{w - 92}" height="{h - 92}" fill="none" stroke="url(#gold)" stroke-width="1.6"/>']
    for cx, cy, sx, sy in [(46, 46, 1, 1), (w - 46, 46, -1, 1), (46, h - 46, 1, -1), (w - 46, h - 46, -1, -1)]:
        cv.append(f'<g transform="translate({cx},{cy}) scale({sx},{sy})"><path d="M0,0 L46,0 C30,8 18,18 12,30 C8,18 6,10 0,0 Z M0,0 L0,46 C8,30 18,18 30,12 C18,8 10,6 0,0 Z" fill="url(#gold)"/>'
                  f'<circle cx="22" cy="22" r="5" fill="url(#gold)"/></g>')
    # emblem: globe with an orbit and a satellite
    gx, gy, gr = w / 2, 268, 104
    cv.append(f'<g fill="none" stroke="url(#gold)">'
              f'<circle cx="{gx}" cy="{gy}" r="{gr}" stroke-width="4"/>'
              f'<ellipse cx="{gx}" cy="{gy}" rx="{gr * 0.45}" ry="{gr}" stroke-width="2"/><ellipse cx="{gx}" cy="{gy}" rx="{gr * 0.8}" ry="{gr}" stroke-width="2"/>'
              f'<line x1="{gx}" y1="{gy - gr}" x2="{gx}" y2="{gy + gr}" stroke-width="2"/>'
              f'<line x1="{gx - gr}" y1="{gy}" x2="{gx + gr}" y2="{gy}" stroke-width="2"/>'
              f'<path d="M{gx - gr * 0.92},{gy - 40} H{gx + gr * 0.92} M{gx - gr * 0.92},{gy + 40} H{gx + gr * 0.92}" stroke-width="1.6"/>'
              f'<ellipse cx="{gx}" cy="{gy}" rx="{gr * 1.55}" ry="{gr * 0.42}" stroke-width="3" transform="rotate(-16 {gx} {gy})"/></g>')
    sx, sy = gx + gr * 1.45, gy - 52
    cv.append(f'<g transform="translate({sx:.0f},{sy:.0f}) rotate(-16)" fill="url(#gold)">'
              f'<rect x="-9" y="-9" width="18" height="18"/><rect x="-44" y="-6" width="30" height="12"/><rect x="14" y="-6" width="30" height="12"/>'
              f'<rect x="-16" y="-1.5" width="32" height="3"/></g>')
    cv.append(f'<line x1="110" y1="418" x2="{w - 110}" y2="418" stroke="url(#gold)" stroke-width="2"/>')
    for dy, col in ((3, "#260705"), (0, "url(#gold)")):
        cv.append(f'<text x="{w / 2}" y="{580 + dy}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="178" letter-spacing="22" fill="{col}">GPS</text>')
    cv.append(f'<line x1="110" y1="612" x2="{w - 110}" y2="612" stroke="url(#gold)" stroke-width="2"/>')
    cv.append(f'<text x="{w / 2}" y="660" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="21" letter-spacing="3" fill="url(#gold)">THE GLOBAL POSITIONING SYSTEM</text>')
    cv.append(f'<text x="{w / 2}" y="712" text-anchor="middle" font-family="{FONT}" font-style="italic" font-size="31" fill="url(#gold)">An Illustrated Encyclopedia</text>')
    cv.append(f'<text x="{w / 2}" y="790" text-anchor="middle" font-family="{HEAD}" font-size="21" letter-spacing="8" fill="url(#gold)">VOLUME G</text>')
    cv.append(f'<rect width="{w}" height="{h}" fill="none" stroke="#2a0806" stroke-width="3"/>')
    F.add(f'<g transform="{mat((BX0, BY0, BH), (1, 0, 0), (0, 0, -1))}">{"".join(cv)}</g>')
    finish(F, "popup-01-cover.svg")


# ================================================================ frame 4: the flip
def flip_frame():
    set_cam(8, 15)
    DZ, PZ = -44, -34  # desk level, bottom of the page blocks
    fit([(-652, -22, DZ), (652, -22, DZ), (-652, 842, PZ), (652, 842, PZ),
         (-520, 740, 440), (520, 740, 440), (0, 740, 425), (-220, 560, 440)],
        (50, 70, 1870, 1050))
    F = Frame()
    random.seed(3)
    environment(F, DZ, 1500)

    # cover and page blocks
    F.add(f'<g transform="{shadow_mat((-652, 842, 0), (1, 0, 0), (0, 0, -1), floor=DZ)}">'
          f'<rect width="1304" height="300" fill="#0c0604" opacity="0.0"/></g>')
    F.add(f'<polygon points="{poly([(-670, -40, DZ), (670, -40, DZ), (670, 860, DZ), (-670, 860, DZ)])}" fill="#000" opacity="0.45" filter="url(#sblur)"/>')
    F.add(f'<polygon points="{poly([(-652, -22, PZ), (652, -22, PZ), (652, 842, PZ), (-652, 842, PZ)])}" fill="#5c1d17"/>')
    F.add(f'<polygon points="{poly([(-652, -22, PZ), (652, -22, PZ), (652, -22, DZ), (-652, -22, DZ)])}" fill="#3a110d"/>')
    F.add(f'<polygon points="{poly([(-652, -22, PZ), (-652, 842, PZ), (-652, 842, DZ), (-652, -22, DZ)])}" fill="#46150f"/>')
    F.add(f'<polyline points="{poly([(-640, -12, PZ + 0.5), (640, -12, PZ + 0.5)])}" stroke="#c49a45" stroke-width="2" fill="none" opacity="0.8"/>')
    for side in (-1, 1):
        xo, xi = 620 * side, 3 * side
        F.add(f'<polygon points="{poly([(xi, 0, 0), (xo, 0, 0), (xo, 0, PZ), (xi, 0, PZ)])}" fill="#e3d5b3"/>')
        for zz in range(-3, PZ, -3):
            F.add(f'<polyline points="{poly([(xi, 0, zz), (xo, 0, zz)])}" stroke="#b9a882" stroke-width="0.8" fill="none"/>')
    F.add(f'<polygon points="{poly([(-620, 0, 0), (-620, 820, 0), (-620, 820, PZ), (-620, 0, PZ)])}" fill="#d9caa6"/>')
    for zz in range(-3, PZ, -3):
        F.add(f'<polyline points="{poly([(-620, 0, zz), (-620, 820, zz)])}" stroke="#ad9b74" stroke-width="0.8" fill="none"/>')
    F.add(flat(-620, 820, '<rect width="617" height="820" fill="url(#pageL)"/>', z=0))
    F.add(flat(3, 820, '<rect width="617" height="820" fill="url(#pageR)"/>', z=0))
    fox = "".join(f'<circle cx="{random.uniform(20, 1220):.0f}" cy="{random.uniform(20, 800):.0f}" r="{random.uniform(3, 14):.1f}" fill="#b08a4e" opacity="{random.uniform(0.05, 0.13):.2f}"/>' for _ in range(28))
    F.add(flat(-620, 820, fox, z=0.2))
    for x0 in (-620, 3):
        F.add(flat(x0, 820, f'<rect x="22" y="22" width="573" height="776" fill="none" stroke="{INK}" stroke-width="1.6" opacity="0.6"/>', z=0.3))
    F.add(f'<polyline points="{poly([(0, 0, 0), (0, 820, 0)])}" stroke="#7d6845" stroke-width="2" fill="none" opacity="0.7"/>')

    # printed entries (seen at a glancing angle from down here)
    left = [text(0, 38, f'<tspan font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2">SPUTNIK,</tspan><tspan font-style="italic" font-size="28"> listening to.</tspan>', 40),
            f'<line x1="0" y1="52" x2="560" y2="52" stroke="{INK}" stroke-width="1.4"/>']
    for i, line in enumerate(["On 4 October 1957, two physicists at the Johns Hopkins",
                              "Applied Physics Laboratory, William Guier and George",
                              "Weiffenbach, tuned in to Sputnik’s beep out of curiosity.",
                              "Its pitch slid as it passed (the Doppler effect), and from",
                              "that slide alone they worked out the satellite’s orbit."]):
        left.append(text(0, 84 + i * 27, line, 20.5))
    F.add(flat(-598, 230, "".join(left)))
    right = [text(0, 38, f'<tspan font-family="{HEAD}" font-weight="bold" font-size="40" letter-spacing="2">TRANSIT,</tspan><tspan font-style="italic" font-size="28"> n.</tspan>', 40),
             f'<line x1="0" y1="52" x2="560" y2="52" stroke="{INK}" stroke-width="1.4"/>']
    for i, line in enumerate(["The same sums, run backwards. If a satellite’s orbit is",
                              "known, its beep can tell a ship or submarine where it",
                              "is. First in orbit 1960; guiding the U.S. Navy by 1964.",
                              "The grandfather of GPS."]):
        right.append(text(0, 84 + i * 27, line, 20.5))
    F.add(flat(30, 230, "".join(right)))

    # ------------------------------------------------ stage pieces
    bd_w, bd_h = 1040, 440
    bd_shape = f"M0,{bd_h} L0,112 C180,48 340,22 {bd_w / 2},20 C{bd_w - 340},22 {bd_w - 180},48 {bd_w},112 L{bd_w},{bd_h} Z"
    bd = [f'<path d="{bd_shape}" fill="{CREAM}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round"/>',
          f'<clipPath id="bdclip"><path d="{bd_shape}"/></clipPath><g clip-path="url(#bdclip)">',
          f'<rect width="{bd_w}" height="{bd_h}" fill="url(#skyg)"/>',
          f'<rect width="{bd_w}" height="{bd_h}" fill="url(#hatchH)" opacity="0.5"/>',
          f'<ellipse cx="580" cy="210" rx="540" ry="60" fill="#e9e2cf" opacity="0.10" transform="rotate(-12 580 210)" filter="url(#soft)"/>']
    rs = random.Random(11)
    for _ in range(85):
        x, y = rs.uniform(15, bd_w - 15), rs.uniform(40, bd_h - 10)
        if 320 < x < 720 and y < 110:
            continue
        s = rs.choice([2.5, 3, 3.5, 4, 5, 7, 9])
        bd.append(f'<path d="{star4(x, y, s)}" fill="#f5ecd2" opacity="{rs.uniform(0.55, 1):.2f}"/>')
    bd.append('<polyline points="120,300 175,262 240,280 300,236 352,250" stroke="#f5ecd2" stroke-width="1" fill="none" opacity="0.35" stroke-dasharray="3 4"/>')
    bd.append('<polyline points="800,170 860,205 920,190 970,240" stroke="#f5ecd2" stroke-width="1" fill="none" opacity="0.35" stroke-dasharray="3 4"/>')
    bd.append("</g>")
    bd.append(f'<path d="{bd_shape}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    c = bd_w / 2
    bd.append(f'<path d="M{c - 175},52 L{c + 175},52 L{c + 175},96 L{c - 175},96 Z" fill="#efe2c2" stroke="{INK}" stroke-width="1.6"/>'
              f'<path d="M{c - 175},62 L{c - 215},62 L{c - 201},81 L{c - 215},100 L{c - 160},100 L{c - 160},96 L{c - 175},96 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
              f'<path d="M{c + 175},62 L{c + 215},62 L{c + 201},81 L{c + 215},100 L{c + 160},100 L{c + 160},96 L{c + 175},96 Z" fill="#d8c79f" stroke="{INK}" stroke-width="1.4"/>'
              f'<text x="{c}" y="83" text-anchor="middle" font-family="{HEAD}" font-size="26" font-weight="bold" letter-spacing="4" fill="{INK}">FIG. 3 — THE FLIP</text>')
    F.standing(-bd_w / 2, 740, bd_w, bd_h, "".join(bd), bd_shape, shadow_op=0.32)

    # tab holding Sputnik out from the sky, then Sputnik
    F.stage.append((660, f'<g transform="{mat((-9, 740, 300), (1, 0, 0), (0, -1, 0))}"><rect width="18" height="165" fill="#2b4262" stroke="#101a2a" stroke-width="1.2"/></g>'))
    sp = []
    for (x1, y1, x2, y2) in [(98, 54, 206, 20), (108, 66, 209, 54), (106, 82, 205, 100), (96, 94, 197, 132)]:
        sp.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
                  f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#d9dde2" stroke-width="1.2" stroke-linecap="round"/>')
    sp.append(f'<circle cx="75" cy="70" r="37" fill="url(#metal)" stroke="{INK}" stroke-width="2"/>')
    sp.append('<clipPath id="spclip"><circle cx="75" cy="70" r="37"/></clipPath>'
              '<g clip-path="url(#spclip)"><path d="M75,20 A50,50 0 0 1 75,120 A37,37 0 0 0 75,20 Z" fill="url(#hatch)"/></g>')
    sp.append(f'<path d="M39,74 Q75,90 111,74" stroke="{INK}" stroke-width="1.3" fill="none"/>')
    for r in (52, 66, 80):
        a0, a1 = math.radians(145), math.radians(215)
        p0 = (75 + r * math.cos(a0), 70 - r * math.sin(a0))
        p1 = (75 + r * math.cos(a1), 70 - r * math.sin(a1))
        sp.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 0 0 {p1[0]:.1f},{p1[1]:.1f}" stroke="{RED}" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    sp.append(f'<text x="-52" y="134" font-family="{FONT}" font-style="italic" font-size="22" fill="#f3d9c9" transform="rotate(16 -52 134)">beep</text>')
    F.standing(-75, 575, 210, 140, "".join(sp), "M38,70 A37,37 0 1 0 112,70 A37,37 0 1 0 38,70 Z", ztop=368)

    # left half: land, the lab, the physicists
    far_l = "M0,125 L0,58 C90,34 190,26 290,46 C380,64 460,38 570,50 L570,125 Z"
    art = (f'<path d="{far_l}" fill="#869c74" stroke="{INK}" stroke-width="1.5"/>'
           f'<clipPath id="flc"><path d="{far_l}"/></clipPath><rect width="570" height="125" fill="url(#hatch)" opacity="0.5" clip-path="url(#flc)"/>')
    for tx in (40, 110, 400, 470, 530):
        art += f'<line x1="{tx}" y1="60" x2="{tx}" y2="44" stroke="{INK}" stroke-width="1.6"/><circle cx="{tx}" cy="38" r="10" fill="#5f7b52" stroke="{INK}" stroke-width="1.3"/>'
    F.standing(-600, 620, 570, 125, art, far_l)

    lab = [f'<path d="M168,110 L176,12 L184,12 L192,110 Z" fill="none" stroke="{INK}" stroke-width="2.4"/>']
    for k in range(6):
        y0 = 20 + k * 15
        lab.append(f'<path d="M{176 - k * 1.2:.1f},{y0} L{184 + k * 1.2:.1f},{y0 + 15}" stroke="{INK}" stroke-width="1.3"/>')
    lab.append(f'<line x1="146" y1="10" x2="214" y2="10" stroke="{INK}" stroke-width="3"/>')
    for xx in (146, 214):
        lab.append(f'<circle cx="{xx}" cy="10" r="3.5" fill="#e8d9b0" stroke="{INK}" stroke-width="1.2"/>')
    lab.append(f'<path d="M180,12 Q120,50 30,104" stroke="{INK}" stroke-width="1" fill="none" opacity="0.8"/>')
    lab.append(f'<rect x="14" y="100" width="222" height="12" fill="#5a2e22" stroke="{INK}" stroke-width="1.5"/>')
    lab.append(f'<rect x="20" y="112" width="210" height="103" fill="url(#bricks)" stroke="{INK}" stroke-width="1.8"/>')
    for row in range(2):
        for col in range(5):
            wx, wy = 32 + col * 40, 140 + row * 36
            if row == 1 and col == 2:
                continue
            lab.append(f'<rect x="{wx}" y="{wy}" width="24" height="24" fill="#f3c768" stroke="{INK}" stroke-width="1.4"/>'
                       f'<path d="M{wx + 12},{wy} V{wy + 24} M{wx},{wy + 12} H{wx + 24}" stroke="{INK}" stroke-width="1"/>')
    lab.append(f'<rect x="112" y="178" width="26" height="37" fill="#4a2a1a" stroke="{INK}" stroke-width="1.4"/>')
    lab.append(f'<rect x="40" y="116" width="170" height="20" fill="{CREAM}" stroke="{INK}" stroke-width="1.2"/>'
               f'<text x="125" y="131" text-anchor="middle" font-family="{HEAD}" font-size="12.5" font-weight="bold" letter-spacing="1.2" fill="{INK}">APPLIED PHYSICS LAB.</text>')
    F.standing(-575, 500, 250, 215, "".join(lab), "M20,112 H230 V215 H20 Z M168,110 L176,12 L184,12 L192,110 Z")

    near_l = "M0,42 L0,16 C120,6 260,10 360,16 C440,20 500,12 560,16 L560,42 Z"
    rr = random.Random(5)
    art = f'<path d="{near_l}" fill="#9cae6c" stroke="{INK}" stroke-width="1.5"/>'
    art += "".join(f'<path d="M{gx},{rr.uniform(24, 36):.0f} l2,-7 l2,7" stroke="#55693b" stroke-width="1.2" fill="none"/>' for gx in range(12, 550, 13))
    F.standing(-600, 400, 560, 42, art, near_l)

    def person(cx, coat, pose, glasses=False, bald=False):
        p = f'<path d="M{cx - 13},44 L{cx + 13},44 L{cx + 16},86 L{cx - 16},86 Z" fill="{coat}" stroke="{INK}" stroke-width="1.4"/>'
        p += f'<path d="M{cx - 5},44 L{cx},58 L{cx + 5},44 Z" fill="{CREAM}" stroke="{INK}" stroke-width="0.8"/>'
        p += f'<path d="M{cx - 8},86 V108 M{cx + 8},86 V108" stroke="#2b2723" stroke-width="6" stroke-linecap="round"/>'
        p += f'<circle cx="{cx}" cy="32" r="10.5" fill="#e8c6a0" stroke="{INK}" stroke-width="1.4"/>'
        if bald:
            p += f'<path d="M{cx - 10},30 Q{cx - 9},38 {cx - 6},40 M{cx + 10},30 Q{cx + 9},38 {cx + 6},40" stroke="#9a948c" stroke-width="3" fill="none"/>'
        else:
            p += f'<path d="M{cx - 10.5},30 Q{cx},14 {cx + 10.5},30 Q{cx},22 {cx - 10.5},30 Z" fill="#4a3424"/>'
        if glasses:
            p += f'<circle cx="{cx - 4}" cy="33" r="3.4" fill="none" stroke="{INK}" stroke-width="1.2"/><circle cx="{cx + 4.5}" cy="33" r="3.4" fill="none" stroke="{INK}" stroke-width="1.2"/>'
        if pose == "phones":
            p += f'<path d="M{cx - 11},29 Q{cx},13 {cx + 11},29" stroke="{INK}" stroke-width="2.6" fill="none"/>'
            p += f'<rect x="{cx - 14}" y="27" width="6" height="11" rx="2" fill="#222"/><rect x="{cx + 8}" y="27" width="6" height="11" rx="2" fill="#222"/>'
        if pose in ("point", "idea"):
            tip = (cx + 24, 8) if pose == "point" else (cx + 20, 6)
            p += f'<path d="M{cx + 11},50 L{tip[0]},{tip[1] + 12}" stroke="{coat}" stroke-width="7" stroke-linecap="round"/>'
            p += f'<circle cx="{tip[0]}" cy="{tip[1] + 12}" r="4" fill="#e8c6a0" stroke="{INK}" stroke-width="1"/>'
            p += f'<line x1="{tip[0]}" y1="{tip[1] + 9}" x2="{tip[0] + 1}" y2="{tip[1]}" stroke="#e8c6a0" stroke-width="2.6" stroke-linecap="round"/>'
        else:
            p += f'<path d="M{cx - 11},50 L{cx - 4},68" stroke="{coat}" stroke-width="7" stroke-linecap="round"/>'
        return p

    ph = [f'<rect x="52" y="66" width="50" height="5" fill="#6b4a2c" stroke="{INK}" stroke-width="1"/>'
          f'<path d="M58,71 V108 M96,71 V108" stroke="{INK}" stroke-width="2"/>'
          f'<rect x="56" y="46" width="42" height="20" fill="#3a2f25" stroke="{INK}" stroke-width="1.3"/>'
          f'<circle cx="67" cy="56" r="5" fill="{CREAM}" stroke="{INK}"/><circle cx="86" cy="56" r="5" fill="{CREAM}" stroke="{INK}"/>'
          f'<line x1="86" y1="56" x2="89" y2="52" stroke="{RED}" stroke-width="1.4"/>',
          person(30, "#3e4b5e", "phones"), person(124, "#5b4634", "phones", glasses=True)]
    ph.append(f'<path d="M{30 + 11},50 L{30 + 26},22" stroke="#3e4b5e" stroke-width="7" stroke-linecap="round"/><circle cx="56" cy="20" r="4" fill="#e8c6a0" stroke="{INK}"/>')
    F.standing(-335, 350, 150, 110, "".join(ph), "M14,22 H140 V110 H14 Z", shadow_op=0.25)

    # McClure and his speech bubble, standing at the front of the page
    mc = person(55, "#3a3940", "idea", glasses=True, bald=True)
    mc += f'<path d="M{55 - 2},46 L{55},62 L{55 + 2},46 Z" fill="{RED}"/>'
    mc += f'<rect x="8" y="114" width="94" height="22" fill="{CREAM}" stroke="{INK}" stroke-width="1.3"/>'
    mc += f'<text x="55" y="130" text-anchor="middle" font-family="{HEAD}" font-size="13" font-weight="bold" letter-spacing="1" fill="{INK}">F. McCLURE</text>'
    F.standing(-150, 262, 110, 136, mc, "M30,20 H82 V136 H30 Z", shadow_op=0.25)

    bub = (f'<path d="M34,4 H286 Q300,4 300,30 V70 Q300,96 286,96 H96 L-4,138 L52,96 H34 Q4,96 4,70 V30 Q4,4 34,4 Z" '
           f'fill="{CREAM}" stroke="{CREAM}" stroke-width="9" stroke-linejoin="round"/>'
           f'<path d="M34,4 H286 Q300,4 300,30 V70 Q300,96 286,96 H96 L-4,138 L52,96 H34 Q4,96 4,70 V30 Q4,4 34,4 Z" '
           f'fill="#fbf5e6" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
           f'<text x="152" y="47" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">“What if we</text>'
           f'<text x="152" y="84" text-anchor="middle" font-family="{HEAD}" font-style="italic" font-weight="bold" font-size="34" fill="{RED}">flip it?”</text>')
    F.standing(-110, 246, 304, 140, bub, "M4,4 H300 V96 H4 Z", ztop=300, shadow_op=0.22)

    # right half: the sea and the submarine
    def waves_path(w, h, crest, n, seed):
        rnd = random.Random(seed)
        d = f"M0,{h} L0,{crest + 8} "
        step = w / n
        for k in range(n):
            x0 = k * step
            top = crest - rnd.uniform(4, 14)
            d += f"C{x0 + step * 0.25:.1f},{top:.1f} {x0 + step * 0.55:.1f},{top - 6:.1f} {x0 + step * 0.72:.1f},{crest - 2:.1f} "
            d += f"Q{x0 + step * 0.86:.1f},{crest + 10:.1f} {x0 + step:.1f},{crest + 8:.1f} "
        return d + f"L{w},{h} Z"

    def wave_art(d, w, crest, col, seed):
        a = f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="1.5"/><clipPath id="wc{seed}"><path d="{d}"/></clipPath><g clip-path="url(#wc{seed})">'
        for k in range(5):
            yy = crest + 12 + k * 11
            a += f'<path d="M0,{yy} ' + " ".join(f"Q{x + 20},{yy - 5} {x + 40},{yy}" for x in range(0, int(w), 40)) + '" stroke="#e8f0f2" stroke-width="1" fill="none" opacity="0.35"/>'
        a += "</g>"
        for k in range(8):
            fx = (k + 0.62) * w / 8
            a += f'<path d="M{fx - 8:.0f},{crest - 6} q6,-8 14,-2" stroke="{CREAM}" stroke-width="2" fill="none" opacity="0.8"/>'
        return a

    d = waves_path(570, 95, 36, 8, 1)
    F.standing(30, 620, 570, 95, wave_art(d, 570, 36, "#4d7d9a", 1), d)
    hull = "M10,78 C10,60 60,52 140,52 L240,54 C275,56 288,66 288,76 C288,86 270,92 240,92 L60,92 C25,92 10,88 10,78 Z"
    sail = "M118,53 L125,20 L168,20 L176,53 Z"
    sub = (f'<line x1="150" y1="20" x2="150" y2="0" stroke="{INK}" stroke-width="3"/><path d="M150,0 h12 v5 h-12z" fill="{INK}"/>'
           f'<path d="{hull}" fill="#4b5668" stroke="{INK}" stroke-width="1.8"/>'
           f'<clipPath id="hullc"><path d="{hull}"/></clipPath><rect x="0" y="74" width="300" height="20" fill="url(#hatch)" clip-path="url(#hullc)"/>'
           f'<path d="M40,60 Q140,54 250,58" stroke="#a9b4c4" stroke-width="2" fill="none"/>'
           f'<path d="{sail}" fill="#56627a" stroke="{INK}" stroke-width="1.8"/>'
           f'<rect x="106" y="34" width="82" height="5" fill="#56627a" stroke="{INK}" stroke-width="1.2"/>')
    F.standing(250, 520, 300, 100, sub, hull + " " + sail, ztop=112)
    d = waves_path(560, 58, 16, 8, 2)
    F.standing(40, 460, 560, 58, wave_art(d, 560, 16, "#3f6f8d", 2), d)
    d = waves_path(560, 50, 14, 8, 3)
    lean = math.radians(48)
    F.standing(40, 385, 560, 50, wave_art(d, 560, 14, "#5a8cab", 3), d, lean=lean, depth=365)
    for xe in (40 + 560 + 14, 40 - 14):
        arc = [proj((xe, 385 + 50 * math.sin(a), 50 * math.cos(a))) for a in (math.radians(88), math.radians(70), math.radians(53))]
        (ax, ay), (bx, by), (cx_, cy_) = arc
        ux, uy = cx_ - bx, cy_ - by
        n = math.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        h1 = (cx_ - 10 * ux - 7 * uy, cy_ - 10 * uy + 7 * ux)
        h2 = (cx_ - 10 * ux + 7 * uy, cy_ - 10 * uy - 7 * ux)
        F.stage.append((360, f'<path d="M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx_:.1f},{cy_:.1f}" stroke="{CREAM}" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-dasharray="5 4"/>'
                             f'<path d="M{h1[0]:.1f},{h1[1]:.1f} L{cx_:.1f},{cy_:.1f} L{h2[0]:.1f},{h2[1]:.1f}" stroke="{CREAM}" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))

    # shadows onto the pages, then the pieces back to front
    F.add(f'<clipPath id="pageclip"><polygon points="{poly([(-620, 0, 0), (620, 0, 0), (620, 820, 0), (-620, 820, 0)])}"/></clipPath>')
    F.add(f'<g clip-path="url(#pageclip)">{"".join(F.shadows)}</g>')
    for _, svg in sorted(F.stage, key=lambda t: -t[0]):
        F.add(svg)

    # paper-strip arches
    def bez(p0, p1, p2, p3, t):
        return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c_ + t ** 3 * d_ for a, b, c_, d_ in zip(p0, p1, p2, p3))

    def arch(pid, p0, p1, p2, p3, label):
        pts2 = [proj(bez(p0, p1, p2, p3, i / 48)) for i in range(49)]
        dd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts2)
        (xa, ya), (xb, yb) = pts2[-3], pts2[-1]
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        tip = (xb + ux * 24, yb + uy * 24)
        b1, b2 = (xb - uy * 24, yb + ux * 24), (xb + uy * 24, yb - ux * 24)
        return (f'<path d="{dd}" stroke="#1c1008" stroke-width="32" fill="none" opacity="0.16" transform="translate(12,18)" filter="url(#sblur)"/>'
                f'<path id="{pid}" d="{dd}" stroke="{INK}" stroke-width="34" fill="none"/>'
                f'<path d="{dd}" stroke="#f1e5c4" stroke-width="30" fill="none"/>'
                f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {b1[0]:.1f},{b1[1]:.1f} {b2[0]:.1f},{b2[1]:.1f}" fill="#f1e5c4" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
                f'<text font-family="{HEAD}" font-weight="bold" font-size="19" letter-spacing="2.5" fill="{RED}" dy="7">'
                f'<textPath href="#{pid}" xlink:href="#{pid}" startOffset="50%" text-anchor="middle">{label}</textPath></text>')

    F.add(arch("archL", (-395, 500, 205), (-370, 520, 330), (-215, 575, 390), (-50, 575, 305), "WHERE IS IT?"))
    F.add(arch("archR", (44, 575, 285), (175, 560, 372), (390, 525, 290), (396, 520, 122), "WHERE AM I?"))

    # the next page's corner, already curling up
    A, B, Cn = (620, 95, 0), (525, 0, 0), (620, 0, 0)
    k = [B[i] - A[i] for i in range(3)]
    kl = math.sqrt(sum(t * t for t in k))
    k = [t / kl for t in k]
    v = [Cn[i] - A[i] for i in range(3)]
    th = math.radians(48)
    kv = sum(k[i] * v[i] for i in range(3))
    kxv = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
    rot = [v[i] * math.cos(th) + kxv[i] * math.sin(th) + k[i] * kv * (1 - math.cos(th)) for i in range(3)]
    if rot[2] < 0:
        kxv = tuple(-t for t in kxv)
        rot = [v[i] * math.cos(th) + kxv[i] * math.sin(th) + k[i] * kv * (1 - math.cos(th)) for i in range(3)]
    Cl = tuple(A[i] + rot[i] for i in range(3))
    F.add(f'<polygon points="{poly([A, B, (Cl[0] + Cl[2] * LX, Cl[1] + Cl[2] * LY, 0.4)])}" fill="#1c1008" opacity="0.22" filter="url(#sblur)"/>')
    F.add(f'<polygon points="{poly([A, B, Cl])}" fill="url(#curl)" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>')

    # silk ribbon bookmark
    rp = [proj(p) for p in [(-8, 40, 0.6), (-8, 0, 0.6), (-9, 0, PZ), (-11, -22, PZ), (-12, -22, DZ), (-45, -100, DZ), (-110, -170, DZ)]]
    F.add('<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in rp[:5]) + f' Q{rp[5][0]:.1f},{rp[5][1]:.1f} {rp[6][0]:.1f},{rp[6][1]:.1f}" stroke="#7e1a15" stroke-width="20" fill="none" stroke-linejoin="round"/>')
    finish(F, "popup-04.svg")


if __name__ == "__main__":
    cover_frame()
    flip_frame()
