"""Scene 1 in the vertical (9:16) layout, 9 s: "October 1957. The Soviets launch Sputnik. It does one thing. It beeps."

Opens on the GPS book standing on the desk with a tiny paper Sputnik peeking out of its pages and
beeping (the hook), the voice starting at 0.25 s. The book tips back and lands flat, the upper page
lifts and raises the Earth and the clouds on their parallel folds, the banner drops on its wires,
the moon swings in, the orbit ring swings up from the backdrop on its arms, a rocket rides the
launch wire up from behind the Earth on the word "launch", drops its nose cone, and Sputnik moves
onto the ring, swings round to the front, grows its antennas and beeps.

  python3 vscene1.py              all frames into vsvg1/
  python3 vscene1.py 1.2 3.5      test moments into vtest1/
"""
import json
import math
import random
import sys
from pathlib import Path

import scene1 as s1
import vertical as v
from scene1 import mp, INK, BRASS, BRASS_D, place, facing, box, edges, solid, back, ease_in, ease_out, ease_io, prog, smooth, lerp
from vertical import W, H, DZ, CWV, PHV, PWV, OPEN

HERE = Path(__file__).resolve().parent
FPS, DUR = 30, 8.1
NEAR = -PHV - 16                  # the book's near edge (fore-edge) when it lies flat
T_TIP, T_LAND, T_OPEN0, T_OPEN1 = 0.72, 1.40, 1.55, 2.55

VO = [m for m in json.loads((HERE / "vo" / "lines.json").read_text()) if m["scene"] == 1]
STARTS = [0.25, 2.45, 5.45, 6.75]
WARP = 0.75                       # sputnik_art keeps the horizontal film's clock: antennas at 6.75, beeps at 8.02
LINES = [(st, m) for st, m in zip(STARTS, VO)]


# ---------------------------------------------------------------- camera: keys anchored on one reference point
REF = (0.0, -300.0, 400.0)


def anchored(az, el, S, look, at):
    """The same camera expressed as where REF lands on screen."""
    v.camera(az, el, S, look, at)
    return mp.proj(REF)


SP_FRONT = (0.0, -590.0, 580.0 + 64 * 1.75)
KEYS = [(0.00, 14, 6, 1.00, anchored(14, 6, 1.00, (0, NEAR - 45, 494), (470, 820))),
        (0.70, 14, 7, 1.03, anchored(14, 7, 1.03, (0, NEAR - 45, 494), (478, 830))),
        (1.45, 18, 30, 0.92, anchored(18, 30, 0.92, (0, -527, 0), (540, 1060))),
        (2.60, 8, 20, 1.18, anchored(8, 20, 1.18, (0, -330, 420), (540, 1000))),
        (3.50, 0, 14, 1.42, anchored(0, 14, 1.42, (0, 146, 1040), (540, 55))),
        (5.20, 0, 14, 1.42, anchored(0, 14, 1.42, (0, 146, 1040), (540, 55))),
        (8.10, 0, 14, 1.47, None)]
v.camera(0, 14, 1.42, (0, 146, 1040), (540, 55))
_sp_screen = mp.proj(SP_FRONT)
KEYS[-1] = (8.10, 0, 14, 1.47, anchored(0, 14, 1.47, SP_FRONT, _sp_screen))


def set_camera(t):
    for i in range(len(KEYS) - 1):
        if t <= KEYS[i + 1][0] or i == len(KEYS) - 2:
            break
    t0, *a = KEYS[i]
    t1, *b = KEYS[i + 1]
    u = smooth(prog(t, t0, t1))
    az, el, S = (lerp(a[k], b[k], u) for k in range(3))
    at = (lerp(a[3][0], b[3][0], u), lerp(a[3][1], b[3][1], u))
    v.camera(az, el, S, REF, at)
    return el


# ---------------------------------------------------------------- the book falling and opening
def fall_angle(t):
    """90 = standing on its fore-edge, 0 = lying flat."""
    if t < T_TIP:
        return 90.0
    if t < 0.92:
        return 90 - 5 * smooth(prog(t, T_TIP, 0.92))
    if t < T_LAND:
        return 85 * (1 - ease_in(prog(t, 0.92, T_LAND)))
    if t < T_OPEN0:
        return 3.0 * math.sin(math.pi * prog(t, T_LAND, T_OPEN0))
    return 0.0


def lid_angle(t):
    return OPEN * back(prog(t, T_OPEN0, T_OPEN1), 1.0)


def fall_xf(g):
    gr = math.radians(g)
    cg, sg = math.cos(gr), math.sin(gr)
    py, pz = NEAR, DZ

    def P(p):
        dy, dz = p[1] - py, p[2] - pz
        return (p[0], py + dy * cg - dz * sg, pz + dy * sg + dz * cg)

    def Vv(q):
        return (q[0], q[1] * cg - q[2] * sg, q[1] * sg + q[2] * cg)
    return P, Vv


def cover(w, h):
    return f'<g transform="scale({v.K})">{s1.cover_art(652, 864)}</g>'


def contact_shadow(F, pts):
    flat = [(p[0] + (p[2] - DZ) * 0.12, p[1] + (p[2] - DZ) * 0.30) for p in pts]
    h2 = s1.hull([(round(x, 1), round(y, 1)) for x, y in flat])
    F.add(f'<polygon points="{mp.poly([(x, y, DZ + 0.2) for x, y in h2])}" fill="#0c0604" opacity="0.5" filter="url(#bigblur)"/>')


def closed_book(F, t):
    closed_book_at(F, fall_angle(t), t)


def closed_book_at(F, g, t=None, *, cover_fn=None, spine_fn=None):
    # Optional art callbacks preserve the canonical geometry and original GPS defaults.
    P, Vv = fall_xf(g)
    x0, x1, y0, y1, z0, z1 = -CWV / 2, CWV / 2, NEAR, 12.0, DZ, 45.0
    contact_shadow(F, [P(c) for c in s1.corners(x0, x1, y0, y1, z0, z1)])
    box(F, x0, x1, y0, y1, z0, z1, {"top": cover_fn or cover, "head": spine_fn or v.spine_top, "tail": edges(10, 10), "left": edges(10, 10),
                                     "right": edges(10, 10), "bottom": solid("#3a110d")}, P, Vv)
    if t is not None and t < 0.7:  # the little paper Sputnik peeking out of the side of the pages
        out = 150 * back(prog(t, 0.0, 0.16), 1.4) * (1 - smooth(prog(t, 0.5, 0.66)))
        bob = 6 * math.sin(2 * math.pi * 1.6 * t)
        pulse = prog(t, 0.1, 0.18) * (1 - prog(t, 0.36, 0.46))
        cx, cz = CWV / 2 - 60 + out, 640 + bob
        sk = [f'<clipPath id="peekV"><rect x="{CWV / 2}" y="-2000" width="600" height="4000"/></clipPath><g clip-path="url(#peekV)">',
              f'<g transform="translate({cx:.1f} {-cz:.1f})">']
        for (x2, y2) in ((105, -69), (123, -18), (87, -105)):
            sk.append(f'<line x1="0" y1="0" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
                      f'<line x1="0" y1="0" x2="{x2}" y2="{y2}" stroke="#e4e7ea" stroke-width="1.8" stroke-linecap="round"/>')
        sk.append(f'<circle cx="0" cy="0" r="40" fill="url(#metal)" stroke="{INK}" stroke-width="2.2"/></g></g>')
        if pulse > 0:
            sk.append(f'<g opacity="{pulse:.2f}" transform="translate({cx + 70:.1f} {-cz:.1f}) scale(1.5)">'
                      f'<path d="M30,-20 A40,40 0 0 1 30,20 M50,-34 A60,60 0 0 1 50,34" stroke="#d9503c" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
        F.add(place((0, NEAR - 45, 0), (1, 0, 0), (0, 0, -1), "".join(sk)))


def floor_half(F, art=None):
    I = lambda p: p  # noqa: E731
    F.add(f'<polygon points="{mp.poly([(-CWV / 2 - 10, NEAR - 14, DZ), (CWV / 2 + 10, NEAR - 14, DZ), (CWV / 2 + 40, 60, DZ), (-CWV / 2 + 30, 60, DZ)])}" '
          f'fill="#0c0604" opacity="0.55" filter="url(#sblur)"/>')
    box(F, -CWV / 2, CWV / 2, NEAR, 12, DZ, -35, {"top": solid("#5c1d17"), "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, I, I)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, -35, 0, {"tail": edges(), "left": edges(), "right": edges()}, I, I)
    F.add(place((-PWV / 2, 0, 0), (1, 0, 0), (0, -1, 0), v.floor_page_art(PWV, PHV) if art is None else art))


def lid(F, alpha, art=None, *, cover_fn=None):
    P, Vv = v.hinge(alpha)
    box(F, -CWV / 2, CWV / 2, NEAR, 12, 35, 45, {"top": cover_fn or cover, "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, P, Vv)
    box(F, -PWV / 2, PWV / 2, -PHV, 0, 0, 35, {"tail": edges(), "left": edges(), "right": edges()}, P, Vv)
    inside = facing(Vv((0, 0, -1)))
    if inside:
        F.add(place(P((-PWV / 2, -PHV, 0)), Vv((1, 0, 0)), Vv((0, 1, 0)), v.backdrop_art(PWV, PHV) if art is None else art))
    return inside


def dust(t):
    if not (T_LAND <= t < T_LAND + 0.8):
        return ""
    tau = t - T_LAND
    rnd = random.Random(21)
    out = []
    for k in range(40):
        side = rnd.random()
        if side < 0.6:
            p = (rnd.uniform(-CWV / 2, CWV / 2), NEAR, DZ)
            vx0 = 0
        elif side < 0.8:
            p = (-CWV / 2, rnd.uniform(NEAR, NEAR + 500), DZ)
            vx0 = -160
        else:
            p = (CWV / 2, rnd.uniform(NEAR, NEAR + 500), DZ)
            vx0 = 160
        sx, sy = mp.proj(p)
        vx, vy = rnd.uniform(-240, 240) + vx0, rnd.uniform(-460, -180)
        x, y = sx + vx * tau, sy + vy * tau + 0.5 * 1300 * tau * tau
        size = rnd.uniform(4, 8) * (1 - tau / 0.8)
        if size <= 0.3:
            continue
        ang = rnd.uniform(0, 180) + 720 * tau
        out.append(f'<rect x="{x - size:.1f}" y="{y - size * 0.6:.1f}" width="{2 * size:.1f}" height="{1.2 * size:.1f}" fill="#efe4c8" '
                   f'stroke="#8f7c5a" stroke-width="0.6" transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>')
    return "".join(out)


# ---------------------------------------------------------------- the pop-ups
HINGE_YZ = (v.RC[1] + v.RY * math.sin(math.radians(60)), v.RZ + v.TILT * math.sin(math.radians(60)))
FOLD = 62.4      # degrees: the ring hangs straight down against the backdrop before it swings up


def ring_beta(t):
    return FOLD * (1 - back(prog(t, 2.70, 3.40), 1.6))


def ring_pt(phi, beta):
    p = v.ring_pt(phi)
    if not beta:
        return p
    b = math.radians(beta)
    dy, dz = p[1] - HINGE_YZ[0], p[2] - HINGE_YZ[1]
    return (p[0], HINGE_YZ[0] + dy * math.cos(b) - dz * math.sin(b), HINGE_YZ[1] + dy * math.sin(b) + dz * math.cos(b))


def launch_pt(s, beta):
    pts = v.LAUNCH + [ring_pt(math.pi, beta)]
    c = ((1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3)
    return tuple(sum(k * p[i] for k, p in zip(c, pts)) for i in range(3))


T_LIFT0, T_LIFT1, T_SEP = 3.10, 4.00, 4.02
T_FALLEN = T_SEP + 0.88


def stage(F, t, alpha):
    art, shape = v.earth_arc(800, 430)
    v.layer(F, 560, -400, 800, 430, art, shape, alpha, struts=((-372, 205), (372, 205)))
    art, d = v.cloud_bank(820, 240, 7)
    v.layer(F, 770, -410, 820, 240, art, d, alpha, struts=((-380, 120), (380, 120)), op=0.25)
    if t < 2.5:
        return

    # the banner drops on its wires, through brass eyelets at the top of the backdrop
    u = prog(t, 2.55, 3.25)
    zc = 905 + 520 * (1 - back(u, 2.0))
    swing = 5 * math.exp(-3 * max(0, t - 3.2)) * math.sin(2 * math.pi * 1.3 * max(0, t - 3.2))
    for x in (-170, 170):
        v.abracket(F, (x, -80.0, 1035.0), alpha)
    bn = v.banner("OCTOBER 1957", zc, 1700)
    v.aplace(F, (0, -80, 0), (1, 0, 0), (0, 0, -1), f'<g transform="rotate({swing:.2f} 0 {-1035})">{bn}</g>', alpha)
    v.acast(F, (-190, -80, zc + 26), (1, 0, 0), (0, 0, -1), "M0,0 H380 V52 H0 Z", alpha, 0.3)

    # the moon swings in on its pendulum
    if t > 2.85:
        piv = (-150.0, -40.0, 1000.0)
        v.abracket(F, piv, alpha)
        tau = t - 2.85
        th = math.radians(16 + 74 * math.exp(-1.8 * tau) * math.cos(2 * math.pi * 0.62 * tau))
        L = 250.0
        mc = (piv[0] - L * math.sin(th), piv[2] - L * math.cos(th))
        moon_d = "M-12,-48 A50,50 0 1 0 37,28 A41,41 0 1 1 -12,-48 Z"
        moon = (f'<line x1="{piv[0]}" y1="{-piv[2]}" x2="{mc[0]:.1f}" y2="{-mc[1] - 48:.1f}" stroke="{INK}" stroke-width="1.6" opacity="0.85"/>'
                f'<circle cx="{mc[0]:.1f}" cy="{-mc[1] - 48:.1f}" r="3.4" fill="{BRASS}" stroke="{BRASS_D}"/>'
                f'<path transform="translate({mc[0]:.1f} {-mc[1]:.1f}) rotate({math.degrees(th) * 0.4:.1f})" d="{moon_d}" fill="#f2e6c4" stroke="{INK}" stroke-width="1.5"/>')
        v.aplace(F, (0, -40, 0), (1, 0, 0), (0, 0, -1), moon, alpha)
        v.acast(F, (mc[0], -40, mc[1]), (1, 0, 0), (0, 0, -1), moon_d, alpha, 0.28)

    # the orbit ring swings up from the backdrop on its two arms; the launch wire rides with it
    if t > 2.65:
        beta = ring_beta(t)
        A = v.attach(alpha)
        s1.wire3d(F, [A(ring_pt(2 * math.pi * k / 120, beta)) for k in range(121)])
        for phi in (math.radians(60), math.radians(120)):
            v.abracket(F, ring_pt(phi, beta), alpha, depth_bias=0.5)
        s1.wire3d(F, [A(launch_pt(k / 40, beta)) for k in range(41)], depth_bias=0.5)

    # launch smoke billows up from behind the Earth's edge
    puffs = []
    rnd = random.Random(31)
    for k in range(14):
        t0 = T_LIFT0 + 0.05 * k
        sc = back(prog(t, t0, t0 + 0.35), 1.6) * (1 - smooth(prog(t, 3.9 + 0.03 * k, 4.6 + 0.03 * k)))
        if sc <= 0.01:
            continue
        x = -150 + rnd.uniform(-1, 1) * (30 + 9 * k) * (1 + 0.35 * max(0, t - t0))
        z = 330 + rnd.uniform(0, 80) + 14 * max(0, t - t0)
        r = rnd.uniform(24, 46) * sc
        puffs.append(f'<circle cx="{x:.1f}" cy="{-z:.1f}" r="{r:.1f}" fill="#efe6d2" stroke="{INK}" stroke-width="1.4"/>'
                     f'<path d="M{x + r * 0.2:.1f},{-z + r * 0.95:.1f} A{r:.1f},{r:.1f} 0 0 0 {x + r * 0.95:.1f},{-z + r * 0.2:.1f}" stroke="#bfb194" stroke-width="{r * 0.25:.1f}" fill="none"/>')
    if puffs:
        v.aplace(F, (0, -545, 0), (1, 0, 0), (0, 0, -1), "".join(puffs), alpha)

    # the rocket rides the launch wire up, drops its nose cone and falls away behind the Earth
    if T_LIFT0 <= t < T_FALLEN:
        if t < T_SEP:
            sp = ease_io(prog(t, T_LIFT0, T_LIFT1))
            p = launch_pt(sp, 0.0)
            q, r = launch_pt(min(1.0, sp + 0.01), 0.0), launch_pt(max(0.0, sp - 0.01), 0.0)
            ang = math.degrees(math.atan2(q[0] - r[0], q[2] - r[2]))
            pos, rot, cone, flame = p, ang, True, t < T_LIFT1
        else:
            u = prog(t, T_SEP, T_FALLEN)
            p = ring_pt(math.pi, 0.0)
            pos = (p[0] - 80 * u, p[1], p[2] + 70 * u - 900 * u * u)
            rot, cone, flame = -40 - 300 * u, False, False
        body = s1.rocket_body(t, flame, cone)
        art = (f'<clipPath id="rclipV"><rect x="-2000" y="-3000" width="4000" height="3000"/></clipPath>'
               f'<g clip-path="url(#rclipV)"><g transform="translate({pos[0]:.1f} {-pos[2]:.1f}) rotate({rot:.2f}) scale(0.8)">{body}</g></g>')
        v.aplace(F, (0, pos[1], 0), (1, 0, 0), (0, 0, -1), art, alpha, -0.5)
    if T_SEP <= t < T_SEP + 0.78:              # the nose cone splits in two halves
        u = prog(t, T_SEP, T_SEP + 0.78)
        p = ring_pt(math.pi, 0.0)
        halves = ""
        for sgn, col in ((-1, "#e8e4d8"), (1, "#d6d1c3")):
            x = p[0] + sgn * 150 * u
            z = p[2] + 50 + 150 * u - 700 * u * u
            dd = "M-10,20 L0,-20 L0,20 Z" if sgn < 0 else "M0,-20 L10,20 L0,20 Z"
            halves += f'<path d="{dd}" transform="translate({x:.1f} {-z:.1f}) rotate({sgn * 420 * u:.1f})" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        v.aplace(F, (0, p[1], 0), (1, 0, 0), (0, 0, -1), halves, alpha, -1)

    # Sputnik moves onto the ring and swings round to the front, growing as it comes
    if t >= T_SEP:
        phi = math.pi + math.radians(90) * back(prog(t, T_SEP + 0.03, T_SEP + 1.05), 1.5)
        p = ring_pt(phi, 0.0)
        scale = lerp(0.45, 1.75, smooth(prog(t, T_SEP, T_SEP + 1.05)))
        ts = T_SEP + 1.08
        rot = 8 * math.exp(-3 * max(0, t - ts)) * math.sin(2 * math.pi * 1.6 * max(0, t - ts))
        bob = 4 * math.sin(2 * math.pi * 0.7 * max(0, t - ts))
        art = f'<g transform="translate({p[0]:.1f} {-(p[2] + 64 * scale + bob):.1f})">{s1.sputnik_art(t + WARP, scale, rot)}</g>'
        v.aplace(F, (0, p[1], 0), (1, 0, 0), (0, 0, -1), art, alpha, -0.5)
        r = 37 * scale
        v.acast(F, (p[0] - r, p[1], p[2] + 64 * scale + bob + r), (1, 0, 0), (0, 0, -1),
               f"M0,{r} A{r},{r} 0 1 0 {2 * r},{r} A{r},{r} 0 1 0 0,{r} Z", alpha, 0.22)


# ---------------------------------------------------------------- caption: word by word on the voice's own timings
def caption(t):
    cur = None
    for i, (st, m) in enumerate(LINES):
        nxt = LINES[i + 1][0] if i + 1 < len(LINES) else DUR + 1
        if st - 0.05 <= t < nxt - 0.05:
            cur = (st, m)
    if cur is None:
        return ""
    st, m = cur
    words = [w for w, _ in m["words"]]
    times = [st + wt - 0.04 for _, wt in m["words"]]
    f = v.CAP_FONT
    space = f.getlength(" ")
    lines, row = [], []
    for i, w_ in enumerate(words):
        if row and f.getlength(" ".join(words[j] for j in row + [i])) > v.CAP_MAXW:
            lines.append(row)
            row = [i]
        else:
            row.append(i)
    lines.append(row)
    lh = v.CAP_SIZE * 1.18
    widths = [f.getlength(" ".join(words[j] for j in r)) for r in lines]
    sw, sh = max(widths) + 110, lh * len(lines) + 46
    pop = back(prog(t, st - 0.05, st + 0.2), 1.6)
    rnd = random.Random(int(st * 10))
    top = " ".join(f"L{x:.0f},{-sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(-sw / 2) + 30, int(sw / 2), 30))
    bot = " ".join(f"L{x:.0f},{sh / 2 + rnd.uniform(-2.5, 2.5):.1f}" for x in range(int(sw / 2) - 30, int(-sw / 2), -30))
    strip = f"M{-sw / 2:.0f},{-sh / 2:.0f} {top} L{sw / 2:.0f},{-sh / 2:.0f} L{sw / 2:.0f},{sh / 2:.0f} {bot} L{-sw / 2:.0f},{sh / 2:.0f} Z"
    out = [f'<g transform="translate({W / 2 - 25} {v.CAP_Y}) scale(1 {max(pop, 0.01):.3f})">',
           f'<path d="{strip}" fill="#1c1008" opacity="0.35" transform="translate(6 8)" filter="url(#sblur)"/>',
           f'<path d="{strip}" fill="#f1e6c9" stroke="{INK}" stroke-width="2"/>',
           f'<path d="M{-sw / 2 + 12:.0f},{-sh / 2 + 10:.0f} H{sw / 2 - 12:.0f} M{-sw / 2 + 12:.0f},{sh / 2 - 10:.0f} H{sw / 2 - 12:.0f}" stroke="{INK}" stroke-width="0.8" opacity="0.45"/>']
    for li, (r, wd) in enumerate(zip(lines, widths)):
        x = -wd / 2
        y = -sh / 2 + 23 + lh * li + v.CAP_SIZE * 0.86
        for j in r:
            ww = f.getlength(words[j])
            sc = back(prog(t, times[j], times[j] + 0.18), 2.2)
            if sc > 0.01:
                cx = x + ww / 2
                out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Baskerville, serif" font-size="{v.CAP_SIZE}" fill="{INK}" '
                           f'transform="translate({cx:.1f} {y - v.CAP_SIZE * 0.3:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-(y - v.CAP_SIZE * 0.3):.1f})">{words[j]}</text>')
            x += ww + space
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- frame
def frame(t):
    set_camera(t)
    F = v.new_frame()
    alpha = None
    if t < T_OPEN0:
        closed_book(F, t)
    else:
        alpha = lid_angle(t)
        floor_half(F)
        st = v.new_frame()          # pieces and shadows first, so the floor shadows go under the lid
        st.o = []
        inside = alpha > 1.0 and facing(v.hinge(alpha)[1]((0, 0, -1)))
        if inside:
            stage(st, t, alpha)
        fl, bk = v.surfaces(alpha)
        F.add(f'<clipPath id="clipF"><polygon points="{fl}"/></clipPath><g clip-path="url(#clipF)">{"".join(st.sh["floor"])}</g>')
        lid(F, alpha)
        if inside:
            F.add(f'<clipPath id="clipB"><polygon points="{bk}"/></clipPath><g clip-path="url(#clipB)">{"".join(st.sh["back"])}</g>')
            for _, svg in sorted(st.stage, key=lambda s: -s[0]):
                F.add(svg)
    F.add(dust(t))
    tau = t - T_LAND
    shake = (8 * math.exp(-9 * tau) * math.sin(70 * tau), 14 * math.exp(-9 * tau) * math.sin(55 * tau + 1)) if 0 <= tau < 0.6 else (0, 0)
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', s1.defs(), v.EXTRA,
                      f'<g filter="url(#grain)"><g transform="translate({shake[0]:.1f} {shake[1]:.1f})">'] + F.o +
                     ["</g></g>", f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>',
                      f'<rect width="{W}" height="{H}" fill="url(#vignette)"/>',
                      caption(t), "</svg>"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        out = HERE / "vtest1"
        out.mkdir(exist_ok=True)
        for a in sys.argv[1:]:
            (out / f"s1_{float(a):05.2f}.svg").write_text(frame(float(a)))
        print("wrote test moments to", out)
    else:
        out = HERE / "vsvg1"
        out.mkdir(exist_ok=True)
        n = int(round(DUR * FPS))
        for i in range(n):
            (out / f"f{i:04d}.svg").write_text(frame(i / FPS))
        for stale in out.glob("f*.svg"):
            if int(stale.stem[1:]) >= n:
                stale.unlink()
        print("wrote", n, "frames to", out)
