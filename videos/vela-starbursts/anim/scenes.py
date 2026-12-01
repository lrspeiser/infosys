"""THE WRONG FLASH. Six mechanically animated spreads on the shared book rig."""
import math

from series.popup import fh, s1, v, vf
from scene1 import BRASS, BRASS_D, HEAD, INK, RED, back, ease_io, lerp, place, prog, smooth
from vertical import CWV, PWV
from vscene1 import NEAR


BLUE = "#2d526c"
COPPER = "#9b5941"
GOLD = "#f6d69a"
IVORY = "#efe4c5"
RAIL = "#a88548"
DEFS = """<defs>
  <linearGradient id="velaFacet" x2="0.8" y2="1">
    <stop stop-color="#e7c792"/><stop offset="0.46" stop-color="#b87a52"/><stop offset="1" stop-color="#663c37"/>
  </linearGradient>
  <radialGradient id="velaStar" cx="0.38" cy="0.38" r="0.68">
    <stop stop-color="#fff0bf"/><stop offset="0.55" stop-color="#e2a85e"/><stop offset="1" stop-color="#a95137"/>
  </radialGradient>
  <radialGradient id="velaBlueStar" cx="0.38" cy="0.33" r="0.72">
    <stop stop-color="#e5e8f7"/><stop offset="0.55" stop-color="#829aaf"/><stop offset="1" stop-color="#494e73"/>
  </radialGradient>
</defs>"""

ENTRIES = [
    ("VELA,", " n.", ["A series of American satellites first launched in 1963",
                     "to help verify a treaty limiting nuclear tests. Identical",
                     "satellites flew in pairs on opposite sides of an orbit."]),
    ("JULY 2, 1967", "", ["Two Vela 4 spacecraft recorded the same unusual flash.",
                            "Their records contain the first known detection of a",
                            "gamma-ray burst. Researchers found it in archived data."]),
    ("TIME OF ARRIVAL", "", ["Light travels at a finite speed. Light from one burst",
                              "reaches separated satellites at slightly different times.",
                              "Comparing those delays helps constrain its direction."]),
    ("COSMIC ORIGIN", "", ["Klebesadel, Strong and Olson reported sixteen bursts in 1973.",
                            "The directions they measured ruled out Earth and the Sun.",
                            "The sixteen events came from later Vela observations."]),
    ("GAMMA-RAY BURST,", " n.", ["A brief flash of extremely high-energy light. Some occur",
                                   "when massive stars collapse, others when dense stellar",
                                   "remnants merge. A jet can point toward a detector."]),
    ("SWIFT OBSERVATORY", "", ["Launched in 2004 to detect gamma-ray bursts, turn quickly",
                                "to face them, and record the fading afterglow with its",
                                "X-ray and ultraviolet/optical telescopes."]),
]


def backdrop(k):
    art = vf.plate(("night", "night", "night", "night", "space", "space")[k], 400 + k)
    if k == 3:
        art += ('<path d="M27,902 L102,866 167,875 235,841 325,855 410,813 509,829 '
                '578,800 680,826 788,796 788,1010 H27 Z" fill="#74505c" opacity=".75"/>')
    if k in (4, 5):
        art += (f'<ellipse cx="{PWV * .48}" cy="590" rx="300" ry="110" transform="rotate(-33 {PWV * .48} 590)" '
                'fill="#a07b94" opacity=".18" filter="url(#soft)"/>')
    return art


def floor(k):
    return vf.floor_art(ENTRIES[k], 420 + k)


def disc(x, y, r, fill, stroke=INK, width=1.4):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def label(x, y, text, size=20, color=INK):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{HEAD}" font-size="{size}" '
            f'font-weight="bold" letter-spacing="2" fill="{color}">{text}</text>')


def rivet(x, y, r=5):
    return disc(x, y, r, BRASS, BRASS_D) + disc(x - r * .22, y - r * .25, r * .26, GOLD, "none")


def cut(outline, fill):
    return (f'<path d="{outline}" fill="{fill}" stroke="{IVORY}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="{outline}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')


def track(path, width=7):
    return (f'<path d="{path}" fill="none" stroke="#392f30" stroke-width="{width + 3}" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="{RAIL}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="{GOLD}" stroke-width="1.2" stroke-linecap="round"/>')


def hang(F, depth, x, z, art, al, *, size=1.0, angle=0, anchor=28):
    y = -z - anchor * size
    wire = f'<path d="M{x:.1f},{y:.1f} V-1700" fill="none" stroke="#211e20" stroke-width="2.4"/>'
    wire += f'<path d="M{x - .7:.1f},{y:.1f} V-1700" fill="none" stroke="{GOLD}" stroke-width=".8" opacity=".65"/>'
    vf.fplace(F, -depth, wire + rivet(x, y, 4)
              + f'<g transform="translate({x:.1f} {-z:.1f}) rotate({angle:.2f}) scale({size:.3f})">{art}</g>', al)


def vela(lit=0.0):
    """Faceted Vela bus with triangular solar cell panels, drawn as copper-ink paper."""
    outer = "M-28,-56 L31,-54 60,-18 55,30 22,55 -29,52 -58,18 -55,-25 Z"
    panels = [
        ("M-28,-56 L31,-54 4,-12 Z", "#dba873"),
        ("M-28,-56 L4,-12 -55,-25 Z", "#996458"),
        ("M-55,-25 L4,-12 -58,18 Z", "#395567"),
        ("M-58,18 L4,-12 -29,52 Z", "#7c5449"),
        ("M-29,52 L4,-12 22,55 Z", "#304656"),
        ("M22,55 L4,-12 55,30 Z", "#59707a"),
        ("M55,30 L4,-12 60,-18 Z", "#3d5260"),
        ("M60,-18 L4,-12 31,-54 Z", "#5b7182"),
    ]
    body = [f'<path d="M-36,-34 L-61,-66 M37,-42 L58,-69 M-40,38 L-72,59 M46,17 L77,29" '
            f'fill="none" stroke="{IVORY}" stroke-width="4" stroke-linecap="round"/>',
            cut(outer, "url(#velaFacet)")]
    for path, color in panels:
        body.append(f'<path d="{path}" fill="{color}" stroke="#382e30" stroke-width="1.5"/>'
                    f'<path d="{path}" fill="url(#hatch)" opacity=".42"/>')
    body.append('<path d="M-48,-20 L-13,-13 M-49,-12 L-23,-7 M-49,-4 L-29,1 M-17,36 L1,10 '
                'M-8,42 L7,18 M37,33 L22,4 M43,27 L28,4 M40,-28 L23,-16 M46,-22 L34,-15" '
                'fill="none" stroke="#d8cfb7" stroke-width="1.1" opacity=".78"/>')
    body += [rivet(x, y, 3.4) for x, y in ((-49, -19), (27, -46), (51, -13), (15, 46), (-22, 44))]
    body += [disc(4, -12, 11, COPPER), disc(4, -12, 7, "#493533"),
             f'<g opacity="{lit:.3f}">{disc(4, -12, 7, GOLD, "none")}</g>']
    return "".join(body)


def ray_star(radius, stretch=1.0):
    r = radius
    return (f'M0,{-r} Q{r*.11},{-r*.15} {r*stretch},0 Q{r*.11},{r*.15} 0,{r} '
            f'Q{-r*.11},{r*.15} {-r*stretch},0 Q{-r*.11},{-r*.15} 0,{-r} Z')


def flash(opening, radius=57):
    # The two scored halves unfold around a single brass eyelet.
    opening = max(.025, opening)
    d = ray_star(radius, .82)
    return (f'<g transform="scale({opening:.3f} 1)">{cut(d, GOLD)}'
            f'<path d="M0,{-radius} V{radius} M{-radius*.82},0 H{radius*.82}" '
            f'stroke="{RAIL}" stroke-width="1.1" fill="none"/>{rivet(0, 0, 4)}</g>')


def earth(F, opening, depth, height):
    art, outline = v.earth_arc(756, height)
    vf.piece(F, depth, -378, 756, height, art, outline, opening,
             struts=((-351, height * .48), (351, height * .49)))


def recorder(revealed, display_on):
    """A freestanding ink recorder and a continuous strip running through two brass rollers."""
    outline = "M4,157 V51 L31,19 H284 L309,47 V157 H292 L281,189 H263 L274,157 H42 L34,189 H17 L24,157 Z"
    body = [cut(outline, "#745446"),
            f'<path d="M6,51 H308 L284,19 H31 Z" fill="#ab8a69" stroke="{INK}" stroke-width="1.6"/>',
            f'<path d="M4,51 H309 V156 H4 Z" fill="#493e3b" stroke="{INK}" stroke-width="1.5"/>',
            '<path d="M13,57 H299 V147 H13 Z" fill="url(#hatch)" opacity=".34"/>',
            f'<path d="M17,66 H231 V137 H17 Z" fill="#2d2929" stroke="{RAIL}" stroke-width="2"/>']
    clip = fh.uid("vr")
    body.append(f'<clipPath id="{clip}"><path d="M20,71 H229 V132 H20 Z"/></clipPath>'
                f'<g clip-path="url(#{clip})"><g transform="translate({-124 * revealed:.1f} 0)">'
                '<path d="M3,74 H360 V129 H3 Z" fill="#e7dbb8"/>'
                '<path d="M3,86 H360 M3,98 H360 M3,112 H360" stroke="#b3a27e" stroke-width="1"/>')
    for x in range(9, 360, 9):
        body.append(f'<path d="M{x},75 v54" stroke="#b3a27e" stroke-width=".7"/>')
    body.append(
        f'<path d="M6,113 h28 l7,-1 5,1 8,-1 h76 l7,-1 4,-22 5,-10 5,19 4,9 7,-12 5,-6 5,13 '
        f'8,7 15,2 7,-3 15,3 h43 l4,-25 6,12 5,9 h17 l7,-15 7,9 h9 l3,-11 8,20 h36" '
        f'fill="none" stroke="{RED}" stroke-width="2.8" stroke-linejoin="round"/></g></g>'
    )
    for x in (21, 228):
        body.append(f'<path d="M{x},65 V135" stroke="{BRASS_D}" stroke-width="8"/>'
                    f'<path d="M{x - 1},66 V134" stroke="{BRASS}" stroke-width="3"/>'
                    + rivet(x, 68, 5) + rivet(x, 134, 5))
    body += [disc(270, 85, 13, "#201e1d", RAIL), disc(270, 85, 7, GOLD if display_on else "#613f37"),
             rivet(258, 120, 6), rivet(281, 120, 6)]
    return "".join(body), outline


def clock(angle, name, on):
    outline = "M68,4 A60,60 0 0 1 119,99 L130,126 119,137 H17 L6,126 17,99 A60,60 0 0 1 68,4 Z"
    art = [cut(outline, "#8d6845"), disc(68, 64, 55, BRASS, BRASS_D, 2.1),
           disc(68, 64, 47, "#f0e1bd")]
    for i in range(24):
        a = i * math.pi / 12
        r = 35 if i % 6 == 0 else 40
        art.append(f'<path d="M{68 + r * math.sin(a):.1f},{64 - r * math.cos(a):.1f} '
                   f'L{68 + 44 * math.sin(a):.1f},{64 - 44 * math.cos(a):.1f}" stroke="{INK}" stroke-width="1.4"/>')
    art.append(f'<path d="M67,73 L64,61 68,24 72,61 Z" transform="rotate({angle:.2f} 68 64)" '
               f'fill="{RED}" stroke="{INK}" stroke-width="1"/>{rivet(68, 64, 4)}')
    art.append(f'<path d="M27,110 H109 V132 H27 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1"/>'
               + rivet(19, 121, 5) + rivet(117, 121, 5)
               + label(68, 126, name, 15, RED if on else "#786a59"))
    return "".join(art), outline


def mesa():
    outline = "M0,174 L24,113 75,105 123,68 187,65 215,31 404,27 442,53 532,57 583,92 640,101 718,153 770,143 V174 Z"
    return (cut(outline, "#9c6760") +
            f'<path d="M3,172 L96,136 140,116 282,107 309,90 453,95 558,128 680,158 770,149 V174 Z" '
            f'fill="#76524e" stroke="{INK}" stroke-width="1.3"/>'
            f'<path d="{outline}" fill="url(#hatch)" opacity=".38"/>'
            '<path d="M184,67 L388,59 435,75 522,79 M60,121 L130,104 218,100 260,76 404,74 '
            'M133,138 L245,130 287,117 366,115 M487,119 L603,150 671,158" '
            'stroke="#e6b993" stroke-width="2" opacity=".68" fill="none"/>', outline)


def lab():
    outline = "M3,119 V55 H108 V30 L176,6 249,38 V119 Z"
    body = [cut(outline, "#b08a69"),
            f'<path d="M102,39 L177,10 248,37 223,49 174,29 116,49 Z" fill="#764438" stroke="{INK}"/>',
            f'<path d="M168,47 L224,26 V118 H168 Z" fill="#8b6353" stroke="{INK}"/>',
            f'<path d="{outline}" fill="url(#hatch)" opacity=".28"/>']
    for x in (13, 36, 59, 82, 114, 139, 185, 209):
        body.append(f'<path d="M{x},78 h14 v18 h-14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="1.3"/>'
                    f'<path d="M{x + 7},78 v18 M{x},85 h14" stroke="{INK}" stroke-width=".9"/>')
    body.append(f'<path d="M144,101 H160 V118 H144 Z" fill="#4b3731" stroke="{INK}"/>')
    return "".join(body), outline


def journal(opening, display):
    outline = "M3,169 V153 H26 L14,63 152,16 276,30 292,143 273,169 Z"
    right_page = "M153,24 L265,39 280,140 163,125 Z"
    art = [cut(outline, "#896748"),
           f'<path d="M13,54 L153,24 165,131 30,154 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"/>',
           cut(right_page, "#f2e7cb"),
           f'<path d="M153,24 L163,125" stroke="{RAIL}" stroke-width="3"/>',
           '<path d="M37,100 L145,77 M38,108 L140,86 M40,116 L142,94 M42,125 L143,102" '
           'stroke="#948268" stroke-width="1.5"/>',
           f'<g transform="rotate(-11 86 77)">{label(86, 78, "ApJ LETTERS", 13)}'
           f'{label(86, 94, "1973", 15, RED)}</g>']
    for row in range(4):
        for col in range(4):
            x = 176 + 24 * col + 3 * row
            y = 53 + 17 * row + 3 * col
            art.append(f'<path d="{ray_star(6)}" transform="translate({x} {y})" '
                       f'fill="{COPPER if display else "#b7a986"}" stroke="{RAIL}"/>')
    # Scored hinge. Its outside passes across the plate before lying open on the left.
    tilt = math.cos(math.pi * opening)
    art.append(f'<g transform="translate(155 26) scale({tilt:.3f} 1)">'
               f'<path d="M0,0 L112,14 122,112 10,100 Z" fill="#a07155" stroke="{INK}" stroke-width="1.8"/>'
               '<path d="M12,18 L100,28 109,98 20,89 Z" fill="url(#hatch)" opacity=".48"/></g>')
    return "".join(art) + rivet(155, 26, 4) + rivet(165, 126, 4), outline


def orb(radius, fill):
    clip = fh.uid("orb")
    return (disc(0, 0, radius + 2, IVORY) + disc(0, 0, radius, fill)
            + f'<clipPath id="{clip}"><circle r="{radius}"/></clipPath>'
            f'<g clip-path="url(#{clip})"><rect x="{-radius}" y="{-radius}" width="{2*radius}" height="{2*radius}" '
            f'fill="url(#hatch)" opacity=".55"/>'
            f'<path d="M{-radius*.78},{radius*.37} q{radius*.8},{-radius*.62} {radius*1.7},{-radius*.22} '
            f'M{-radius*.71},{radius*.59} q{radius*.8},{-radius*.55} {radius*1.7},{-radius*.15}" '
            f'fill="none" stroke="{IVORY}" stroke-width="1.4" opacity=".55"/></g>')


def jet(fraction, reach):
    """Each coloured paper plume grows along the brass slider fixed across the core."""
    length = max(.1, reach * fraction)
    art = [track(f"M0,{-reach-12} V{reach+12}", 3)]
    for sign in (-1, 1):
        art.append(f'<g transform="scale(1 {sign})">')
        art.append(cut(f"M-8,0 Q-11,{-length*.49} -19,{-length} Q0,{-length*.87} 19,{-length} Q11,{-length*.49} 8,0 Z",
                       "#e3b979"))
        art.append(f'<path d="M0,0 V{-length*.91:.1f}" stroke="#fff2cd" stroke-width="3"/>'
                   + rivet(0, -length, 3) + "</g>")
    return "".join(art)


def collapse(contract, plume):
    """A scored star connected to eight brass radial slides."""
    art = []
    for i in range(8):
        a = i * math.pi / 4
        x, y = math.cos(a) * 115, math.sin(a) * 115
        art += [track(f"M0,0 L{x:.1f},{y:.1f}", 3.5), rivet(x, y, 4)]
    points = []
    for i in range(32):
        a = i * math.pi / 16
        r = (92 if i % 2 == 0 else 65) * (1 - .67 * contract)
        points.append(f"{math.cos(a) * r:.1f},{math.sin(a) * r:.1f}")
    outline = "M" + " L".join(points) + " Z"
    art += [cut(outline, "url(#velaStar)"), f'<path d="{outline}" fill="url(#hatch)" opacity=".37"/>',
            orb(lerp(38, 18, contract), "url(#velaStar)")]
    for i in range(8):
        a = i * math.pi / 4
        r = 76 * (1 - .67 * contract)
        art.append(rivet(math.cos(a) * r, math.sin(a) * r, 3))
    if plume > .001:
        art.append(f'<g transform="rotate(52)">{jet(plume, 145)}</g>')
    art.append(rivet(0, 0, 5))
    return "".join(art)


def merger(turn, plume):
    """Two disks mounted on a paired crank, advancing toward the same pivot."""
    angle = -24 + 330 * turn
    radius = lerp(96, 3, turn)
    path = "M-120,0 A120,64 0 1 0 120,0 A120,64 0 1 0 -120,0"
    art = [track(path, 5), rivet(-120, 0), rivet(120, 0)]
    if turn < .97:
        for sign in (-1, 1):
            a = math.radians(angle)
            x, y = sign * radius * math.cos(a), sign * radius * .58 * math.sin(a)
            art += [track(f"M0,0 L{x:.1f},{y:.1f}", 5),
                    f'<g transform="translate({x:.1f} {y:.1f})">{orb(35, "url(#velaBlueStar)")}{rivet(0, 0, 4)}</g>']
    core_radius = max(.1, 26 * smooth(prog(turn, .67, 1)))
    art.append(orb(core_radius, "url(#velaBlueStar)"))
    if plume > .001:
        art.append(f'<g transform="rotate(-53)">{jet(plume, 110)}</g>')
    art.append(rivet(0, 0, 5))
    return "".join(art)


def swift(wings, angle):
    outline = "M74,167 V141 L54,117 H0 V80 H50 L61,66 V43 L84,42 V18 L114,8 150,23 V57 L176,71 L179,82 H230 V120 H178 L160,141 V167 Z"
    body = [track("M60,162 H168", 5),
            f'<path d="M78,139 L69,167 M154,139 L163,167" stroke="{RAIL}" stroke-width="6"/>',
            f'<g transform="rotate({angle:.2f} 112 135)">']
    for sign in (-1, 1):
        wing = "M31,0 H106 L115,12 V41 H31 Z"
        body.append(f'<g transform="translate(112 79) scale({sign * max(.04, wings):.3f} 1)">'
                    + cut(wing, BLUE) +
                    '<path d="M40,1 V40 M53,1 V40 M66,1 V40 M79,1 V40 M92,1 V40 M104,1 V40 M32,13 H113 M32,26 H114" '
                    'stroke="#a4b2b6" stroke-width="1.2" opacity=".76"/>'
                    f'<path d="M40,4 H101 V38 H40 Z" fill="url(#hatch)" opacity=".48"/></g>')
    body.append(cut("M49,68 L85,53 146,53 170,71 V128 L148,143 H79 L53,128 Z", "#b88b57"))
    body.append(f'<path d="M49,68 L79,83 H146 L170,71 M79,83 V143 M146,83 V141 M44,99 H56 M167,99 H183" '
                f'fill="none" stroke="{INK}" stroke-width="2"/>'
                '<path d="M82,87 H143 V141 H82 Z" fill="url(#hatch)" opacity=".42"/>')
    body.append(cut("M81,58 V25 L110,9 150,22 V59 L123,71 Z", "#c6a173"))
    body.append(f'<path d="M81,25 L122,40 150,22 M122,40 V71" stroke="{INK}" stroke-width="1.4" fill="none"/>'
                f'<ellipse cx="114" cy="24" rx="19" ry="7" fill="#344350" stroke="{INK}" stroke-width="1.3"/>'
                + rivet(59, 94, 5) + rivet(167, 94, 5) + "</g>" + rivet(112, 135, 6))
    return "".join(body), outline


def dish():
    outline = "M4,23 Q65,88 131,4 Q125,84 87,99 L104,142 H89 L70,110 44,142 H27 L60,91 Q11,66 4,23 Z"
    return (cut(outline, "#b0aa9b")
            + f'<path d="M4,23 Q65,88 131,4 Q111,86 71,91 Q29,75 4,23 Z" fill="#d6ccb3" stroke="{INK}"/>'
            + '<path d="M17,37 Q71,90 123,24 M36,57 Q74,85 111,49 M68,82 L61,31 M35,55 L61,31 L105,41" '
              'stroke="#786c5a" stroke-width="1.7" fill="none"/>'
            + rivet(61, 31, 4) + rivet(70, 91, 5), outline)


def sc1(F, tl, al, c):
    earth(F, al, 256, 395)
    clouds, outline = v.cloud_bank(760, 250, 97)
    vf.piece(F, 326, -380, 760, 250, clouds, outline, al, struts=((-360, 113), (360, 111)))
    vf.vbanner(F, "VELA · 1960s", tl, 2.35, al, zc=860)
    orbit_start = max(2.55, c.at("orbit") - .15)
    orbit = ease_io(prog(tl, orbit_start, orbit_start + 2.25))
    rx, rz, tilt = 261, 109, math.radians(-17)
    oval = f"M{-rx},0 A{rx},{rz} 0 1 0 {rx},0 A{rx},{rz} 0 1 0 {-rx},0"
    vf.fplace(F, -285,
              f'<g transform="translate(-25 -589) rotate(-17)">{track(oval, 4)}'
              f'{rivet(-rx, 0)}{rivet(rx, 0)}{rivet(0, -rz)}{rivet(0, rz)}</g>', al)
    light_time = c.at("picked")
    for i in range(2):
        a = .34 + 1.02 * orbit + i * math.pi
        px, py = rx * math.cos(a), rz * math.sin(a)
        x = -25 + px * math.cos(tilt) - py * math.sin(tilt)
        z = 589 - px * math.sin(tilt) - py * math.cos(tilt)
        flare = smooth(prog(tl, light_time, light_time + .28)) if i == 1 else 0
        vf.fplace(F, -291,
                  f'<g transform="translate({x:.1f} {-z:.1f})">'
                  f'{track("M0,0 l-17,-28", 4)}{rivet(0, 0, 7)}'
                  f'<g transform="translate(-17 -28) rotate({-12+42*orbit:.1f}) scale({.98 if i else .73})">'
                  f'{vela(flare)}</g></g>', al)
        if flare > 0:
            hang(F, 224, x + 123, z + 75, flash(flare), al, size=.78, anchor=49)


def sc2(F, tl, al, c):
    vf.vbanner(F, "JULY 2, 1967", tl, .75, al, zc=874)
    flash_time = c.at("flash")
    open_star = smooth(prog(tl, flash_time - .12, flash_time + .34))
    for x, z, scale, lag in ((-217, 625, 1.18, .12), (148, 639, 1.0, .25)):
        lamp = smooth(prog(tl, flash_time + lag, flash_time + lag + .16))
        hang(F, 244, x, z, vela(lamp), al, size=scale, angle=x / 20, anchor=54)
    hang(F, 124, -40, 718, flash(open_star, 67), al, anchor=67)
    start = c.at("gamma")
    first = .48 * ease_io(prog(tl, start - .16, start + 1.25))
    next_flashes = .52 * ease_io(prog(tl, c.at("later") - .6, c.at("later") + .6))
    art, outline = recorder(first + next_flashes, tl > flash_time)
    rise = max(vf.FLIP, c.at("recorded") - .42)
    angle = v.OPEN * ease_io(prog(tl, rise, rise + .6))
    if 0 < angle < 70:
        # Keep the face hidden while it is edge-on beneath the caption strip.
        opacity = smooth(prog(angle, 42, 70))
        art = f'<g opacity="{opacity:.3f}">{art}</g>'
    pos = vf.piece(F, 580, -223, 313, 190, art, outline, al, scale=1.25, lift=251, stalk=True,
                   theta=angle)
    if tl >= start and al > 90:
        s1.wire3d(F, [(-219, -244, 570), (-216, -395, 494), pos(34, 46)], width=2.2, depth_bias=.1)
        s1.wire3d(F, [(150, -244, 592), (167, -386, 492), pos(286, 45)], width=2.2, depth_bias=.1)


def sc3(F, tl, al, c):
    slope = -.30
    points = [(-214, 662), (140, 573)]
    move_start = max(.85, c.at("flash") + .17)
    move_end = c.at("another") + .30
    offset = lerp(-884, -485, ease_io(prog(tl, move_start, move_end)))
    bounds = (-338, 272)
    marks = [offset + slope * x for x in bounds]
    plane = (f'M{bounds[0]},{marks[0]:.1f} L{bounds[1]},{marks[1]:.1f} v17 '
             f'L{bounds[0]},{marks[0]+17:.1f} Z')
    vf.fplace(F, -121,
              "".join(track(f"M{x},-955 v575", 3.2) + rivet(x, -889, 4) + rivet(x, -404, 4) for x in bounds)
              + f'<path d="{plane}" fill="#f4d490" stroke="#fff0c6" stroke-width="2"/>'
              + f'<path d="{plane}" fill="url(#hatch)" opacity=".38"/>'
              + "".join(rivet(x, y + 8, 5) for x, y in zip(bounds, marks)), al)

    for i, (x, z) in enumerate(points):
        intercept = -z - slope * x
        # The moving strip and each hand use the same geometric crossing.
        lamp = smooth(prog(offset, intercept - 6, intercept + 6))
        flick = (min(offset, intercept) + 884) * .46 - 48
        hang(F, 180, x, z, vela(lamp), al, size=.75, angle=-11 + 21 * i, anchor=52)
        art, outline = clock(flick, ("FIRST", "LATER")[i], lamp > .5)
        dial = vf.piece(F, 504 + 73 * i, x - 81, 137, 138, art, outline, al, scale=1.14, lift=302 - 62 * i,
                        stalk=True)
        if al > 90:
            s1.wire3d(F, [(x, -180, z - 31), (x + 15, -317 - 34 * i, z - 124), dial(68, 27)],
                      width=2.3, depth_bias=.1)
    swing = ease_io(prog(tl, c.at("direction") - .1, c.at("direction") + .53))
    if swing > 0:
        arrow = "M-11,4 L-11,-108 H-31 L0,-146 32,-108 H11 V4 Z"
        art = (f'<g transform="translate(-35 -672) rotate({lerp(78, -17, swing):.2f})">'
               f'<g opacity="{swing:.3f}">{cut(arrow, "#ac5241")}'
               f'<path d="M0,0 V-118" stroke="{GOLD}" stroke-width="2"/>{rivet(0, 0, 8)}</g></g>')
        vf.fplace(F, -240, art, al)
    vf.vbanner(F, "ARRIVAL TIMES", tl, .72, al, zc=885)


def sc4(F, tl, al, c):
    vf.vbanner(F, "LOS ALAMOS · 1973", tl, .71, al, zc=855)
    art, outline = mesa()
    vf.piece(F, 125, -385, 770, 174, art, outline, al, lift=205, struts=((-324, 270), (313, 251)), stalk=True)
    art, outline = lab()
    vf.piece(F, 260, -343, 250, 120, art, outline, al, scale=1.0, lift=325, stalk=True)
    hang(F, 125, -239, 634, orb(42, "url(#oceanG)")
         + '<path d="M-30,-19 L-20,-29 -4,-26 5,-15 -2,-10 -5,3 -14,6 -9,17 -17,28 -21,10 -28,-2 Z"'
           ' fill="#9ba77c" stroke="#283a36" stroke-width="1.2"/>', al, anchor=39)
    hang(F, 160, 215, 635, orb(44, "url(#velaStar)"), al, anchor=42)
    reveal = ease_io(prog(tl, c.at("Sun") - .22, c.at("Sun") + .47))
    hang(F, 188, lerp(65, -38, reveal), lerp(853, 692, reveal), flash(reveal, 68), al, anchor=67)

    silhouette = "M25,24 Q37,12 47,26 V43 L53,53 52,87 H47 V109 H39 V87 H34 V109 H24 V86 H19 L21,48 25,43 Z"
    pointing_arm = " M46,49 L58,12 64,7 65,21 55,51 Z"
    people = [(-355, "#565c61", "map", True, "Klebesadel"),
              (-245, "#81725a", "point", False, "Strong"),
              (-133, "#5a6767", "standing", True, "Olson")]
    for i, (x, coat, pose, glasses, name) in enumerate(people):
        ink = fh.person(36, coat, pose, glasses=glasses, bald=i == 0)
        outline = silhouette + (pointing_arm if pose == "point" else "")
        vf.piece(F, 555 + i * 8, x, 70, 110, ink, outline, al, scale=1.23, lift=267, stalk=True,
                 theta=vf.pull(tl, max(.7, c.at(name) - .24), .43))
    opened = ease_io(prog(tl, c.at("reported") - .12, c.at("reported") + .54))
    art, outline = journal(opened, tl >= c.at("sixteen"))
    vf.piece(F, 623, -40, 294, 169, art, outline, al, scale=1.11, lift=248, stalk=True,
             theta=vf.pull(tl, c.at("seventy-three") - .25))


def sc5(F, tl, al, c):
    vf.vbanner(F, "TWO KINDS OF BURST", tl, .70, al, zc=873)
    contract = ease_io(prog(tl, c.at("collapsing") - .28, c.at("collapsing") + .55))
    turn = ease_io(prog(tl, c.at("spiral") - .34, c.at("together") + .55))
    jets = ease_io(prog(tl, c.at("jets") - .12, c.at("jets") + .59))
    hang(F, 242, -140, 636, collapse(contract, jets), al, size=1.16, anchor=116)
    hang(F, 359, 102, 404, merger(turn, jets), al, size=1.17, anchor=64)
    for x, z, name, time in ((130, 658, "STAR COLLAPSE", c.at("collapsing")),
                              (-202, 430, "NEUTRON STAR MERGER", c.at("spiral"))):
        slide = ease_io(prog(tl, time - .28, time + .32))
        dst = lerp(1070, z, slide)
        if slide > 0:
            hang(F, 268, x, dst, fh.paper_tag(name, 21, INK, italic=False), al, anchor=14)


def sc6(F, tl, al, c):
    earth(F, al, 126, 268)
    vf.vbanner(F, "FROM VELA TO SWIFT", tl, .71, al, zc=863)
    hang(F, 167, -229, 561, vela(), al, size=.67, angle=-15, anchor=55)
    event = c.at("Swift")
    chase = c.at("chase")
    steer = ease_io(prog(tl, chase - .1, chase + .66))
    wings = ease_io(prog(tl, event - .27, event + .66))
    art, outline = swift(wings, 32 * steer)
    satellite = vf.piece(F, 362, -145, 230, 167, art, outline, al, scale=1.52, lift=320,
                         stalk=True, theta=vf.pull(tl, event - .36, .67))
    art, outline = dish()
    vf.piece(F, 601, -278, 135, 143, art, outline, al, lift=218, stalk=True)
    glint = .14 + .86 * ease_io(prog(tl, c.at("flashes") - .25, c.at("flashes") + .38))
    hang(F, 164, 163, 719, flash(glint, 62), al, anchor=60)
    if steer > .01 and al > 90:
        angle = math.radians(32 * steer)
        dx, dy = 2, -111
        tip = satellite(112 + math.cos(angle) * dx - math.sin(angle) * dy,
                        135 + math.sin(angle) * dx + math.cos(angle) * dy)
        burst = (163, -164, 719)
        end = tuple(lerp(a, b, steer) for a, b in zip(tip, burst))
        s1.wire3d(F, [tip, end], width=2.3, depth_bias=.1)


STAGES = (sc1, sc2, sc3, sc4, sc5, sc6)


def stage(k, frame, time, opening, cue):
    STAGES[k](frame, time, opening, cue)


def peek(F, t):
    """The same folded Vela model peeks from the front edge on a paper pull-strip."""
    if not 0 < t < .68:
        return
    edge = CWV / 2
    travel = 118 * back(prog(t, 0, .19), 1.35) * (1 - smooth(prog(t, .48, .68)))
    if travel < 1:
        return
    x = edge - 81 + travel
    art = (f'<clipPath id="velaPeek"><path d="M{edge},-1000 H800 V0 H{edge} Z"/></clipPath>'
           f'<g clip-path="url(#velaPeek)">'
           f'<path d="M{edge-21},-517 H{x:.1f} V-499 H{edge-21} Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.3"/>'
           f'<g transform="translate({x:.1f} -516) rotate(18) scale(.82)">{vela()}</g></g>')
    F.add(place((0, NEAR - 45, 0), (1, 0, 0), (0, 0, -1), art))
