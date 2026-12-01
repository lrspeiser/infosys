"""The series film engine: the GPS master's book, camera, calendar flip, ending and captions, with each
episode's own pop-up worlds.

Every episode supplies `videos/<slug>/anim/scenes.py` with, for each of its six spreads, a painted
backdrop page, an encyclopedia entry for the floor page, and a stage function that builds the spread out
of shaped paper pieces (the objects themselves, cut to their outlines) standing at several depths, hung
on wires and driven by visible tabs, struts, tracks and cranks. There is no generic card fallback.

The drawing helpers are the GPS film's own (videos/gps-history/anim/vfilm.py): `piece`, `pull`,
`fplace`, `on_back`, `fwire`, `vbanner`, `vtag`, `vpin`, `hills_art`, `plate`, `floor_art`.
"""
import importlib.util
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "videos/gps-history/anim"))
import film as fh          # noqa: E402  GPS art helpers (people, tags, arches, uid)
import scene1 as s1        # noqa: E402
import vertical as v       # noqa: E402
import vscene1 as vs       # noqa: E402
import vfilm as vf         # noqa: E402  GPS pop-up mechanisms
from scene1 import mp, INK, box, edges, solid, facing, ease_in, ease_out, ease_io, prog, smooth, lerp, back  # noqa: E402
from vertical import W, H, CWV, PWV, PHV, OPEN  # noqa: E402
from series import house_style as house  # noqa: E402
from series.sound import closing  # noqa: E402

FLIP = vf.FLIP
NEAR = vs.NEAR
KEYS = vs.KEYS[:5]                                             # the GPS opening camera, up to the open spread


def load_scenes(slug):
    path = ROOT / "videos" / slug / "anim" / "scenes.py"
    if not path.is_file():
        raise ValueError(f"{slug} has no pop-up scenes yet: write {path.relative_to(ROOT)} "
                         "(see HOW_TO_MAKE_A_VIDEO.md, 'What a spread is made of').")
    spec = importlib.util.spec_from_file_location(f"scenes_{slug.replace('-', '_')}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Cue:
    """Timing for one spread, in seconds from the moment its page starts to turn.

    `word(i)` is when the i-th word of the narration starts: the voice's own timing when it has been
    recorded, otherwise an estimate spread over the read by word length (silent drafts only)."""

    def __init__(self, scene, timing, nxt_t0):
        self.t0 = timing["t0"]
        self.start = timing["start"] - self.t0
        self.end = timing["end"] - self.t0
        self.D = nxt_t0 - self.t0
        self.text = scene["vo"].split()
        if timing["words"]:
            self.times = [self.start + w[1] for w in timing["words"]]
        else:
            lens = [len(w) + 2 for w in self.text]
            tot = sum(lens)
            acc, self.times = 0, []
            for n in lens:
                self.times.append(self.start + (self.end - self.start) * acc / tot)
                acc += n

    def word(self, i):
        i = max(0, min(len(self.times) - 1, i if i >= 0 else len(self.times) + i))
        return self.times[i]

    def at(self, text, nth=0):
        """When the word containing `text` is spoken (the nth such word)."""
        key = text.lower()
        hits = [i for i, w in enumerate(self.text) if key in w.lower()]
        if not hits:
            raise KeyError(f"'{text}' is not in this spread's narration")
        return self.word(hits[min(nth, len(hits) - 1)])


class PopupFilm:
    def __init__(self, ep, timeline):
        self.ep = ep
        self.tl = timeline
        self.sc = load_scenes(ep["slug"])
        self.c0, self.c1, self.s0, self.s1, self.total = closing(timeline)
        nxt = [s["t0"] for s in timeline[1:]] + [self.c0]
        self.cues = [Cue(scene, t, n) for scene, t, n in zip(ep["scenes"], timeline, nxt)]
        self.back = [self.sc.backdrop(k) for k in range(6)]
        self.floor = [self.sc.floor(k) for k in range(6)]
        cover = f'<g transform="scale({v.K})">{house.cover(ep, house_props(), 652, 864)}</g>'
        self.cover_fn = lambda w, h: cover
        self.spine_fn = lambda w, h: house.spine(ep, w, h)
        v.camera(0, 14, 1.42, (0, 0, 0), (540, 1450))
        self.P0 = mp.proj(vs.REF)

    # ------------------------------------------------------------ camera, as in vfilm.cam_params
    def base(self, tl, D):
        S = 1.42 + 0.035 * smooth(prog(tl, FLIP, D))
        k = S / 1.42
        A = (540.0, 760.0)
        return (0.0, 14.0, S, (A[0] + (self.P0[0] - A[0]) * k, A[1] + (self.P0[1] - A[1]) * k))

    @staticmethod
    def keys(t):
        for i in range(len(KEYS) - 1):
            if t <= KEYS[i + 1][0] or i == len(KEYS) - 2:
                break
        t0, *a = KEYS[i]
        t1, *b = KEYS[i + 1]
        return mix(a, b, smooth(prog(t, t0, t1)))

    def cam(self, t, k):
        c = self.cues[k]
        tl = t - c.t0
        if t >= self.s0:
            return mix(self.base(self.s0 - c.t0, c.D), self.keys(0.0), smooth(prog(t, self.s0, self.s1)))
        if k == 0:
            if t < KEYS[-1][0]:
                return self.keys(t)
            return mix(self.keys(KEYS[-1][0]), self.base(tl, c.D), smooth(prog(t, KEYS[-1][0], KEYS[-1][0] + 1.6)))
        if tl < FLIP:
            p = self.cues[k - 1]
            return mix(self.base(p.D, p.D), self.base(FLIP, c.D), smooth(prog(tl, 0, FLIP)))
        return self.base(tl, c.D)

    # ------------------------------------------------------------ the book
    def lid_block(self, F, alpha, art):
        P, Vv = v.hinge(alpha)
        box(F, -CWV / 2, CWV / 2, NEAR, 12, 35, 45, {"top": self.cover_fn, "tail": solid("#3a110d"), "left": solid("#46150f"), "right": solid("#46150f")}, P, Vv)
        box(F, -PWV / 2, PWV / 2, -PHV, 0, 0, 35, {"tail": edges(), "left": edges(), "right": edges()}, P, Vv)
        if facing(Vv((0, 0, -1))):
            F.add(vf.leaf_under(P, Vv, art))

    def build(self, k, st, tl, al):
        self.sc.stage(k, st, tl, al, self.cues[k])

    def open_state(self, F, k, tl, alpha):
        vf.floor_block(F, self.floor[k])
        P, Vv = v.hinge(alpha)
        inside = alpha > 1.0 and facing(Vv((0, 0, -1)))
        st = vf.new_stage()
        if inside:
            self.build(k, st, tl, alpha)
        fl, bk = v.surfaces(alpha)
        F.add(vf.clipped(fl, st.sh["floor"]))
        self.lid_block(F, alpha, self.back[k])
        if inside:
            F.add(vf.clipped(bk, st.sh["back"]))
            for _, svg in sorted(st.stage, key=lambda s: -s[0]):
                F.add(svg)

    def old_pass(self, F, kp, phi0):
        """The previous spread folding shut against its backdrop as the leaf rises (vfilm.old_pass)."""
        save = dict(mp.CAM)
        az = math.degrees(math.atan2(save["sa"], save["ca"]))
        el = math.degrees(math.asin(save["se"]))
        mp.set_cam(az, el - phi0)
        mp.CAM.update(S=save["S"], CX=save["CX"], CY=save["CY"])
        try:
            al = OPEN - phi0
            self.lid_block(F, al, self.back[kp])
            if al > 0.5:
                st = vf.new_stage()
                self.build(kp, st, self.cues[kp].D, al)
                fl, bk = v.surfaces(al)
                F.add(vf.clipped(bk, st.sh["back"]))
                if facing((0, 0, 1)):
                    F.add(s1.place((-PWV / 2, 0, 0), (1, 0, 0), (0, -1, 0), self.floor[kp]))
                    F.add(vf.clipped(fl, st.sh["floor"]))
                for _, svg in sorted(st.stage, key=lambda s: -s[0]):
                    F.add(svg)
        finally:
            mp.CAM.clear()
            mp.CAM.update(save)

    def flip_state(self, F, k, tl):
        """The calendar leaf: the floor page swings up, folding the old pop-up away as the new one rises."""
        u = prog(tl, 0, FLIP)
        phi = OPEN * ease_io(u)
        vf.floor_block(F, self.floor[k])
        P, Vv = v.hinge(phi)
        new_vis = phi > 0.5 and facing(Vv((0, 0, -1)))
        st = vf.new_stage()
        if new_vis:
            self.build(k, st, tl, phi)
            F.add(vf.clipped(vf.floor_poly(), st.sh["floor"]))
        self.old_pass(F, k - 1, phi)
        if new_vis:
            F.add(vf.leaf_under(P, Vv, self.back[k]))
            shade = 0.16 * math.sin(math.pi * u)
            if shade > 0.005:
                F.add(f'<polygon points="{vf.leaf_poly(phi)}" fill="#000" opacity="{shade:.3f}"/>')
            F.add(vf.clipped(vf.leaf_poly(phi), st.sh["back"]))
            for _, svg in sorted(st.stage, key=lambda s: -s[0]):
                F.add(svg)

    def closed(self, F, g):
        vs.closed_book_at(F, g, cover_fn=self.cover_fn, spine_fn=self.spine_fn)

    # ------------------------------------------------------------ frame
    def frame(self, t):
        fh._uid[0] = 0
        k = max(i for i, s in enumerate(self.tl) if s["t0"] <= t + 1e-7)
        c = self.cues[k]
        tl = t - c.t0
        p = self.cam(t, k)
        v.camera(p[0], p[1], p[2], vs.REF, p[3])
        F = v.new_frame()
        shake = (0.0, 0.0)
        cap = house.caption(self.tl[k]["words"], t - self.tl[k]["start"],
                            self.ep["scenes"][k].get("caption_breaks", ()))
        if t >= self.c0:
            cap = ""
            if t < self.s0:
                self.open_state(F, 5, t - self.cues[5].t0, OPEN * (1 - ease_in(prog(t, self.c0, self.c1))))
            else:
                g = 90 * ease_out(prog(t, self.s0, self.s1))
                g += 2.5 * math.sin(math.pi * prog(t, self.s1 - 0.15, self.s1 + 0.12)) * (g > 89)
                self.closed(F, min(g, 92.0))
            shake = vf.shake_at(t, self.c1, 9)
        elif k == 0 and t < vs.T_OPEN0:
            self.closed(F, vs.fall_angle(t))
            if hasattr(self.sc, "peek"):
                self.sc.peek(F, t)
            F.add(vs.dust(t))
            shake = vf.shake_at(t, vs.T_LAND, 8)
        elif k == 0:
            self.open_state(F, 0, tl, vs.lid_angle(t))
            F.add(vs.dust(t))
            shake = vf.shake_at(t, vs.T_LAND, 8)
        elif tl < FLIP:
            self.flip_state(F, k, tl)
        else:
            self.open_state(F, k, tl, OPEN)
        extra = getattr(self.sc, "DEFS", "")
        return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
                          fh.film_defs(), v.EXTRA, vf.DEFS_V, extra,
                          f'<g filter="url(#grain)"><g transform="translate({shake[0]:.1f} {shake[1]:.1f})">'] + F.o +
                         ["</g></g>", f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>',
                          f'<rect width="{W}" height="{H}" fill="url(#vignette)"/>', cap, "</svg>"])


def mix(a, b, u):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u), (lerp(a[3][0], b[3][0], u), lerp(a[3][1], b[3][1], u)))


_PROPS = []


def house_props():
    """Cover emblems only (style/covers.json names one per volume)."""
    if not _PROPS:
        import json
        _PROPS.append(json.loads((ROOT / "series/props.json").read_text()))
    return _PROPS[0]
