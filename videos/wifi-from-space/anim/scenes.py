"""THE ECHO PROBLEM. Six paper spreads about signals taking different paths."""
import math
import random

from series.popup import fh, v, vf
from scene1 import BRASS, BRASS_D, HEAD, INK, RED, back, ease_io, lerp, place, prog, smooth
from vscene1 import NEAR


IVORY = "#eee0bc"
COPPER = "#a0523d"
AMBER = "#efc77d"
TEAL = "#547b7d"
DARK_TEAL = "#2a484a"
WALL = "#bfab82"
CWV = v.CWV

DEFS = """<defs>
  <linearGradient id="echoDish" x2=".78" y2="1">
    <stop stop-color="#efe1bf"/><stop offset=".52" stop-color="#c6c2ae"/><stop offset="1" stop-color="#7f8d8a"/>
  </linearGradient>
  <linearGradient id="echoRoom" x2=".8" y2="1">
    <stop stop-color="#667a6e"/><stop offset="1" stop-color="#9b9275"/>
  </linearGradient>
  <linearGradient id="echoConsole" x2=".8" y2="1">
    <stop stop-color="#857260"/><stop offset="1" stop-color="#4e423d"/>
  </linearGradient>
  <radialGradient id="echoPhosphor">
    <stop stop-color="#4d6e54"/><stop offset="1" stop-color="#243c36"/>
  </radialGradient>
  <radialGradient id="echoCopper">
    <stop stop-color="#4c2c31"/><stop offset=".6" stop-color="#f5b46a"/><stop offset="1" stop-color="#984d4b"/>
  </radialGradient>
</defs>"""

ENTRIES = (
    ("RADIO TELESCOPE,", " n.", ("A dish gathers weak radio waves and focuses them on",
                                 "a receiver. Astronomers use these signals to study",
                                 "objects and events they cannot see in visible light.")),
    ("RADIO BURST,", " n.", ("A short pulse of radio waves. In the 1970s, astronomers",
                             "looked for very brief flashes that might come from",
                             "hypothetical explosions of tiny black holes.")),
    ("MULTIPATH,", " n.", ("Radio waves reflect from surfaces. When copies of the",
                           "same signal travel along paths of different lengths,",
                           "they can reach the receiver at different times.")),
    ("PARALLEL CHANNELS", "", ("Divide the data among different frequencies. A longer",
                               "symbol on each channel makes the delayed copies less",
                               "likely to mask the next symbol.")),
    ("WIRELESS LAN,", " n.", ("A network that lets nearby computers exchange data",
                              "by radio. CSIRO's design for indoor communication",
                              "received U.S. patent 5,487,069 in 1996.")),
    ("WI-FI,", " n.", ("A family of standards for wireless networking. Fast",
                       "Wi-Fi draws on work in many labs, including CSIRO's",
                       "research into indoor radio echoes.")),
)


def floor(k):
    return vf.floor_art(ENTRIES[k], 530 + k)


def backdrop(k):
    if k < 2:
        return vf.plate(("space", "night")[k], 510 + k)
    if k in (3, 4):
        wall = "#364e4c" if k == 3 else "#4d6571"
        art = (f'<rect width="785" height="1050" fill="url(#pageR)"/>'
               f'<path d="M26,26 H759 V1024 H26 Z" fill="{wall}" stroke="{INK}" stroke-width="2"/>'
               '<path d="M26,367 H759 M26,674 H759 M26,816 H759" stroke="#c1c2ad" stroke-width="2" opacity=".25"/>'
               '<path d="M26,26 H759 V1024 H26 Z" fill="url(#hatchH)" opacity=".55"/>')
        if k == 4:
            art += ('<path d="M58,381 H287 V529 H58 Z M503,351 H720 V519 H503 Z" fill="#354853" '
                    'stroke="#677b80" stroke-width="5" opacity=".6"/>'
                    '<path d="M67,458 H280 M170,389 V524 M511,428 H710 M511,472 H710" '
                    'stroke="#839593" stroke-width="3" opacity=".42"/>')
        return art
    # The room is painted on the upright page. Window, curtain, furniture and transmitter are separate.
    art = [f'<rect width="785" height="1050" fill="url(#pageR)"/>'
           f'<path d="M26,26 H759 V1024 H26 Z" fill="url(#echoRoom)" stroke="{INK}" stroke-width="2"/>']
    for x in range(46, 749, 30):
        art.append(f'<path d="M{x},30 V930 M{x+5},30 V930" stroke="#ddd3aa" opacity=".14" stroke-width="1.3"/>')
        for y in range(45 + x % 48, 910, 85):
            art.append(f'<path d="M{x}, {y} q-9,12 0,24 q9,-12 0,-24 Z" fill="none" stroke="#c2c2a0" opacity=".23"/>')
    art.append(f'<path d="M29,918 H756 V1020 H29 Z" fill="#74684f" stroke="{INK}" stroke-width="2"/>'
               '<path d="M29,932 H756 M29,952 H756 M93,954 V1020 M162,954 V1020 M311,954 V1020 '
               'M475,954 V1020 M619,954 V1020 M707,954 V1020" stroke="#b3a177" stroke-width="1.5" opacity=".6"/>')
    if k == 5:
        art.append('<path d="M28,27 H752 V360 Q490,267 234,385 L28,428 Z" fill="url(#skyV)" opacity=".68"/>')
        rng = random.Random(561)
        for _ in range(85):
            art.append(disc(rng.randrange(39, 747), rng.randrange(37, 317), rng.uniform(.8, 2.2), IVORY, "none"))
    return "".join(art)


def disc(x, y, r, fill, stroke=INK, width=1.4):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def rivet(x, y, r=5):
    return disc(x, y, r, BRASS, BRASS_D) + disc(x - r * .24, y - r * .26, r * .26, AMBER, "none")


def cut(outline, fill):
    return (f'<path d="{outline}" fill="{fill}" stroke="{IVORY}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="{outline}" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')


def rail(path, width=6):
    return (f'<path d="{path}" fill="none" stroke="#3c2e28" stroke-width="{width+3}" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="#a9874c" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="#eed7a0" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"/>')


def label(x, y, text, size=22, fill=INK):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{HEAD}" font-size="{size}" '
            f'font-weight="bold" letter-spacing="1.4" fill="{fill}">{text}</text>')


def at(x, y, art, size=1, angle=0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.2f}) scale({size:.3f})">{art}</g>'


def hang(F, depth, x, z, art, al, anchor):
    y = -z - anchor
    wire = (f'<path d="M{x},{y:.1f} V-1700" stroke="#241e1b" stroke-width="2.5"/>'
            f'<path d="M{x+.7},{y:.1f} V-1700" stroke="{IVORY}" stroke-width=".8" opacity=".72"/>')
    vf.fplace(F, -depth, wire + rivet(x, y, 4) + at(x, -z, art), al)


def raised(tl, beginning, span=.56):
    return v.OPEN * ease_io(prog(tl, beginning, beginning + span))


# ================================================================ astronomy
DISH_H, DISH_W = 271, 284
DISH_SIL = "M2,171 Q121,205 229,20 L268,36 Q250,153 211,174 L231,268 H70 L97,183 Q48,188 2,171 Z"


def telescope(tilt=0):
    """Mesh reflector, focus boom and geared elevation trunnion."""
    mesh = "M3,142 Q145,174 257,18 Q235,125 166,166 Q90,205 3,142 Z"
    cid = fh.uid("mesh")
    pieces = [
        cut("M74,268 L90,251 121,251 144,171 167,171 203,249 223,249 237,268 Z", "#9a8070"),
        '<path d="M97,254 L178,205 190,233 130,249 149,195 196,248 M117,247 H210" '
        'fill="none" stroke="#5a4741" stroke-width="5" stroke-linejoin="round"/>',
        f'<g transform="rotate({tilt:.2f} 157 174)">',
        cut(mesh, "url(#echoDish)"),
        f'<clipPath id="{cid}"><path d="{mesh}"/></clipPath><g clip-path="url(#{cid})">',
        f'<path d="{mesh}" fill="url(#hatch)" opacity=".55"/>',
    ]
    for i in range(8):
        pieces.append(f'<path d="M{18+i*28},147 Q{67+i*28},{150-i*5} 255,28" fill="none" stroke="#777e73" stroke-width="1.45"/>')
    for i in (3, 16, 29, 44, 60):
        pieces.append(f'<path d="M4,{145+i} Q141,{182+i} 256,{28+i}" fill="none" stroke="#869085" stroke-width="1"/>')
    pieces += [
        '</g>',
        f'<path d="M15,145 L172,54 L199,104 M172,54 L235,61 M172,54 L145,67" stroke="{INK}" stroke-width="4" fill="none"/>',
        cut("M149,68 L163,47 177,49 176,64 158,75 Z", "#aa7960"),
        rivet(170, 55, 5), '</g>',
        disc(157, 174, 21, "#574d41"), rivet(157, 174, 14),
        f'<path d="M80,262 H229" stroke="{IVORY}" stroke-width="2"/>',
    ]
    return "".join(pieces)


def black_hole(glint):
    disk = "M-111,2 C-92,-33 -31,-48 37,-45 C95,-41 112,-25 112,-9 C94,21 30,40 -44,44 C-80,43 -112,26 -111,2 Z"
    marks = "".join(
        f'<ellipse rx="{r}" ry="{r*.34:.1f}" transform="rotate(-19)" fill="none" '
        f'stroke="{AMBER}" stroke-width="1" opacity=".6"/>'
        for r in (66, 80, 92, 101)
    )
    return (cut(disk, "url(#echoCopper)") + f'<path d="{disk}" fill="url(#hatch)" opacity=".32"/>'
            + marks + disc(0, -5, 31, "#241b26", "#c58252", 2)
            + f'<path d="M-31,-8 Q-42,-34 -14,-52 Q13,-65 32,-42" fill="none" stroke="{AMBER}" stroke-width="2"/>'
            + f'<path d="M1,-65 Q5,-11 74,-21 Q12,-11 7,40 Q0,0 -46,-9 Q-8,-7 1,-65 Z" '
              f'fill="{IVORY}" opacity="{.49*glint:.3f}"/>'
            + rivet(-84, 10, 3))


def gear(cx, cy, r, angle):
    points = []
    for i in range(48):
        a = i * math.pi / 24
        rr = r if i % 4 in (1, 2) else r * .82
        points.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x,y in points) + " Z"
    return (f'<g transform="rotate({angle:.1f} {cx} {cy})">{cut(d, "#ae8d54")}'
            + disc(cx,cy,r*.62,"#75583d",BRASS_D) + rivet(cx,cy,r*.27)
            + disc(cx+r*.44,cy,r*.11,IVORY) + "</g>")


def oscilloscope(roll):
    outline = "M1,156 V38 L30,14 H282 L308,38 V156 H291 L281,183 H260 L267,157 H44 L35,183 H13 L19,157 Z"
    d = fh.uid("oscope")
    art = [
        cut(outline, "url(#echoConsole)"),
        f'<path d="M1,38 H308 L282,14 H30 Z" fill="#a99273" stroke="{INK}" stroke-width="1.5"/>',
        f'<path d="M14,48 H225 V141 H14 Z" fill="#252b24" stroke="{INK}" stroke-width="2"/>',
        f'<path d="M22,54 H218 V135 H22 Z" fill="url(#echoPhosphor)" stroke="#b58d5c" stroke-width="2"/>',
        f'<clipPath id="{d}"><path d="M24,55 H216 V133 H24 Z"/></clipPath><g clip-path="url(#{d})">',
    ]
    for x in range(32,218,16):
        art.append(f'<path d="M{x},55 V134" stroke="#b8a071" stroke-width=".8" opacity=".38"/>')
    for y in range(62,134,15):
        art.append(f'<path d="M23,{y} H218" stroke="#b8a071" stroke-width=".8" opacity=".38"/>')
    rng = random.Random(193)
    trace = [(i,96+7*math.sin(.55*i)+rng.uniform(-11,11)) for i in range(20,450,4)]
    path = "M"+" L".join(f"{x},{y:.1f}" for x,y in trace)
    art += [f'<path transform="translate({-132*roll:.1f} 0)" d="{path}" stroke="#f6c477" stroke-width="2" fill="none"/>',
            f'<path d="M128,57 V133" stroke="{IVORY}" opacity=".7" stroke-dasharray="2 3"/>', '</g>',
            gear(267, 92, 25, 470*roll), rivet(265, 131), disc(246, 63, 5, AMBER), disc(287, 63, 5, TEAL)]
    return "".join(art), outline


# ================================================================ room
def window_art():
    outline = "M5,7 H249 V242 H262 V257 H-4 V242 H5 Z"
    art = [cut(outline, "#a88b64"),
           f'<path d="M23,24 H230 V239 H23 Z" fill="url(#skyV)" stroke="{INK}" stroke-width="3"/>',
           '<path d="M23,232 L60,165 103,182 135,138 183,160 231,105 V239 H23 Z" fill="#607970"/>',
           f'<path d="M125,24 V241 M22,116 H230" stroke="{INK}" stroke-width="13"/>',
           '<path d="M125,24 V241 M22,116 H230" stroke="#c4a77b" stroke-width="9"/>',
           cut("M2,5 H58 Q61,122 47,172 L55,234 H2 Z", "#86544d"),
           cut("M249,6 H197 Q193,121 214,172 L203,234 H249 Z", "#86544d")]
    for x in (12,27,43,206,223,239):
        art.append(f'<path d="M{x},11 L{x+3},166 {x-2},230" stroke="#c79275" stroke-width="2.4" fill="none"/>')
    return "".join(art), outline


def sofa():
    outline = ("M16,179 V74 Q17,53 42,55 L53,60 V33 Q53,12 84,10 H275 Q305,10 316,34 V61 "
               "Q340,47 356,74 V175 H338 L332,201 H314 L310,180 H68 L63,201 H43 L41,182 Z")
    art = [cut(outline, "#8a6053"),
           '<path d="M48,119 Q91,97 183,108 Q260,93 318,116 Q338,127 322,153 H56 Z" '
           f'fill="#bd8a66" stroke="{INK}" stroke-width="1.8"/>',
           f'<path d="{outline}" fill="url(#hatch)" opacity=".42"/>',
           f'<path d="M49,66 Q53,105 62,136 M317,63 Q320,89 312,130 M181,22 V105 M181,121 V153 '
           f'M26,172 H347" fill="none" stroke="{INK}" stroke-width="2"/>']
    for x in (82,275):
        art.append(at(x,56,cut("M-26,-25 L23,-24 26,26 -27,27 Z","#d0b37a"),angle=-8 if x<100 else 8))
    return "".join(art), outline


def table(w, h):
    outline = f"M2,31 L24,9 H{w-18} L{w-2},31 V{h} H{w-17} L{w-27},58 H28 L18,{h} H2 Z"
    return (cut(outline,"#76543c")
            + f'<path d="M2,31 L24,9 H{w-18} L{w-2},31 Z" fill="#aa8156" stroke="{INK}" stroke-width="1.7"/>'
            + f'<path d="M7,41 H{w-7} M16,50 H{w-16} M{w-11},62 V{h-7} M10,58 V{h-7}" stroke="#be9872" opacity=".65"/>',
            outline)


def router(lamp=0):
    outline = "M2,105 V72 L18,59 H48 L36,10 41,5 48,9 64,58 H128 L142,10 148,6 154,10 145,59 H167 L185,73 V105 Z"
    return (cut(outline,"#575854")
            + f'<path d="M2,72 L18,59 H167 L185,73 Z" fill="#898b78" stroke="{INK}"/>'
            + f'<path d="M3,75 H183 V104 H3 Z" fill="url(#hatch)" opacity=".5"/>'
            + rail("M40,10 L55,59 M150,11 L137,59",3.1)
            + "".join(rivet(x,72,4) for x in (55,137))
            + "".join(disc(x,88,3.2,AMBER if i==0 or lamp>.25*i else "#3c4843") for i,x in enumerate((22,37,52,67))),
            outline)


def laptop(opening=1.0, lit=0):
    outline = "M18,112 V19 Q18,5 36,5 H184 Q200,5 202,22 V112 L225,140 220,156 H6 L1,141 Z"
    screen = (cut("M18,112 V19 Q18,5 36,5 H184 Q200,5 202,22 V112 Z","#626665")
              + f'<path d="M28,18 H191 V103 H28 Z" fill="url(#echoPhosphor)" stroke="{INK}" stroke-width="1.6"/>')
    if lit > .001:
        screen += (f'<g opacity="{lit:.3f}">'
                   f'<path d="M44,77 H56 L66,59 L80,83 L97,45 L109,77 H132 L143,63 L153,77 H175" '
                   f'fill="none" stroke="{AMBER}" stroke-width="2.8"/>'
                   f'<path d="M40,33 H113 M40,92 H173 M132,33 H179" stroke="#b5c29e" opacity=".74" stroke-width="1.5"/></g>')
    bottom = (cut("M18,112 H202 L225,140 220,156 H6 L1,141 Z","#8a8574")
              + f'<path d="M19,117 H196 L211,136 H13 Z" fill="#514b45" stroke="{INK}"/>'
              + f'<path d="M25,122 H194 M21,129 H199 M18,135 H202" stroke="#ccc4a4" opacity=".75"/>')
    return (f'<g transform="translate(0 112) scale(1 {max(.026,opening):.3f}) translate(0 -112)">{screen}</g>'
            + bottom + rivet(25,112,4) + rivet(192,112,4),outline)


def pulse_packet(x, y, angle, color, opacity=1.0):
    p = "M-24,-11 Q-14,-15 -8,-9 L1,-18 7,-8 Q14,-12 24,-9 L24,11 Q12,14 6,8 L-3,17 -9,9 Q-17,13 -24,10 Z"
    art = (cut(p,color) + f'<path d="M-19,1 H-11 L-3,-8 4,9 10,-1 H19" stroke="{IVORY}" stroke-width="2" fill="none"/>'
           + rivet(0,10,3))
    return f'<g opacity="{opacity:.3f}">{at(x,y,art,angle=angle)}</g>'


def path_point(points, travel):
    """Find a point on a piecewise straight rail at a given distance down the rail."""
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        d = math.hypot(x1-x0,y1-y0)
        if travel <= d:
            return lerp(x0,x1,travel/d),lerp(y0,y1,travel/d),math.degrees(math.atan2(y1-y0,x1-x0))
        travel -= d
    x, y = points[-1]
    return x, y, 0


def path_length(points):
    return sum(math.dist(a,b) for a,b in zip(points,points[1:]))


def signal_rails(F, al, elapsed, paths, depth, speed=365):
    """Each packet travels at the same speed. The longer rails take longer."""
    marks = []
    arrivals = []
    travel = speed*elapsed
    for i, points in enumerate(paths):
        path = "M"+" L".join(f"{x},{y}" for x,y in points)
        color = (COPPER, "#bc854f", TEAL)[i]
        marks.append(rail(path,4.2 if i==0 else 3.1))
        for x,y in points[1:-1]:
            marks.append(rivet(x,y,8))
        distance = path_length(points)
        if 0 <= travel <= distance:
            marks.append(pulse_packet(*path_point(points,travel),color, min(1., (distance-travel)/31+.22)))
        arrivals.append(distance/speed)
    for x,y in (paths[0][0],paths[0][-1]):
        marks.append(rivet(x,y,7))
    vf.fplace(F,-depth,"".join(marks),al)
    return max((math.exp(-5.7*(elapsed-t)) for t in arrivals if elapsed>=t),default=0.)


# ================================================================ signal-processing bench
def plot(x0, x1, y, amplitude, cycles, envelope=None):
    points = []
    for i in range(113):
        u = i/112
        strength = amplitude * (1 if envelope is None else envelope(u))
        yy = y + strength * math.sin(2*math.pi*cycles*u)
        points.append(f"{lerp(x0,x1,u):.1f},{yy:.1f}")
    return "M" + " L".join(points)


def trace(path, color):
    return (f'<path d="{path}" fill="none" stroke="{IVORY}" stroke-width="8" opacity=".87" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3.8" stroke-linecap="round"/>')


def chip_art(power):
    """The same copper-and-teal module passes from astronomy to the receiver."""
    body = "M-67,-22 L-49,-39 H64 L76,-24 V37 H-67 Z"
    chip = "M-32,-23 H30 L40,-13 V24 H-32 Z"
    art = [cut(body, "#587b72"), cut(chip, "#404949"),
           label(4,9,"FFT",23,IVORY), rivet(-52,-23,5), rivet(59,25,5),
           disc(53,-16,6,AMBER if power > .2 else "#6a6b50")]
    for y in (-17,-7,6,16):
        art.append(f'<path d="M-48,{y} H-32 M40,{y} H62" stroke="{BRASS}" stroke-width="2.5"/>')
    return "".join(art)


def fourier_module(opening):
    art = [rail("M-142,1 H-63 M76,0 H93",4),rivet(-142,1,6),
           trace(plot(-138,-75,1,9,3),COPPER),chip_art(opening)]
    for i,(color,cycles) in enumerate(((TEAL,2),(COPPER,3),(AMBER,5))):
        y = (i-1)*51*opening
        art += [rail(f"M76,0 L99,{y:.1f} H197",3),
                trace(plot(100,197,y,10,cycles),color),rivet(197,y,4)]
    return "".join(art)


def collision_trace(overlap, opacity):
    y = -665
    later = .26 + .23*overlap
    wave = lambda c: lambda u: math.exp(-((u-c)/.078)**8)
    art = [
        rail(f"M-326,{y} H273",4.5),
        f'<path d="M-316,{y-59} H267 M-316,{y+59} H267" stroke="#c4ae7f" stroke-width="2"/>',
        trace(plot(-320,265,y-7,31,15,wave(.18)), TEAL),
        trace(plot(-320,265,y-7,31,15,wave(.55)), TEAL),
        trace(plot(-320,265,y+8,32,15,wave(later)), COPPER),
        rivet(-320+585*later,y+44,7),rivet(-325,y),rivet(270,y),
        f'<path d="M{-320+585*later:.1f},{y+8} v36" stroke="{BRASS}" stroke-width="2"/>',
    ]
    return f'<g opacity="{opacity:.3f}">{"".join(art)}</g>'


def divided_traces(opening, stretch):
    origin, y0 = -250,-658
    mechanism = [rail(f"M{origin},{y0-153} V{y0+225}",5),rivet(origin,y0,10)]
    for i,(color,cycles) in enumerate(((TEAL,5),(COPPER,8),("#aa7c41",12))):
        y = y0 + (i-1)*118*opening
        span = lerp(286,479,stretch)
        end = origin + span
        mechanism += [
            rail(f"M{origin},{y0} L{origin+58},{y:.1f}",6),
            rail(f"M{origin+54},{y:.1f} H{end:.1f}",4),
            trace(plot(origin+62,end-7,y,20,cycles),color),
            f'<path d="M{origin+62},{y+28:.1f} v18 H{end:.1f} v-18" '
            f'fill="none" stroke="{IVORY}" stroke-width="2.4"/>',
            rivet(origin+58,y,6),rivet(end,y,7),
        ]
    return f'<g opacity="{opening**.65:.3f}">{"".join(mechanism)}</g>'


def bench(height, width=665):
    outline = f"M0,58 L20,23 H{width-15} L{width},52 V{height} H{width-25} L{width-38},90 H44 L31,{height} H2 Z"
    art = [cut(outline, "#795842"),
           f'<path d="M0,58 L20,23 H{width-15} L{width},52 L0,58 Z" fill="#ac875a" stroke="{INK}" stroke-width="1.7"/>',
           f'<path d="M0,61 H{width-3} M2,83 H{width-8} M23,106 L17,{height-6} M{width-15},92 V{height-7}" stroke="#c7a47e" opacity=".7"/>',
           f'<path d="{outline}" fill="url(#hatch)" opacity=".37"/>']
    return "".join(art),outline


def strip(length=160, color=IVORY):
    outline = f"M0,2 H{length-10} L{length},10 V30 H0 Z"
    return cut(outline,color) + "".join(disc(x,16,3,"#4d4940") for x in range(9,length-14,13))


def board_art():
    outline = "M3,52 L37,20 H197 L214,42 V102 H159 L147,122 H114 V108 H12 Z"
    art = [
        cut(outline, "#598178"),
        f'<path d="{outline}" fill="url(#hatch)" opacity=".4"/>',
        cut("M60,52 L70,42 H123 L134,54 V88 H60 Z","#424849"),
        f'<path d="M12,90 H48 L63,78 M22,78 H45 L60,61 M135,54 H162 L182,34 '
        f'M135,67 H173 L191,48 M133,80 H190 L203,69 M135,90 H154 L179,99 H198" '
        f'fill="none" stroke="{AMBER}" stroke-width="2.8"/>',
        f'<path d="M75,55 H118 V78 H75 Z" fill="#74746a" stroke="{INK}" stroke-width="1.2"/>',
        rivet(38,28),rivet(190,27),rivet(194,94),rivet(19,90),
    ]
    for x in range(65,132,9):
        art.append(f'<path d="M{x},42 v-8 M{x},89 v8" stroke="{BRASS}" stroke-width="3"/>')
    return "".join(art),outline


def terminal(lit):
    outline = "M9,132 V24 L27,7 H190 L222,27 V124 L188,133 V151 H201 L215,169 V187 H1 L7,164 L40,154 V131 Z"
    art = [
        cut(outline, "#b6a891"),
        f'<path d="M9,24 H180 L190,7 H27 Z" fill="#e2ceb0" stroke="{INK}"/>',
        f'<path d="M180,24 L190,7 L222,27 V124 L180,132 Z" fill="#9d8a74" stroke="{INK}"/>',
        f'<rect x="20" y="33" width="148" height="85" rx="10" fill="#57483e" stroke="{INK}" stroke-width="1.7"/>',
        f'<rect x="27" y="39" width="134" height="72" rx="6" fill="url(#echoPhosphor)" stroke="{INK}"/>',
        '<path d="M16,145 H187 M18,175 H207 M36,168 H195 M56,160 H187" stroke="#70614d" stroke-width="2"/>',
        disc(174,110,3,AMBER if lit else "#4e5a4e"),
    ]
    if lit > .001:
        art.append(f'<path d="M37,79 H56 l12,-16 12,14 11,-21 13,22 H135" fill="none" '
                   f'stroke="{AMBER}" stroke-width="2.5" opacity="{lit:.3f}"/>')
    return "".join(art),outline


def patent():
    outline = "M-116,-99 H83 L119,-63 V102 Q58,96 11,104 Q-69,96 -116,107 Z"
    art = [
        cut(outline,"#eddec1"),
        f'<path d="M83,-99 V-62 H119 Z" fill="#cbb88d" stroke="{INK}" stroke-width="1.4"/>',
        label(0,-66,"U.S. PATENT",20),label(0,-41,"5,487,069",24,RED),
        '<path d="M-81,-22 H81 M-81,-12 H81 M-81,-3 H65" stroke="#a08a68" stroke-width="1.4"/>',
        f'<path d="M-62,39 h34 v-16 h35 v16 h36 v-16 h25 M-62,58 h25 v-16 h32 v16 h37 v-16 h36" '
        f'fill="none" stroke="{TEAL}" stroke-width="2"/>',
        label(0,87,"1996",18),rivet(0,-98,4),
    ]
    return "".join(art)


# ================================================================ spreads
def sc1(F, tl, al, c):
    art,d = vf.hills_art(776,259,571,(52,92))
    vf.piece(F,145,-388,776,259,art,d,al,struts=((-357,115),(355,125)))
    art,d = vf.hills_art(720,124,572,(245,25))
    vf.piece(F,495,-375,720,124,art,d,al,struts=((-348,52),(326,53)))
    shot = max(2.32,c.at("connection")-.2)
    slide = ease_io(prog(tl,shot,shot+1.55))
    dish_tilt = lerp(-13,11,slide)
    dish = vf.piece(F,265,-329,DISH_W,DISH_H,telescope(dish_tilt),DISH_SIL,al,scale=1.57,lift=107,
                   struts=((-310,154),(60,144)),stalk=True)
    black = smooth(prog(tl,max(2.15,c.at("black")),3.5))
    hang(F,134,145,720,black_hole(black),al,54)
    ax, ay = -47, -480
    points = ((145,-661),(67,-612),(ax,ay))
    x,y,angle = path_point(points,slide*path_length(points))
    vf.fplace(F,-283,rail("M145,-661 L67,-612 -47,-480",3)+rivet(145,-661,5)+rivet(ax,ay,5)
              + (pulse_packet(x,y,angle,COPPER) if slide>0 else ""),al)
    if al >= v.OPEN-.01:
        x,y,z=dish(170,55)
        vf.fwire(F,[(ax,-283,-ay),(x,y,z)],al,width=1.2)
    vf.vbanner(F,"A SEARCH IN SPACE",tl,2.45,al,zc=854)


def sc2(F, tl, al, c):
    art,d = vf.hills_art(780,252,573,(58,85))
    vf.piece(F,150,-390,780,252,art,d,al,struts=((-365,121),(365,118)))
    vf.vbanner(F,"RADIO RESEARCH · 1970s",tl,.78,al,zc=856)
    tilt = lerp(-15,5,ease_io(prog(tl,c.at("searching")-.15,c.at("flashes")+.35)))
    vf.piece(F,221,-316,DISH_W,DISH_H,telescope(tilt),DISH_SIL,al,scale=1.35,lift=194,stalk=True,
             struts=((-308,150),(64,151)))
    pose = fh.person(36,"#6c6652","map",glasses=True,hair="#77624f")
    sil = "M24,26 Q36,13 47,25 V41 L54,53 51,85 H46 V110 H39 V87 H32 V110 H24 V87 H20 L22,45 Z"
    vf.piece(F,470,-333,69,110,pose,sil,al,scale=1.51,lift=257,stalk=True)
    start = c.at("flashes")
    roll = ease_io(prog(tl,start-.16,c.at("idea")+.24))
    art,d = oscilloscope(roll)
    vf.piece(F,521,-84,310,184,art,d,al,scale=1.06,lift=277,stalk=True,
             theta=raised(tl,max(.82,c.at("radio")-.25)))
    vf.vtag(F,-450,-237,510,"J. O’SULLIVAN",tl,c.at("O'Sullivan")+.08,al,size=23,rot=-4,col=INK,italic=False)
    thought = ease_io(prog(tl,c.at("idea")-.18,c.at("idea")+.48))
    if thought > 0:
        fan = ease_io(prog(tl,c.at("Fourier")-.12,c.at("Fourier")+.59))
        hang(F,246,72,lerp(1010,679,thought),fourier_module(fan),al,38)
    vf.vtag(F,-250,84,785,"SORT BY FREQUENCY",tl,c.at("frequency")-.21,al,size=23,
            rot=-4,col=INK,italic=False)


def room(F, al, opening, lamp):
    art,d = window_art()
    vf.piece(F,148,-156,268,257,art,d,al,scale=.82,lift=480,tabs=False,
             struts=((-134,525),(36,525)))
    art,d = sofa()
    vf.piece(F,342,-210,361,201,art,d,al,scale=.89,lift=55,tabs=False,
             struts=((-177,149),(74,145)))
    for x,w in ((-370,150),(100,219)):
        art,d=table(w,308)
        vf.piece(F,369,x,w,308,art,d,al)
    art,d=router(lamp)
    vf.piece(F,375,-350,187,106,art,d,al,scale=.84,lift=280,tabs=False)
    art,d=laptop(opening,lamp)
    vf.piece(F,375,96,226,157,art,d,al,scale=.89,lift=280,tabs=False)


ROOM_DIRECT = ((-222,-360),(193,-367))
ROOM_ECHOES = (
    ROOM_DIRECT,
    ((-222,-360),(-34,-695),(193,-367)),
    ((-222,-360),(-333,-587),(-90,-728),(271,-592),(193,-367)),
)


def sc3(F, tl, al, c):
    vf.vbanner(F,"ECHOES IN A ROOM",tl,.74,al,zc=858)
    chip_in = ease_io(prog(tl,c.at("chip")-.3,c.at("chip")+.35))
    chip_out = ease_io(prog(tl,c.at("indoor")-.12,c.at("indoor")+.54))
    if chip_in>0 and chip_out<1:
        lift = 1-chip_in+chip_out
        hang(F,287,27,lerp(710,1080,lift),fourier_module(1-chip_out),al,38)
        vf.vtag(F,-311,-150,lerp(795,1165,lift),"CSIRO · 1988",tl,c.at("chip"),al,size=23,
                rot=-5,col=INK,italic=False)
    begin = c.at("bounce")-.13
    longest = max(path_length(points) for points in ROOM_ECHOES)
    speed = longest / max(1.42,c.end-begin-.29)
    lamp = signal_rails(F,al,tl-begin,ROOM_ECHOES,388,speed=speed)
    room(F,al,1,lamp)
    for x,y,word,title in ((-28,-715,"walls","REFLECT"),(-105,-481,"signals","DIRECT")):
        vf.vtag(F,-396,x,-y,title,tl,c.at(word)+.05,al,size=23,rot=-5,col=INK,italic=False)


def sc4(F, tl, al, c):
    vf.vbanner(F,"DIVIDE THE SIGNAL",tl,.74,al,zc=858)
    art,d=bench(276)
    vf.piece(F,430,-349,665,276,art,d,al,struts=((-324,170),(296,185)))
    overlap = ease_io(prog(tl,c.start+.05,c.at("frequencies")-.27))
    split = ease_io(prog(tl,c.at("frequencies")-.10,c.at("frequencies")+.56))
    stretch = ease_io(prog(tl,c.at("slower")-.08,c.at("slower")+.57))
    vf.fplace(F,-239,collision_trace(overlap,1-split)+divided_traces(split,stretch),al)
    bend = 330*split+167*stretch
    y = -330
    glow = ease_io(prog(tl,c.at("Fourier")-.08,c.at("Fourier")+.31))
    mounted = (rail(f"M-267,{y} H205",7) + at(-243,y,chip_art(glow),size=.72)
               + at(-177,y,strip(232),angle=0)
               + gear(106,y+7,54,bend)+ gear(197,y+23,43,-1.22*bend)
               + rivet(211,y+46,7))
    vf.fplace(F,-457,mounted,al)
    if split < .75:
        vf.vtag(F,-240,62,789,"OVERLAP",tl,c.start+.5,al,size=25,rot=-3,
                col=INK,italic=False)
    vf.vtag(F,-250,65,810,"PARALLEL FREQUENCIES",tl,c.at("frequencies")-.13,al,size=22,rot=-2,
            col=INK,italic=False)


def sc5(F, tl, al, c):
    vf.vbanner(F,"THE WIRELESS PATENT",tl,.76,al,zc=854)
    art,d = bench(313)
    vf.piece(F,348,-336,665,313,art,d,al,struts=((-319,174),(310,182)))
    for x,s in ((-303,1.03),(-126,.68)):
        art,d=board_art()
        vf.piece(F,360,x,218,124,art,d,al,scale=s,lift=304,stalk=True,tabs=False)
    art,d = terminal(smooth(prog(tl,c.at("faster"),c.at("faster")+.37)))
    vf.piece(F,382,98,225,189,art,d,al,scale=.88,lift=300,stalk=True,tabs=False)
    drop = ease_io(prog(tl,c.at("patent")-.27,c.at("patent")+.48))
    if drop > 0:
        hang(F,150,-20,lerp(1020,665,drop),patent(),al,97)
    move = ease_io(prog(tl,c.at("faster")-.19,c.at("faster")+.68))
    rail_art = (rail("M-174,-415 L-30,-472 180,-472",4)
                + rivet(-174,-415,5) + rivet(-30,-472,5) + rivet(180,-472,5))
    if move > 0:
        x,y,angle = path_point(((-174,-415),(-30,-472),(180,-472)),move*331)
        rail_art += at(x-32,y-12,strip(67),size=.76,angle=angle)
    vf.fplace(F,-411,rail_art,al)


def sc6(F, tl, al, c):
    vf.vbanner(F,"FROM SPACE TO WI-FI",tl,.73,al,zc=850)
    echo = ease_io(prog(tl,c.at("mathematics")-.1,c.at("mathematics")+.53))
    art="".join((rail("M0,-32 V-159",2),rivet(0,-143,6),at(-56,-116,telescope(24*echo),.40)))
    hang(F,131,-230,620,art,al,143)
    opening = ease_io(prog(tl,c.at("computers")-.42,c.at("computers")+.39))
    begin = c.at("hear")-.1
    lamp = signal_rails(F,al,tl-begin,(ROOM_DIRECT,),388)
    room(F,al,opening,lamp)


STAGES = (sc1,sc2,sc3,sc4,sc5,sc6)


def stage(k, F, tl, al, cue):
    STAGES[k](F,tl,al,cue)


def peek(F, t):
    if not 0 < t < .67:
        return
    shift = 117*back(prog(t,0,.23),1.45)*(1-smooth(prog(t,.49,.66)))
    if shift < 1:
        return
    edge = CWV/2
    router_art,_ = router()
    art = (f'<clipPath id="echoPeek"><path d="M{edge},-1500 H850 V0 H{edge} Z"/></clipPath>'
           f'<g clip-path="url(#echoPeek)">{rail(f"M{edge-5},-536 H{edge+shift:.1f}",9)}'
           f'{at(edge+shift-95,-590,router_art,.65,-8)}</g>')
    F.add(place((0,NEAR-45,0),(1,0,0),(0,0,-1),art))
