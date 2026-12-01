"""Shared vertical pop-up book renderer; uses the original GPS drawing library."""
import json
import math
import sys
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "videos/gps-history/anim"))
import scene1 as s1
import vertical as v
import vscene1 as vs
from series import house_style as house

PROPS = json.loads((ROOT / "series/props.json").read_text())
INK = "#37261c"
BRASS = "#a8874e"
PAPER = "#f1e7cf"
MOTIONS = {"rise", "slide", "flip", "pulse", "orbit", "scan", "spin"}


def ease(x):
    x = min(1.0, max(0.0, x))
    return x*x*(3-2*x)


def mix(a, b, p):
    return a+(b-a)*p


def label(s, x, y, size=32, color=INK):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" fill="{color}" '
            f'font-family="Baskerville, Georgia, serif" font-size="{size}">{escape(s)}</text>')


def wrapped(s, width, x, y, size, color=INK, gap=1.12):
    return "".join(label(line, x, y+i*size*gap, size, color)
                   for i, line in enumerate(textwrap.wrap(s, width=width)))


def emblem(name, x, y, scale=1):
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.3f}) translate(-120 -120)">{PROPS[name]}</g>'


def rule(x1, y1, x2, y2, color=BRASS, width=2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"/>'


class BookFilm:
    def __init__(self, ep, timeline):
        self.ep = ep
        self.timeline = timeline
        self.scene = ep["scenes"][0]

    def cover(self,w,h):
        return house.cover(self.ep,PROPS,w,h)

    def cover_scaled(self,w,h):
        return f'<g transform="scale({v.K})">{self.cover(652,864)}</g>'

    def spine(self,w,h):
        return house.spine(self.ep,w,h)

    def backdrop(self, w, h, scene=None):
        scene = scene or self.scene
        return (f'<rect width="{w}" height="{h}" fill="url(#pageR)"/>'
                f'<rect x="25" y="25" width="{w-50}" height="{h-50}" fill="none" stroke="#b79f75" stroke-width="2"/>'
                + wrapped(scene["label"].upper(), 28, w/2, 145, 38)
                + rule(70, 210, w-70, 210)
                + "".join(rule(60, y, w-60, y, "#d1c3a6", 1)
                          for y in range(270, int(h)-60, 70)))

    def floor(self, w, h):
        return (f'<rect width="{w}" height="{h}" fill="url(#pageL)"/>'
                f'<rect x="25" y="25" width="{w-50}" height="{h-50}" fill="none" stroke="#c2ad84"/>'
                + "".join(rule(45, y, w-45, y, "#d8c9a9", 1)
                          for y in range(50, int(h)-30, 42))
                + label(self.ep["category"].upper(), w/2, h-45, 25, "#756147"))

    def mechanism(self, prop, motion, phase, w, h):
        # Art is attached to a paper card by a visible linkage; no free-floating pieces.
        u = ease(phase)
        wave = math.sin(phase*math.pi*2)
        cx, cy = w/2, 160
        sc, sx, angle = .96, 1., 0.
        extra = ""
        if motion == "rise":
            cy += 65*(1-u)
        elif motion == "slide":
            cx += 43*wave
            extra = rule(35, 285, w-35, 285, BRASS, 5)
        elif motion == "flip":
            sx = .18+.82*abs(math.cos(phase*math.pi))
            extra = rule(cx, 40, cx, h-60, BRASS, 5)
        elif motion == "pulse":
            sc *= .91+.10*math.cos(phase*math.pi*2)
        elif motion == "orbit":
            cx += 27*math.cos(phase*math.pi*2)
            cy += 22*wave
            extra = f'<ellipse cx="{w/2}" cy="160" rx="76" ry="64" fill="none" stroke="{BRASS}" stroke-width="3"/>'
        elif motion == "scan":
            x = 35+(w-70)*u
            extra = rule(35, 285, w-35, 285, BRASS, 5)
            extra += rule(x, 45, x, 280, "#a34030", 3)
        elif motion == "spin":
            angle = phase*360
            extra = f'<circle cx="{cx}" cy="{cy}" r="115" fill="none" stroke="{BRASS}" stroke-width="3"/>'
        outline = f'M12 {h} L12 35 Q12 12 35 12 H{w-35} Q{w-12} 12 {w-12} 35 V{h} Z'
        svg = f'<path d="{outline}" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
        svg += rule(35, h-45, w-35, h-45)
        svg += rule(w/2, h-35, cx, cy, BRASS, 6)
        svg += extra
        svg += (f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({angle:.2f}) scale({sc*sx:.4f} {sc:.4f})">'
                f'<g transform="translate(-120 -120)">{PROPS[prop]}</g></g>')
        svg += f'<circle cx="{w/2}" cy="{h-35}" r="7" fill="{BRASS}" stroke="{INK}"/>'
        svg += label(prop.replace("-", " ").upper(), w/2, h-15, 22)
        return svg, outline

    def stage(self, f, alpha, phase, scene=None):
        scene = scene or self.scene
        for i, prop in enumerate(scene["props"]):
            w, h = 330, 420 if i == 0 else 385
            x, depth = (-355, 155) if i == 0 else (12, 435)
            art, sil = self.mechanism(prop, scene["motion"] if i == 1 else "rise",
                                      phase, w, h)
            v.layer(f, depth, x, w, h, art, sil, alpha,
                    struts=((x+w*.24, h-48), (x+w*.76, h-48)))

    def frame(self, t):
        """The common opening, calendar turn and return-to-cover choreography."""
        scene_i = max(i for i,s in enumerate(self.timeline) if s["t0"]<=t+1e-7)
        timing = self.timeline[scene_i]
        self.scene = self.ep["scenes"][scene_i]
        cap = house.caption(timing["words"],t-timing["start"])
        alpha,g,p = v.OPEN,None,1.
        if t < vs.T_OPEN1:
            p = ease((t-vs.T_TIP)/(vs.T_OPEN1-vs.T_TIP))
            if t < vs.T_OPEN0:
                g = vs.fall_angle(t)
            else:
                alpha = vs.lid_angle(t)
        if t >= 58.35:
            cap = ""
            if t < 59.03:
                alpha = v.OPEN*(1-ease((t-58.35)/.68))
            else:
                q = ease((t-59.03)/.77)
                g,p = 90*q,1-q
        if t >= 59.80:
            g,p,cap = 90.,0.,""
        house.camera(p)
        f = v.new_frame()
        if g is not None:
            vs.closed_book_at(f,g,cover_fn=self.cover_scaled,spine_fn=self.spine)
            return v.compose(f,cap)
        alpha = max(.01,alpha)
        floor = self.floor(v.PWV,v.PHV)
        back = self.backdrop(v.PWV,v.PHV)
        phase = min(1.,max(0.,(t-timing["t0"]-house.FLIP)/max(1.,timing["end"]-timing["t0"]-house.FLIP)))
        if scene_i>0 and t-timing["t0"]<house.FLIP:
            old_scene = self.ep["scenes"][scene_i-1]
            house.turn_spread(f,(t-timing["t0"])/house.FLIP,floor,
                self.backdrop(v.PWV,v.PHV,old_scene),floor,back,
                lambda stage,a:self.stage(stage,a,1.,old_scene),
                lambda stage,a:self.stage(stage,a,phase),self.cover_scaled)
        else:
            house.open_spread(f,alpha,floor,back,
                lambda stage,a:self.stage(stage,a,phase),self.cover_scaled)
        return v.compose(f,cap)
