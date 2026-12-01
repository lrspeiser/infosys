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
        s1.cover_art = self.cover
        v.spine_top = self.spine
        v.backdrop_art = self.backdrop
        v.floor_page_art = self.floor

    def cover(self, w, h):
        title = self.ep["title"]
        return (f'<rect width="{w}" height="{h}" fill="#54231e"/>'
                f'<rect x="17" y="17" width="{w-34}" height="{h-34}" rx="10" fill="none" stroke="#c8a76a" stroke-width="3"/>'
                f'<rect x="28" y="28" width="{w-56}" height="{h-56}" fill="none" stroke="#967445"/>'
                + label("THE LIVING POP-UP", w/2, 103, 30, "#e5cc97")
                + label("ENCYCLOPEDIA", w/2, 143, 38, "#e5cc97")
                + f'<circle cx="{w/2}" cy="{h*.43}" r="149" fill="#d8c6a0" stroke="#c8a76a" stroke-width="6"/>'
                + emblem(self.ep["scenes"][0]["props"][0], w/2, h*.43, 1.05)
                + wrapped(title, 21, w/2, h*.69, 37, "#ead6a8")
                + label(f'VOLUME {self.ep["id"]:02d}', w/2, h-57, 25, "#e5cc97"))

    def spine(self, w, h):
        return (f'<rect width="{w}" height="{h}" fill="#54231e"/>'
                + rule(12, h/2, w-12, h/2)
                + label("THE LIVING ENCYCLOPEDIA", w/2, h*.68, min(22, h*.45), "#e5cc97"))

    def backdrop(self, w, h):
        return (f'<rect width="{w}" height="{h}" fill="url(#pageR)"/>'
                f'<rect x="25" y="25" width="{w-50}" height="{h-50}" fill="none" stroke="#b79f75" stroke-width="2"/>'
                + wrapped(self.scene["label"].upper(), 28, w/2, 145, 38)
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

    def stage(self, f, alpha, phase):
        for i, prop in enumerate(self.scene["props"]):
            w, h = 330, 420 if i == 0 else 385
            x, depth = (-355, 155) if i == 0 else (12, 435)
            art, sil = self.mechanism(prop, self.scene["motion"] if i == 1 else "rise",
                                      phase, w, h)
            v.layer(f, depth, x, w, h, art, sil, alpha,
                    struts=((x+w*.24, h-48), (x+w*.76, h-48)))

    @staticmethod
    def caption(words, elapsed):
        # Fixed strip, 1-2 lines. Only reveal words at measured start times.
        if not words or elapsed < words[0][1]:
            return ""
        chunks, chunk, line, lines = [], [], "", 1
        font = v.CAP_FONT
        for word, start, end in words:
            trial = (line+" "+word).strip()
            if font.getlength(trial) > 760 and line:
                lines += 1
                line = word
            else:
                line = trial
            if lines > 2:
                chunks.append(chunk)
                chunk, line, lines = [], word, 1
            chunk.append((word, start, end))
        if chunk:
            chunks.append(chunk)
        chosen = chunks[0]
        for ch in chunks:
            if elapsed >= ch[0][1]:
                chosen = ch
        shown = [w for w, st, _ in chosen if st <= elapsed]
        out, line = [], ""
        for word in shown:
            trial = (line+" "+word).strip()
            if font.getlength(trial) > 760 and line:
                out.append(line)
                line = word
            else:
                line = trial
        if line:
            out.append(line)
        return ('<rect x="63" y="1308" width="850" height="176" rx="17" fill="#e9dabc" '
                'stroke="#a88d62" stroke-width="2"/>'
                + "".join(label(line, 488, 1376+i*68, 62) for i, line in enumerate(out)))

    def frame(self, t):
        scene_i = max(i for i, s in enumerate(self.timeline) if s["t0"] <= t+1e-7)
        timing = self.timeline[scene_i]
        self.scene = self.ep["scenes"][scene_i]
        cap = self.caption(timing["words"], t-timing["start"])
        cover_look, open_look = (0, vs.NEAR-45, 494), (0, -280, 400)
        cover_at, open_at = (470, 820), (485, 760)
        alpha, g, p = v.OPEN, None, 1.
        if t < 1.65:
            if t < .28:
                g, p = 90., 0.
            elif t < .98:
                p = ease((t-.28)/.70)
                g = 90*(1-p)
            else:
                alpha = v.OPEN*ease((t-.98)/.67)
        elif scene_i > 0 and t-timing["t0"] < .62:
            q = (t-timing["t0"])/.62
            if q < .5:
                self.scene = self.ep["scenes"][scene_i-1]
                alpha = v.OPEN*(1-ease(q*2))
            else:
                alpha = v.OPEN*ease(q*2-1)
        if t >= 58.35:
            cap = ""
            if t < 59.03:
                alpha = v.OPEN*(1-ease((t-58.35)/.68))
            else:
                q = ease((t-59.03)/.77)
                g, p = 90*q, 1-q
        if t >= 59.80:
            g, p, cap = 90., 0., ""
        look = tuple(mix(a,b,p) for a,b in zip(cover_look,open_look))
        at = tuple(mix(a,b,p) for a,b in zip(cover_at,open_at))
        v.camera(mix(14,0,p), mix(6,16,p), mix(1,.98,p), look, at)
        f = v.new_frame()
        if g is not None:
            vs.closed_book_at(f, g)
            return v.compose(f, cap)
        alpha = max(.01, alpha)
        v.open_book(f, alpha)
        phase = min(1., max(0., (t-timing["t0"]-.62)/max(1., timing["end"]-timing["t0"]-.62)))
        if alpha > .05:
            self.stage(f, alpha, phase)
        return v.compose(f, cap, alpha)
