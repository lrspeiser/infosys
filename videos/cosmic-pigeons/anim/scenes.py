"""THE NOISE: the six pop-up spreads.

Each spread is a paper world, not a card: a painted backdrop page, an encyclopedia entry on the floor
page, and shaped paper pieces (the horn antenna, hills, pigeons, people, machines) standing at several
depths, hung on wires and moved by visible tabs, struts, pivots, sliders and lazy tongs.

  1 Holmdel, 1964: the horn rises on Crawford Hill and hisses; a chart recorder scribbles noise.
  2 Penzias and Wilson pop up; the horn swings across the sky and pins the same hiss everywhere.
  3 A door in the horn opens on two pigeons; they fly off on wires, a broom sweeps; the hiss stays.
  4 Princeton's physicists wait at a chalkboard; the horn's wave slides into their predicted outline.
  5 Lazy tongs stretch a hot light wave into microwaves as the universe's rings expand.
  6 Stockholm 1978: the medal swings down; the "?" by the horn turns to "!"; the book closes.
"""
import math

from series.popup import fh, vf, s1
from scene1 import INK, CREAM, RED, HEAD, FONT, BRASS, BRASS_D, back, ease_io, ease_out, prog, smooth, lerp, place
from vertical import PWV, PHV, OPEN, CWV
from vscene1 import NEAR

piece, pull, fplace, on_back, fwire, vbanner, vtag = vf.piece, vf.pull, vf.fplace, vf.on_back, vf.fwire, vf.vbanner, vf.vtag
FLIP = vf.FLIP
GREY, GREY_D = "#8d97a6", "#6f7888"

DEFS = """<defs>
<linearGradient id="hornF" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3e6e8"/><stop offset="1" stop-color="#a3abb2"/></linearGradient>
<linearGradient id="hornT" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c9ced2"/><stop offset="1" stop-color="#eef0f1"/></linearGradient>
<radialGradient id="mouthG" cx="0.4" cy="0.4" r="0.7"><stop offset="0" stop-color="#4a4d55"/><stop offset="1" stop-color="#17181c"/></radialGradient>
<radialGradient id="fireG"><stop offset="0" stop-color="#fffbe8"/><stop offset="0.35" stop-color="#ffe7a3"/><stop offset="0.7" stop-color="#f2a64e"/><stop offset="1" stop-color="#c4502c"/></radialGradient>
<radialGradient id="glowF"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.55"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
<radialGradient id="medalG" cx="0.38" cy="0.32" r="0.8"><stop offset="0" stop-color="#fbe9a4"/><stop offset="0.55" stop-color="#d4a640"/><stop offset="1" stop-color="#7d5a17"/></radialGradient>
</defs>"""


# ================================================================ pages
def backdrop(k):
    return [vf.plate("night", 101), vf.plate("night", 111), vf.plate("night", 121),
            vf.plate("sea", 131), vf.plate("space", 141), vf.plate("night", 151)][k]


ENTRIES = [
    ("HORN ANTENNA,", " n.", ["A giant aluminum horn built by Bell Labs in 1959 on Crawford",
                              "Hill, New Jersey, to catch faint radio signals bounced off",
                              "satellites. Two radio astronomers later turned it on the sky."]),
    ("PENZIAS &amp; WILSON", "", ["Arno Penzias and Robert Wilson, radio astronomers at Bell Labs,",
                                  "set out to measure faint radio waves from the Milky Way. First",
                                  "they had to account for every bit of noise in their receiver."]),
    ("PIGEON,", " n.", ["Columba livia. A pair nested in the horn's throat and coated it",
                        "in what Penzias called “a white dielectric material.” The birds",
                        "were taken away and the horn scrubbed clean. The hiss stayed."]),
    ("PRINCETON GROUP", "", ["Robert Dicke, Jim Peebles, Peter Roll and David Wilkinson",
                             "reasoned that a hot early universe should have left a faint glow",
                             "everywhere, and were building a radiometer to look for it."]),
    ("MICROWAVE BACKGROUND,", " n.", ["Light set free about 380,000 years after the Big Bang. As space",
                                      "expanded, its waves stretched from a hot glow into microwaves,",
                                      "now just 2.7 degrees above absolute zero."]),
    ("NOBEL PRIZE,", " n.", ["Physics, 1978: half to Penzias and Wilson “for their discovery",
                             "of cosmic microwave background radiation”; the other half to",
                             "Pyotr Kapitsa, for his work in low-temperature physics."]),
]


def floor(k):
    return vf.floor_art(ENTRIES[k], 200 + k)


# ================================================================ art: small helpers
def pts(ps):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)


def rot(p, c, deg):
    a = math.radians(deg)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a))


def noisy_arc(cx, cy, r, a0, a1, phase, amp=3.2, waves=9):
    """An arc whose radius trembles: radio hiss drawn as engraved static."""
    n = 40
    out = []
    for i in range(n + 1):
        a = math.radians(lerp(a0, a1, i / n))
        rr = r + amp * math.sin(waves * 2 * math.pi * i / n + phase) + 0.5 * amp * math.sin(23 * i / n + 2.1 * phase)
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in out)


def hiss_rings(cx, cy, aim, tl, strength=1.0, r0=34, r1=210, period=1.5, spread=52, n=3):
    """Hiss rolling out of the horn's mouth: red static arcs that keep coming, whatever happens."""
    if strength <= 0.01:
        return ""
    s = []
    for j in range(n):
        ph = (tl / period + j / n) % 1.0
        r = r0 + (r1 - r0) * ph
        w = 5.0 * (1 - ph) * strength
        if w < 0.2:
            continue
        d = noisy_arc(cx, cy, r, aim - spread, aim + spread, tl * 2.2 + j * 1.7)
        s.append(f'<path d="{d}" stroke="#f1e5c4" stroke-width="{w * 1.9:.1f}" fill="none" stroke-linecap="round" opacity="{0.85 * strength:.2f}"/>'
                 f'<path d="{d}" stroke="{RED}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(s)


# ================================================================ the Holmdel horn antenna
HW, HH = 340, 270
N0, M0 = (96.0, 212.0), (276.0, 112.0)
_ux, _uy = M0[0] - N0[0], M0[1] - N0[1]
_ul = math.hypot(_ux, _uy)
U = (_ux / _ul, _uy / _ul)                 # along the horn, toward the mouth
NV = (-U[1], U[0])                         # across the horn (down-right on the page)
DD = (-0.26, 0.23)                         # depth toward the viewer, drawn obliquely
A0, B0 = 11.0, 70.0                        # half-size of the throat and of the mouth
AIM = math.degrees(math.atan2(U[1], U[0]))
HORN_SIL = "M0,246 L8,172 L54,150 L100,172 L224,67 L260,35 L328,157 L292,190 L290,246 L340,246 L340,270 L0,270 Z"


def hpt(f, sn, sd):
    """A point on the horn: f along it (0 throat, 1 mouth), sn across, sd in depth (both -1..1)."""
    E = (N0[0] + f * _ux, N0[1] + f * _uy)
    s = A0 + f * (B0 - A0)
    return (E[0] + s * (sn * NV[0] + sd * DD[0]), E[1] + s * (sn * NV[1] + sd * DD[1]))


RING_C = hpt(0.7, 0, 0)
RING_R = A0 + 0.7 * (B0 - A0) + 26
DOOR = (0.42, 0.88, -0.78, 0.78)            # f0, f1, sn0, sn1 of the inspection door on the front face


def pigeon_art(wing=0.0, fly=False, bob=0.0):
    """A rock pigeon facing right, feet at y=68; wing is the flap angle when flying."""
    s = []
    if fly:
        s.append(f'<g transform="translate(52 34) rotate({-wing * 0.8 - 20:.1f})">'
                 f'<path d="M0,0 C-8,-30 -38,-54 -74,-52 C-56,-34 -34,-14 0,8 Z" fill="{GREY_D}" stroke="{INK}" stroke-width="1.3"/></g>')
    s.append(f'<path d="M20,36 L0,28 L-2,46 L20,46 Z" fill="{GREY_D}" stroke="{INK}" stroke-width="1.3"/>'
             f'<path d="M4,33 L18,38 M2,41 L18,42" stroke="{INK}" stroke-width="0.8"/>')
    s.append(f'<ellipse cx="46" cy="40" rx="30" ry="17" fill="{GREY}" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M24,46 Q46,58 70,44" stroke="{INK}" stroke-width="0.8" fill="none" opacity="0.6"/>')
    hy = 24 + bob
    s.append(f'<path d="M58,30 Q72,{hy + 14:.1f} 68,50 Q58,46 54,34 Z" fill="#5f8d77" stroke="{INK}" stroke-width="0.8" opacity="0.9"/>'
             f'<path d="M60,34 Q66,{hy + 16:.1f} 64,46" stroke="#9a6fa8" stroke-width="3" fill="none" opacity="0.7"/>')
    s.append(f'<circle cx="72" cy="{hy:.1f}" r="11" fill="#7c8696" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M82,{hy - 2:.1f} L94,{hy + 2:.1f} L82,{hy + 5:.1f} Z" fill="#d9c9a6" stroke="{INK}" stroke-width="0.9"/>'
             f'<circle cx="81" cy="{hy - 2.5:.1f}" r="2.2" fill="#f1ece0"/>'
             f'<circle cx="75" cy="{hy - 3:.1f}" r="2.8" fill="#d9772b" stroke="{INK}" stroke-width="0.6"/><circle cx="75.5" cy="{hy - 3:.1f}" r="1.2" fill="#111"/>')
    if fly:
        s.append(f'<g transform="translate(50 34) rotate({wing - 10:.1f})">'
                 f'<path d="M0,0 C-6,-34 -40,-62 -82,-58 C-62,-38 -36,-14 0,10 Z" fill="#a3acb9" stroke="{INK}" stroke-width="1.4"/>'
                 f'<path d="M-20,-14 L-56,-46 M-12,-6 L-46,-30 M-28,-26 L-70,-54" stroke="{INK}" stroke-width="0.9"/></g>')
        s.append(f'<path d="M40,55 L30,62 M50,55 L42,64" stroke="#c4655a" stroke-width="3" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M28,34 Q50,22 68,34 Q52,52 24,46 Z" fill="#a3acb9" stroke="{INK}" stroke-width="1.3"/>'
                 f'<path d="M36,40 L52,35 M34,45 L52,41" stroke="#3d434c" stroke-width="3" stroke-linecap="round"/>'
                 f'<path d="M40,56 L38,68 M52,56 L54,68 M32,68 H44 M48,68 H60" stroke="#c4655a" stroke-width="3" stroke-linecap="round"/>')
    return "".join(s)


PIGEON_SIL = "M0,28 L20,24 L46,22 L72,12 L94,26 L74,56 L60,68 L32,68 L20,46 L-2,46 Z"


def horn_art(tl, *, hiss=1.0, tilt=0.0, door=0.0, nest=0.0, mess=0.0, broom=None, perch=False, lit=1.0):
    """The horn on its turntable beside the receiver cab. tilt swings the horn about its elevation ring."""
    s = []
    # turntable, rail and wheels
    s.append(f'<path d="M0,246 H340 L334,270 H6 Z" fill="#8d877c" stroke="{INK}" stroke-width="1.5"/>'
             f'<rect x="0" y="246" width="340" height="24" fill="url(#hatch)" opacity="0.35"/>'
             f'<rect x="10" y="238" width="322" height="9" fill="#4c4844" stroke="{INK}" stroke-width="1.2"/>')
    for x in (34, 104, 232, 304):
        s.append(f'<circle cx="{x}" cy="248" r="7" fill="#3a3632" stroke="{INK}"/><circle cx="{x}" cy="248" r="2" fill="{BRASS}"/>')
    C = RING_C
    g = [f'<g transform="rotate({tilt:.2f} {C[0]:.1f} {C[1]:.1f})">']
    ang = math.degrees(math.atan2(NV[1], NV[0]))
    ring = f'<ellipse cx="{C[0]:.1f}" cy="{C[1]:.1f}" rx="{RING_R:.1f}" ry="{RING_R * 0.32:.1f}" transform="rotate({ang:.1f} {C[0]:.1f} {C[1]:.1f})" fill="none"'
    g.append(ring + f' stroke="{INK}" stroke-width="12"/>' + ring + ' stroke="#7c848b" stroke-width="9"/>')
    front = [hpt(0, -1, 1), hpt(0, 1, 1), hpt(1, 1, 1), hpt(1, -1, 1)]
    top = [hpt(0, -1, -1), hpt(0, -1, 1), hpt(1, -1, 1), hpt(1, -1, -1)]
    mouth = [hpt(1, -1, -1), hpt(1, 1, -1), hpt(1, 1, 1), hpt(1, -1, 1)]
    g.append(f'<polygon points="{pts(top)}" fill="url(#hornT)" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    g.append(f'<polygon points="{pts(front)}" fill="url(#hornF)" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
    cid = fh.uid("hf")
    g.append(f'<clipPath id="{cid}"><polygon points="{pts(front)}"/></clipPath><g clip-path="url(#{cid})">'
             f'<rect x="0" y="0" width="{HW}" height="{HH}" fill="url(#hatch)" opacity="0.28" transform="translate(0 30)"/></g>')
    for i in range(1, 9):                       # panel seams with rivets
        f = i / 9
        a, b = hpt(f, -1, 1), hpt(f, 1, 1)
        g.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#6d757c" stroke-width="1.1"/>')
        for q in (0.2, 0.5, 0.8):
            r = (lerp(a[0], b[0], q), lerp(a[1], b[1], q))
            g.append(f'<circle cx="{r[0]:.1f}" cy="{r[1]:.1f}" r="1.3" fill="#5d646a"/>')
        c, d = hpt(f, -1, -1), hpt(f, -1, 1)
        g.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{d[0]:.1f}" y2="{d[1]:.1f}" stroke="#8a9198" stroke-width="1"/>')
    a, b = hpt(0, 0, 1), hpt(1, 0, 1)
    g.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7d858c" stroke-width="0.9" opacity="0.7"/>')
    # the inspection door, with whatever lives inside
    if door > 0.001 or nest > 0 or mess > 0:
        f0, f1, n0, n1 = DOOR
        hole = [hpt(f0, n0, 1), hpt(f1, n0, 1), hpt(f1, n1, 1), hpt(f0, n1, 1)]
        hid = fh.uid("hd")
        g.append(f'<polygon points="{pts(hole)}" fill="#26262b" stroke="{INK}" stroke-width="1.4"/>'
                 f'<clipPath id="{hid}"><polygon points="{pts(hole)}"/></clipPath><g clip-path="url(#{hid})">')
        base = hpt((f0 + f1) / 2, n1 * 0.85, 1)
        g.append(f'<path d="M{base[0] - 70:.1f},{base[1] + 6:.1f} Q{base[0]:.1f},{base[1] - 22:.1f} {base[0] + 70:.1f},{base[1] - 10:.1f}" '
                 f'stroke="#8a6a3c" stroke-width="9" fill="none"/>'
                 + "".join(f'<path d="M{base[0] - 60 + 12 * j:.1f},{base[1] - 6 + (j % 3) * 2:.1f} l{18 - (j % 4) * 6},{-6 + (j % 3) * 4}" stroke="#6b4e2a" stroke-width="2"/>' for j in range(10)))
        if mess > 0.01:
            for j, (dx, dy, r) in enumerate([(-44, -14, 7), (-18, -30, 5), (10, -18, 8), (34, -36, 5), (-30, -48, 4), (48, -20, 6), (0, -54, 5)]):
                rr = r * mess
                g.append(f'<ellipse cx="{base[0] + dx:.1f}" cy="{base[1] + dy:.1f}" rx="{rr:.1f}" ry="{rr * 0.7:.1f}" fill="#f4f1e6" stroke="#b8b2a2" stroke-width="0.8"/>')
        if nest > 0.01:
            for (dx, sc_, bob) in ((-64, 0.7, 0.0), (8, 0.64, 2.0)):
                g.append(f'<g transform="translate({base[0] + dx:.1f} {base[1] - 40:.1f}) scale({sc_ * nest:.3f})">{pigeon_art(bob=bob * math.sin(tl * 3))}</g>')
        g.append("</g>")
        # the door panel swings up and out on its hinge (the hole's upper edge)
        ph = math.pi * door
        panel = []
        for f in (f0, f1):
            h_, lo = hpt(f, n0, 1), hpt(f, n1, 1)
            v_ = (lo[0] - h_[0], lo[1] - h_[1])
            out_ = (DD[0] * 150, DD[1] * 150)
            panel.append((h_, (h_[0] + math.cos(ph) * v_[0] + math.sin(ph) * out_[0], h_[1] + math.cos(ph) * v_[1] + math.sin(ph) * out_[1])))
        poly = [panel[0][0], panel[1][0], panel[1][1], panel[0][1]]
        g.append(f'<polygon points="{pts(poly)}" fill="{"#c9ced2" if door < 0.5 else "#a9b0b6"}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
        kn = ((poly[2][0] + poly[3][0]) / 2, (poly[2][1] + poly[3][1]) / 2)
        g.append(f'<circle cx="{kn[0]:.1f}" cy="{kn[1]:.1f}" r="4" fill="{BRASS}" stroke="{BRASS_D}"/>')
        for hp in (panel[0][0], panel[1][0]):
            g.append(f'<rect x="{hp[0] - 5:.1f}" y="{hp[1] - 3:.1f}" width="10" height="6" fill="{BRASS}" stroke="{BRASS_D}"/>')
    # the mouth: a square opening, dark inside, with a rolled lip
    g.append(f'<polygon points="{pts(mouth)}" fill="url(#mouthG)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<polygon points="{pts(mouth)}" fill="none" stroke="#e7eaec" stroke-width="2" transform="translate(1.5 1.5)" opacity="0.6"/>')
    if perch:
        p = hpt(1, -1, 0)
        g.append(f'<g transform="translate({p[0] - 30:.1f} {p[1] - 36:.1f}) scale(0.48)">{pigeon_art(bob=1.5 * math.sin(tl * 2.4))}</g>')
    g.append("</g>")
    s += g
    # supports: an A-frame from the turntable to the bottom of the elevation ring
    rb = rot((C[0] + RING_R * NV[0], C[1] + RING_R * NV[1]), C, tilt)
    s.append(f'<path d="M{rb[0] - 34:.1f},240 L{rb[0]:.1f},{rb[1]:.1f} L{rb[0] + 34:.1f},240 M{rb[0] - 22:.1f},{(240 + rb[1]) / 2 + 6:.1f} H{rb[0] + 22:.1f}" '
             f'stroke="{INK}" stroke-width="6" fill="none" stroke-linejoin="round"/>'
             f'<path d="M{rb[0] - 34:.1f},240 L{rb[0]:.1f},{rb[1]:.1f} L{rb[0] + 34:.1f},240" stroke="#5d646a" stroke-width="3.4" fill="none" stroke-linejoin="round"/>'
             f'<circle cx="{rb[0]:.1f}" cy="{rb[1]:.1f}" r="7" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.4"/>')
    # the receiver cab the horn feeds into
    s.append(f'<path d="M8,246 V174 L54,150 L100,174 V246 Z" fill="#d6c6a0" stroke="{INK}" stroke-width="1.6"/>'
             f'<rect x="8" y="174" width="92" height="72" fill="url(#hatch)" opacity="0.25"/>'
             f'<path d="M2,177 L54,146 L106,177" stroke="#6b2a20" stroke-width="9" fill="none" stroke-linejoin="round"/>'
             f'<path d="M2,177 L54,146 L106,177" stroke="{INK}" stroke-width="1.2" fill="none" transform="translate(0 -5)"/>'
             f'<rect x="60" y="200" width="22" height="46" fill="#4a2a1a" stroke="{INK}" stroke-width="1.3"/>'
             f'<rect x="20" y="186" width="26" height="22" fill="{"#f3c768" if lit > 0.5 else "#3a3530"}" stroke="{INK}" stroke-width="1.3"/>'
             f'<path d="M33,186 V208 M20,197 H46" stroke="{INK}" stroke-width="1"/>')
    mouth_c = rot(hpt(1, 0, 0), C, tilt)
    s.append(hiss_rings(mouth_c[0], mouth_c[1], AIM + tilt, tl, hiss))
    return "".join(s)


def on_hill(h, crest, x0, width):
    """Lift that stands a piece spanning x0..x0+width on the crest of a hills piece h tall."""
    lo = min(vf.crest_z(h, crest, (x + 400) / 800) for x in (x0, x0 + width))
    return lo - 14


def mirrored(art, w):
    return f'<g transform="translate({w} 0) scale(-1 1)">{art}</g>'


def horn_piece(F, d, x0, scale, lift, al, tl, *, mirror=False, theta=None, struts=(), **kw):
    art = horn_art(tl, **kw)
    sil = HORN_SIL
    if mirror:
        art = mirrored(art, HW)
        sil = f'M{HW},246 L{HW - 8},172 L{HW - 54},150 L{HW - 100},172 L{HW - 224},67 L{HW - 260},35 L{HW - 328},157 L{HW - 292},190 L{HW - 290},246 L0,246 L0,270 L{HW},270 Z'
    world = piece(F, d, x0, HW, HH, art, sil, al, theta=theta, scale=scale, lift=lift, struts=struts, tabs=True)

    def at(p):
        q = rot(p, RING_C, kw.get("tilt", 0.0))
        return world(HW - q[0] if mirror else q[0], q[1])
    return world, at


# ================================================================ art: people, machines, places
def two_scientists():
    return (fh.person(30, "#3b4656", "point", glasses=True, hair="#231c18")
            + fh.person(98, "#6b5843", "", hair="#7a5a34"))


SCI_SIL = "M10,14 H124 V110 H10 Z"


def name_tag(name):
    w = fh.BANNER_FONT.getlength(name) * 0.8 + 36
    art = (f'<rect x="{w / 2 - 3:.1f}" y="30" width="6" height="44" fill="{BRASS}" stroke="{BRASS_D}"/>'
           f'<rect x="0" y="0" width="{w:.1f}" height="32" fill="#f1e5c4" stroke="{INK}" stroke-width="1.4"/>'
           f'<text x="{w / 2:.1f}" y="23" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="18" letter-spacing="2" fill="{INK}">{name}</text>')
    return art, w


def recorder_art(tl):
    """A chart recorder: rollers turn, the tape scrolls, the pen scribbles noise."""
    def noise(x):
        return (7 * math.sin(0.37 * x) + 5 * math.sin(0.91 * x + 1.3) + 4 * math.sin(1.73 * x + 0.4)
                + 3 * math.sin(2.9 * x + 2.2) + 2 * math.sin(4.7 * x + 0.9))
    sc = tl * 46
    s = [f'<path d="M40,170 L30,200 M210,170 L220,200" stroke="#4a3220" stroke-width="7" stroke-linecap="round"/>',
         f'<rect x="10" y="18" width="230" height="156" rx="7" fill="#6b4a2c" stroke="{INK}" stroke-width="1.8"/>',
         f'<rect x="10" y="18" width="230" height="156" rx="7" fill="url(#hatch)" opacity="0.25"/>',
         f'<rect x="26" y="34" width="198" height="94" fill="#f3ead2" stroke="{INK}" stroke-width="1.3"/>']
    for gx in range(0, 8):
        x = 26 + ((gx * 28 - sc) % 224)
        if 26 <= x <= 224:
            s.append(f'<line x1="{x:.1f}" y1="34" x2="{x:.1f}" y2="128" stroke="#d8a79a" stroke-width="0.8"/>')
    for gy in (57, 81, 105):
        s.append(f'<line x1="26" y1="{gy}" x2="224" y2="{gy}" stroke="#d8a79a" stroke-width="0.8"/>')
    trace = " ".join(f"{26 + i * 2:.1f},{81 + noise((26 + i * 2 + sc) / 3.2):.1f}" for i in range(0, 92))
    s.append(f'<polyline points="{trace}" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    pen_y = 81 + noise((210 + sc) / 3.2)
    s.append(f'<line x1="236" y1="44" x2="210" y2="{pen_y:.1f}" stroke="{BRASS_D}" stroke-width="3.4"/>'
             f'<circle cx="236" cy="44" r="5" fill="{BRASS}" stroke="{BRASS_D}"/><circle cx="210" cy="{pen_y:.1f}" r="3.4" fill="{RED}"/>')
    for cx in (40, 210):
        a = tl * 140 * (1 if cx == 40 else -1)
        s.append(f'<circle cx="{cx}" cy="150" r="14" fill="#d9caa6" stroke="{INK}" stroke-width="1.5"/>'
                 + "".join(f'<line x1="{cx}" y1="150" x2="{cx + 12 * math.cos(math.radians(a + 60 * j)):.1f}" y2="{150 + 12 * math.sin(math.radians(a + 60 * j)):.1f}" stroke="{INK}" stroke-width="1.2"/>' for j in range(3))
                 + f'<circle cx="{cx}" cy="150" r="3" fill="{BRASS}"/>')
    s.append(f'<rect x="76" y="140" width="98" height="22" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.2"/>'
             f'<text x="125" y="156" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="12.5" letter-spacing="2" fill="{INK}">RECEIVER</text>')
    return "".join(s)


def checklist_art(ticks):
    s = [f'<rect x="10" y="22" width="180" height="226" rx="6" fill="#8b6a43" stroke="{INK}" stroke-width="1.6"/>',
         f'<rect x="22" y="40" width="156" height="196" fill="#f3ead2" stroke="{INK}" stroke-width="1.2"/>',
         f'<rect x="66" y="10" width="68" height="30" rx="5" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.4"/>',
         f'<text x="100" y="72" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="17" letter-spacing="2" fill="{INK}">CHECK</text>',
         f'<line x1="36" y1="82" x2="164" y2="82" stroke="{INK}" stroke-width="1"/>']
    for i, (label, u) in enumerate(zip(("Horn", "Receiver", "Cables"), ticks)):
        y = 120 + i * 42
        s.append(f'<rect x="34" y="{y - 18}" width="22" height="22" fill="none" stroke="{INK}" stroke-width="1.4"/>'
                 f'<text x="66" y="{y}" font-family="{FONT}" font-style="italic" font-size="21" fill="{INK}">{label}</text>')
        k = back(u, 2.4)
        if k > 0.01:
            s.append(f'<path transform="translate(45 {y - 7}) scale({k:.3f})" d="M-10,-2 L-2,8 L14,-16" stroke="{RED}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(s)


def princeton_art():
    s = [f'<path d="M20,112 L69,74 L118,112 Z M182,112 L231,74 L280,112 Z" fill="#555a62" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>',
         f'<rect x="20" y="110" width="260" height="120" fill="#cdbb92" stroke="{INK}" stroke-width="1.6"/>']
    for y in range(124, 230, 14):
        s.append(f'<line x1="20" y1="{y}" x2="280" y2="{y}" stroke="#a8966f" stroke-width="1"/>')
        off = 0 if (y // 14) % 2 else 13
        s += [f'<line x1="{x}" y1="{y - 14}" x2="{x}" y2="{y}" stroke="#a8966f" stroke-width="0.8"/>' for x in range(20 + off, 280, 26)]
    s.append(f'<rect x="20" y="110" width="260" height="120" fill="url(#hatch)" opacity="0.22"/>')
    s.append(f'<rect x="116" y="34" width="68" height="196" fill="#d6c59d" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M112,34 V18 H124 V26 H136 V18 H148 V26 H160 V18 H172 V26 H184 V18 H188 V34 Z" fill="#d6c59d" stroke="{INK}" stroke-width="1.4"/>'
             f'<rect x="116" y="34" width="68" height="196" fill="url(#hatch)" opacity="0.18"/>')
    for (x, y, w, h) in ((138, 58, 24, 46), (36, 166, 20, 40), (70, 166, 20, 40), (210, 166, 20, 40), (244, 166, 20, 40), (138, 122, 24, 40)):
        s.append(f'<path d="M{x},{y + h} V{y + w * 0.6} Q{x + w / 2},{y - w * 0.2} {x + w},{y + w * 0.6} V{y + h} Z" fill="#f3c768" stroke="{INK}" stroke-width="1.3"/>'
                 f'<line x1="{x + w / 2}" y1="{y + w * 0.3}" x2="{x + w / 2}" y2="{y + h}" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<path d="M136,230 V196 Q150,176 164,196 V230 Z" fill="#4a2a1a" stroke="{INK}" stroke-width="1.4"/>')
    # their own small radiometer horn on the roof, pointing straight up
    s.append(f'<path d="M244,96 L238,58 L262,58 L256,96 Z" fill="url(#hornF)" stroke="{INK}" stroke-width="1.4"/>'
             f'<ellipse cx="250" cy="58" rx="12" ry="4" fill="#26262b" stroke="{INK}" stroke-width="1.2"/>'
             f'<rect x="240" y="96" width="20" height="10" fill="#6d757c" stroke="{INK}"/>')
    return "".join(s)


PRINCETON_SIL = "M20,230 V112 L69,74 L112,104 V18 H188 V104 L231,74 L280,112 V230 Z"


def group_art():
    return (fh.person(22, "#3e4b5e", "", bald=True, glasses=True)
            + fh.person(62, "#5b4634", "point", hair="#2e241c")
            + fh.person(102, "#4d5a3e", "", hair="#6b4a2c", glasses=True)
            + fh.person(142, "#6a4a52", "", hair="#3a2a20"))


GROUP_SIL = "M4,14 H162 V110 H4 Z"


def wave_pts(x0, x1, y, amp, cycles, n=80):
    return [(x0 + (x1 - x0) * i / n, y - amp * math.sin(2 * math.pi * cycles * i / n)) for i in range(n + 1)]


def chalkboard_art(slide, match):
    """Their prediction in chalk; a red paper wave on a slider moves in and fits it exactly."""
    s = [f'<path d="M40,150 L22,206 M210,150 L228,206 M125,150 V206" stroke="#5a3d24" stroke-width="7" stroke-linecap="round"/>',
         f'<rect x="8" y="8" width="234" height="148" rx="4" fill="#6b4a2c" stroke="{INK}" stroke-width="1.8"/>',
         f'<rect x="20" y="20" width="210" height="124" fill="#2f4a3c" stroke="{INK}" stroke-width="1.2"/>',
         f'<rect x="20" y="20" width="210" height="124" fill="url(#hatch)" opacity="0.12"/>',
         f'<text x="32" y="44" font-family="{FONT}" font-style="italic" font-size="17" fill="#e8e4d8">Predicted:</text>',
         f'<text x="32" y="64" font-family="{FONT}" font-style="italic" font-size="14" fill="#d8d4c8">a faint glow from every direction</text>']
    wp = wave_pts(36, 214, 104, 16, 3.5)
    s.append(f'<polyline points="{pts(wp)}" stroke="#e8e4d8" stroke-width="2.6" fill="none" stroke-dasharray="7 6"/>')
    # brass slot along the bottom of the board and the red wave riding on it
    s.append(f'<rect x="20" y="132" width="290" height="6" fill="#3d2a18" stroke="{BRASS_D}"/>')
    dx = 240 * (1 - ease_io(slide))
    if slide > 0.001:
        cid = fh.uid("cb")
        moving = [(x + dx, y) for x, y in wp]
        s.append(f'<clipPath id="{cid}"><rect x="20" y="20" width="400" height="124"/></clipPath><g clip-path="url(#{cid})">'
                 f'<polyline points="{pts(moving)}" stroke="#f1e5c4" stroke-width="9" fill="none"/>'
                 f'<polyline points="{pts(moving)}" stroke="{RED}" stroke-width="5" fill="none"/></g>'
                 f'<rect x="{120 + dx:.1f}" y="128" width="24" height="14" fill="{BRASS}" stroke="{BRASS_D}"/>')
    if match > 0.01:
        k = back(match, 2.0)
        s.append(f'<g transform="translate(125 86) scale({k:.3f})"><circle r="70" fill="none" stroke="#f3c768" stroke-width="3" stroke-dasharray="5 5" opacity="0.8"/></g>')
    return "".join(s)


def galaxy(x, y, r, a):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})">'
            f'<ellipse rx="{r * 1.4:.1f}" ry="{r * 0.6:.1f}" fill="url(#glowF)"/>'
            f'<path d="M0,0 C{r},{-r * 0.5} {r * 1.2},{r * 0.4} {r * 0.4},{r * 0.5} M0,0 C{-r},{r * 0.5} {-r * 1.2},{-r * 0.4} {-r * 0.4},{-r * 0.5}" stroke="#f5ecd2" stroke-width="1.6" fill="none"/>'
            f'<circle r="{r * 0.25:.1f}" fill="#fff4d6"/></g>')


def medal_art(r=78):
    return (f'<circle r="{r + 4}" fill="#5a4316"/><circle r="{r}" fill="url(#medalG)" stroke="{INK}" stroke-width="2"/>'
            f'<circle r="{r - 12}" fill="none" stroke="#8a6a1e" stroke-width="2"/>'
            f'<path d="M14,-44 C-4,-46 -18,-34 -20,-18 L-30,-4 L-20,0 C-24,8 -20,14 -14,14 L-14,26 C-6,34 8,36 20,30 C34,22 38,-6 32,-24 C28,-36 22,-42 14,-44 Z" '
            f'fill="#c99a33" stroke="#6e4f12" stroke-width="1.6"/>'
            + "".join(f'<path d="M{(r - 6) * math.cos(math.radians(a)):.1f},{(r - 6) * math.sin(math.radians(a)):.1f} l{6 * math.cos(math.radians(a + 70)):.1f},{6 * math.sin(math.radians(a + 70)):.1f}" stroke="#7d5a17" stroke-width="2"/>' for a in range(100, 260, 14))
            + f'<text y="{r - 22}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="13" letter-spacing="3" fill="#5a4316">1978</text>')


def spin_tag(F, y, x, z, front, backside, spin, al, size=58, col=RED):
    """A paper tag on a wire that turns over: front shows until it spins, then the other side."""
    c = math.cos(math.pi * spin)
    label = front if c > 0 else backside
    w = max(64, fh.BANNER_FONT.getlength(label) * size / 28 + 30)
    art = (f'<line x1="{x:.1f}" y1="{-z - size * 0.9:.1f}" x2="{x:.1f}" y2="-1800" stroke="{INK}" stroke-width="1.5" opacity="0.85"/>'
           f'<circle cx="{x:.1f}" cy="{-z - size * 0.9:.1f}" r="3.6" fill="{BRASS}" stroke="{BRASS_D}"/>'
           f'<g transform="translate({x:.1f} {-z:.1f}) scale({max(abs(c), 0.04):.3f} 1)">'
           f'<rect x="{-w / 2:.1f}" y="{-size * 0.9:.1f}" width="{w:.1f}" height="{size * 1.4:.1f}" rx="6" fill="{"#f1e5c4" if c > 0 else "#e9dbb6"}" stroke="{INK}" stroke-width="1.6"/>'
           f'<text y="{size * 0.32:.1f}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="{size}" fill="{col}">{label}</text></g>')
    fplace(F, y, art, al)


# ================================================================ the spreads
def sc1(F, tl, al, c):
    crest = (40, 130)
    art, d = vf.hills_art(800, 320, 11, crest)
    piece(F, 130, -400, 800, 320, art, d, al, struts=((-382, 150), (382, 150)))
    hiss = smooth(prog(tl, 2.9, 3.8))
    horn_piece(F, 140, -330, 1.65, on_hill(320, crest, -330, HW * 1.65), al, tl, hiss=hiss, perch=True)
    vbanner(F, "HOLMDEL · 1964", tl, max(2.6, c.at("nineteen") - 0.6), al)
    piece(F, 620, -360, 250, 200, recorder_art(tl), "M10,18 H240 V200 H10 Z", al,
          theta=pull(tl, max(3.0, c.at("researchers") - 0.5), 0.6), scale=1.05, lift=165, stalk=True)
    vtag(F, -150.0, 150, 720, "?", tl, c.at("mysterious"), al, size=64, rot=10)


def sc2(F, tl, al, c):
    crest = (70, 110)
    art, d = vf.hills_art(800, 380, 21, crest)
    piece(F, 130, -400, 800, 380, art, d, al, struts=((-382, 180), (382, 180)))
    t_sweep = c.at("unwanted") - 0.2
    sw = prog(tl, t_sweep, c.end + 0.2)
    tilt = 26 * math.sin(2 * math.pi * 1.25 * sw) * smooth(prog(tl, t_sweep, t_sweep + 0.6)) if sw > 0 else 0.0
    horn_piece(F, 140, -120, 1.2, on_hill(380, crest, -120, HW * 1.2), al, tl, tilt=tilt)
    vbanner(F, "BELL LABS", tl, FLIP + 0.05, al, zc=900.0)
    # the same hiss pinned all over the sky: one red mark wherever the horn looks
    marks = [(-300, 780), (-120, 850), (80, 800), (230, 720), (-280, 610), (190, 600), (-20, 690), (-150, 560)]
    for i, (x, s_) in enumerate(marks):
        t0 = t_sweep + 0.25 + i * (c.end - t_sweep - 0.5) / len(marks)
        k = back(prog(tl, t0, t0 + 0.25), 2.2)
        if k > 0.01:
            zig = "M-26,0 l6,-9 l7,15 l7,-15 l7,15 l7,-15 l7,15 l6,-6"
            on_back(F, f'<g transform="translate({x} {-s_}) scale({k:.3f})">'
                       f'<path d="{zig}" stroke="#f1e5c4" stroke-width="8" fill="none" stroke-linejoin="round"/>'
                       f'<path d="{zig}" stroke="{RED}" stroke-width="4" fill="none" stroke-linejoin="round"/>'
                       f'<circle cx="0" cy="-16" r="5" fill="{BRASS}" stroke="{BRASS_D}"/></g>', al)
    piece(F, 560, -375, 134, 110, two_scientists(), SCI_SIL, al, theta=pull(tl, max(FLIP, c.at("Arno") - 0.4), 0.65),
          scale=2.2, lift=110, stalk=True)
    for (x, word, name) in ((-360, "Penzias", "A. PENZIAS"), (-190, "Wilson", "R. WILSON")):
        art_, w = name_tag(name)
        piece(F, 575, x, w, 74, art_, f"M0,0 H{w:.0f} V32 H0 Z", al, theta=pull(tl, c.at(word) - 0.1, 0.5), scale=1.1, lift=325, tabs=False, op=0.2)
    ticks = [prog(tl, c.at(w_) - 0.05, c.at(w_) + 0.2) for w_ in ("horn", "antenna", "equipment")]
    piece(F, 620, 60, 200, 250, checklist_art(ticks), "M10,10 H190 V248 H10 Z", al,
          theta=pull(tl, max(FLIP, c.at("checked") - 0.45), 0.6), scale=0.95, lift=120, stalk=True)


def sc3(F, tl, al, c):
    crest = (90, 140)
    art, d = vf.hills_art(800, 260, 31, crest)
    piece(F, 120, -400, 800, 260, art, d, al, struts=((-382, 120), (382, 120)))
    t_door, t_out, t_clean, t_still = c.at("discovered") - 0.2, c.at("removed") - 0.1, c.at("cleaned") - 0.1, c.at("But")
    door = ease_io(prog(tl, t_door, t_door + 0.6))
    nest = 1.0 if tl < t_out else 0.0
    mess = 1.0 - smooth(prog(tl, t_clean + 0.2, t_clean + 1.3))
    sweep = prog(tl, t_clean, t_clean + 1.5)
    broom = 50 - (75 * math.sin(math.pi * sweep) + 16 * math.sin(2 * math.pi * 3 * sweep) * math.sin(math.pi * sweep) if 0 < sweep < 1 else 0)
    vbanner(F, "THE PIGEONS", tl, FLIP + 0.05, al, zc=905.0)
    crest2 = (40, 70)
    art, d = vf.hills_art(800, 170, 33, crest2)
    piece(F, 290, -400, 800, 170, art, d, al, struts=((-382, 80), (382, 80)))
    world, at = horn_piece(F, 300, -300, 1.8, on_hill(170, crest2, -300, HW * 1.8), al, tl, mirror=True, door=door, nest=nest, mess=mess)
    f0, f1, n0, n1 = DOOR
    # the broom on its lever, pivoted beside the door
    piv = at(hpt(f1, n1 * 0.2, 1))
    pv = (piv[0] + 40, piv[1] - 20, piv[2] - 120)
    bang = broom
    stick = (f'<g transform="translate({pv[0]:.1f} {-pv[2]:.1f}) rotate({bang:.1f})">'
             f'<line x1="0" y1="0" x2="0" y2="-150" stroke="#7a5a34" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M-24,-150 L24,-150 L34,-196 L-34,-196 Z" fill="#d9b866" stroke="{INK}" stroke-width="1.4"/>'
             + "".join(f'<line x1="{-30 + 6 * j}" y1="-158" x2="{-33 + 6.6 * j}" y2="-194" stroke="#a8863a" stroke-width="1.2"/>' for j in range(11))
             + f'<rect x="-28" y="-156" width="56" height="10" fill="#8a3a2c" stroke="{INK}"/></g>'
             f'<circle cx="{pv[0]:.1f}" cy="{-pv[2]:.1f}" r="9" fill="{BRASS}" stroke="{BRASS_D}" stroke-width="1.6"/>')
    fplace(F, pv[1] - 4, stick, al, bias=-120.0)
    # the pigeons leave on wires
    if tl >= t_out:
        door_c = at(hpt((f0 + f1) / 2, (n0 + n1) / 2, 1))
        for j, (ex, ez, sc_, delay) in enumerate(((-330, 1020, 0.95, 0.0), (210, 1060, 0.85, 0.25))):
            u = ease_io(prog(tl, t_out + delay, t_out + delay + 1.6))
            x = lerp(door_c[0], ex, u) + 40 * math.sin(math.pi * u) * (1 if j else -1)
            z = lerp(door_c[2], ez, u) + 60 * math.sin(math.pi * u)
            flap = 35 * math.sin(2 * math.pi * 3.2 * (tl - t_out - delay))
            face = 1 if ex > door_c[0] else -1
            art = (f'<line x1="{x:.1f}" y1="{-z - 30:.1f}" x2="{x:.1f}" y2="-1800" stroke="{INK}" stroke-width="1.4" opacity="0.8"/>'
                   f'<circle cx="{x:.1f}" cy="{-z - 30:.1f}" r="3.2" fill="{BRASS}" stroke="{BRASS_D}"/>'
                   f'<g transform="translate({x:.1f} {-z:.1f}) scale({face * sc_:.3f} {sc_:.3f}) translate(-48 -36)">{pigeon_art(wing=flap, fly=True)}</g>')
            fplace(F, door_c[1] - 30, art, al, bias=-120.0 - 10 * j)
    vtag(F, -200.0, -40, 760, "still hissing", tl, t_still + 0.2, al, size=40, rot=-6)


def sc4(F, tl, al, c):
    crest = (120, 40)
    art, d = vf.hills_art(800, 300, 41, crest)
    piece(F, 120, -400, 800, 300, art, d, al, struts=((-382, 140), (382, 140)))
    vbanner(F, "PRINCETON", tl, FLIP + 0.05, al, zc=905.0)
    piece(F, 140, -390, 300, 230, princeton_art(), PRINCETON_SIL, al, scale=1.12, lift=on_hill(300, crest, -390, 300 * 1.12) - 6, tabs=False)
    _, at = horn_piece(F, 150, 30, 0.82, on_hill(300, crest, 30, HW * 0.82), al, tl, mirror=True)
    piece(F, 560, -385, 166, 110, group_art(), GROUP_SIL, al, theta=pull(tl, max(FLIP, c.at("physicists") - 0.4), 0.65),
          scale=1.85, lift=110, stalk=True)
    slide = prog(tl, c.at("exactly") - 0.3, c.at("exactly") + 0.8)
    match = prog(tl, c.at("expected") - 0.2, c.at("expected") + 0.3)
    board = piece(F, 610, -20, 250, 206, chalkboard_art(slide, match), "M8,8 H242 V206 H8 Z", al,
                  theta=pull(tl, max(FLIP, c.at("looking") - 0.4), 0.6), scale=1.05, lift=112, stalk=True)
    t_w = c.at("annoying") - 0.3
    if tl > t_w and al > OPEN - 1:
        m = at(hpt(1, 0, 0))
        b = board(236, 14)
        s1.wire3d(F, [m, b], width=1.4)
        for j in range(4):
            u = ((tl - t_w) / 0.9 + j / 4) % 1.0
            q = tuple(m[i] + (b[i] - m[i]) * u for i in range(3))
            sx, sy = s1.mp.proj(q)
            F.stage.append((q[1] - 1, f'<path d="M{sx - 11:.1f},{sy - 7:.1f} l5,9 l5,-9 l5,9 l5,-9" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))
    vtag(F, -640.0, 120, 560, "a perfect match", tl, c.at("expected") + 0.1, al, size=34, rot=-4)


def sc5(F, tl, al, c):
    vbanner(F, "THE OLDEST LIGHT", tl, FLIP + 0.05, al, zc=905.0)
    ex = ease_io(prog(tl, c.at("universe") - 0.2, c.at("microwaves") + 0.4))
    exw = ease_io(prog(tl, c.at("stretched") - 0.25, c.at("microwaves") + 0.4))
    # the early universe: a hot ball, with paper rings and galaxies pushed outward on brass spokes
    cx, cz = -120.0, 690.0
    s = [f'<circle cx="{cx}" cy="{-cz}" r="{150 + 60 * ex:.1f}" fill="url(#glowF)"/>']
    for j, a in enumerate(range(0, 360, 45)):
        r = 60 + 80 * ex + (j % 2) * 14
        x, y = cx + r * math.cos(math.radians(a + 10)), -cz + r * math.sin(math.radians(a + 10)) * 0.92
        s.append(f'<line x1="{cx}" y1="{-cz}" x2="{x:.1f}" y2="{y:.1f}" stroke="{BRASS}" stroke-width="2.4"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{BRASS_D}"/>')
    for i, r0 in enumerate((48, 80, 112)):
        r = r0 * (1 + 0.5 * ex)
        s.append(f'<ellipse cx="{cx}" cy="{-cz}" rx="{r:.1f}" ry="{r * 0.92:.1f}" fill="none" stroke="#f1e5c4" stroke-width="{5 - i}" opacity="{0.8 - 0.15 * i:.2f}"/>'
                 f'<ellipse cx="{cx}" cy="{-cz}" rx="{r:.1f}" ry="{r * 0.92:.1f}" fill="none" stroke="{INK}" stroke-width="0.8" opacity="0.6"/>')
    hot = 1 - 0.55 * ex
    s.append(f'<circle cx="{cx}" cy="{-cz}" r="{42 * (1 + 0.15 * ex):.1f}" fill="url(#fireG)" stroke="{INK}" stroke-width="1.6" opacity="{0.6 + 0.4 * hot:.2f}"/>')
    for j, a in enumerate(range(20, 380, 72)):
        r = 60 + 80 * ex + (j % 2) * 14
        s.append(galaxy(cx + (r + 16) * math.cos(math.radians(a)), -cz + (r + 16) * math.sin(math.radians(a)) * 0.92, 10, a))
    fplace(F, -60.0, "".join(s), al)
    # lazy tongs pulled out by a tab: the wave hooked to their joints stretches with them
    zc, xl, n = 420.0, -360.0, 6
    span = lerp(260, 620, exw)
    cw = span / n
    L = 118.0
    hh = math.sqrt(max(L * L - cw * cw, 30.0))
    hot_col = (int(lerp(0xf2, 0xa8, exw)), int(lerp(0xc1, 0x3a, exw)), int(lerp(0x4e, 0x2e, exw)))
    col = "#%02x%02x%02x" % hot_col
    t = [f'<rect x="{xl - 30}" y="{-zc - 70}" width="22" height="140" fill="#8b6a43" stroke="{INK}" stroke-width="1.4"/>']
    for i in range(n):
        x0, x1 = xl + i * cw, xl + (i + 1) * cw
        for (ya, yb) in ((-zc - hh / 2, -zc + hh / 2), (-zc + hh / 2, -zc - hh / 2)):
            t.append(f'<line x1="{x0:.1f}" y1="{ya:.1f}" x2="{x1:.1f}" y2="{yb:.1f}" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
                     f'<line x1="{x0:.1f}" y1="{ya:.1f}" x2="{x1:.1f}" y2="{yb:.1f}" stroke="{BRASS}" stroke-width="5.5" stroke-linecap="round"/>')
    for i in range(n + 1):
        x = xl + i * cw
        for yy in (-zc - hh / 2, -zc + hh / 2):
            t.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="4.2" fill="{BRASS_D}" stroke="{INK}" stroke-width="0.8"/>')
        if i < n:
            t.append(f'<circle cx="{x + cw / 2:.1f}" cy="{-zc:.1f}" r="3.4" fill="{BRASS_D}"/>')
    wp = wave_pts(xl, xl + span, -zc, 34, n, 160)
    t.append(f'<polyline points="{pts(wp)}" stroke="#f1e5c4" stroke-width="10" fill="none"/>'
             f'<polyline points="{pts(wp)}" stroke="{col}" stroke-width="5.5" fill="none"/>')
    tx = xl + span
    t.append(f'<rect x="{tx:.1f}" y="{-zc - 22:.1f}" width="58" height="44" rx="4" fill="#eadfc2" stroke="{INK}" stroke-width="1.4"/>'
             f'<text x="{tx + 29:.1f}" y="{-zc + 7:.1f}" text-anchor="middle" font-family="{HEAD}" font-weight="bold" font-size="16" letter-spacing="2" fill="{RED}">PULL</text>')
    fplace(F, -160.0, "".join(t), al)
    vtag(F, -170.0, -260, 320, "hot light", tl, c.at("ancient") - 0.1, al, size=32, rot=-5)
    vtag(F, -170.0, 150, 515, "microwaves", tl, c.at("microwaves") - 0.1, al, size=32, rot=4, col="#7a2a1e")
    # the horn on its hill below, still hearing them
    crest = (40, 70)
    art, d = vf.hills_art(800, 220, 51, crest)
    piece(F, 330, -400, 800, 220, art, d, al, struts=((-382, 100), (382, 100)))
    horn_piece(F, 340, -40, 0.72, on_hill(220, crest, -40, HW * 0.72), al, tl, hiss=smooth(prog(tl, c.at("Penzias") - 0.3, c.at("Penzias") + 0.4)))
    vtag(F, -380.0, -205, 215, "cosmic microwave background", tl, c.at("cosmic"), al, size=24, rot=-3, col=INK)


def sc6(F, tl, al, c):
    crest = (50, 120)
    art, d = vf.hills_art(800, 300, 61, crest)
    piece(F, 130, -400, 800, 300, art, d, al, struts=((-382, 140), (382, 140)))
    horn_piece(F, 140, -360, 1.1, on_hill(300, crest, -360, HW * 1.1), al, tl)
    vbanner(F, "STOCKHOLM · 1978", tl, FLIP + 0.05, al, zc=905.0)
    t_m = c.at("Nobel") - 0.5
    if tl >= t_m:
        z = 600 + 700 * (1 - back(prog(tl, t_m, t_m + 0.7), 1.8))
        sw = 9 * math.exp(-1.1 * max(0, tl - t_m - 0.7)) * math.sin(2 * math.pi * 0.7 * max(0, tl - t_m - 0.7))
        piv = 1200.0
        art = (f'<g transform="translate(120 {-piv:.1f}) rotate({sw:.2f}) translate(-120 {piv:.1f})">'
               f'<line x1="120" y1="{-z - 84:.1f}" x2="120" y2="{-piv:.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
               f'<circle cx="120" cy="{-z - 84:.1f}" r="5" fill="none" stroke="{BRASS_D}" stroke-width="2.4"/>'
               f'<g transform="translate(120 {-z:.1f})">{medal_art()}</g></g>')
        fplace(F, -260.0, art, al)
    piece(F, 560, 30, 134, 110, two_scientists(), SCI_SIL, al, theta=pull(tl, max(FLIP, c.at("discovery") - 0.3), 0.65),
          scale=1.9, lift=110, stalk=True)
    t_spin = c.at("answer", 1) - 0.9
    spin_tag(F, -170.0, -190, 640, "?", "!", ease_io(prog(tl, t_spin, t_spin + 0.8)), al)


STAGES = [sc1, sc2, sc3, sc4, sc5, sc6]


def stage(k, F, tl, al, c):
    STAGES[k](F, tl, al, c)


def peek(F, t):
    """Before the book tips over, a paper pigeon pokes its head out of the pages."""
    if t >= 0.7:
        return
    out = 150 * back(prog(t, 0.0, 0.18), 1.4) * (1 - smooth(prog(t, 0.5, 0.66)))
    if out < 0.5:
        return
    bob = 5 * math.sin(2 * math.pi * 1.8 * t)
    cx, cz = CWV / 2 - 110 + out, 560 + bob
    art = (f'<clipPath id="peekP"><rect x="{CWV / 2}" y="-2000" width="600" height="4000"/></clipPath><g clip-path="url(#peekP)">'
           f'<g transform="translate({cx:.1f} {-cz:.1f}) scale(1.6) translate(-48 -36)">{pigeon_art(bob=bob * 0.3)}</g></g>')
    F.add(place((0, NEAR - 45, 0), (1, 0, 0), (0, 0, -1), art))
