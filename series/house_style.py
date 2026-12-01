"""House-style book, captions and calendar page turn.

Uses the original GPS cover, geometry, stage folds, desk, lighting and typography.
The calendar leaf algorithm is adapted from gps-history/anim/vfilm.py's flip_state
and old_pass; topic-specific art is passed in rather than importing its GPS timeline.
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "videos/gps-history/anim"))
import scene1 as s1
import vertical as v
import vscene1 as vs

COVERS = json.loads((ROOT / "style/covers.json").read_text())
FLIP = .62
COVER_LOOK = (0, vs.NEAR - 45, 494)
COVER_AT = (470, 820)
STAGE_LOOK = (0, -280, 400)
STAGE_AT = (485, 760)


def gold_engraving(svg):
    """Draft emblem: convert the SVG motif to line engraving in the original gold."""
    root = ET.fromstring(svg)
    for parent in root.iter():
        for child in list(parent):
            if child.tag == "text":
                parent.remove(child)
    for node in root.iter():
        if node.tag in {"path","rect","ellipse","circle","line","polyline","polygon"}:
            node.set("fill", "none")
            node.set("stroke", "url(#gold)")
            node.set("stroke-width", "2.5")
        if node.tag == "g":
            node.set("stroke", "url(#gold)")
    return '<g transform="scale(.90) translate(-120 -120)">'+ET.tostring(root, encoding="unicode")+'</g>'


def cover(ep, props, w=652, h=864):
    art = COVERS[str(ep["id"])]
    if ep["id"] == 0:
        return s1.cover_art(w,h)  # GPS default is deliberately unchanged.
    return s1.cover_art(w,h,title=art["title"],subtitle=art["subtitle"],
                        volume=art["volume"],emblem=gold_engraving(props[art["emblem"]]))


def spine(ep,w,h):
    return v.spine_top(w,h,title=COVERS[str(ep["id"])]["title"].replace("\n"," "))


def camera(p):
    look = tuple(s1.lerp(a,b,p) for a,b in zip(COVER_LOOK,STAGE_LOOK))
    at = tuple(s1.lerp(a,b,p) for a,b in zip(COVER_AT,STAGE_AT))
    v.camera(s1.lerp(14,0,p),s1.lerp(6,14,p),s1.lerp(1,1.22,p),look,at)


def stage_frame():
    f = s1.mp.Frame()
    f.sh = {"floor": [], "back": []}
    return f


def clipped(poly, items, uid):
    if not items:
        return ""
    return (f'<clipPath id="{uid}"><polygon points="{poly}"/></clipPath>'
            f'<g clip-path="url(#{uid})">{"".join(items)}</g>')


def draw_pieces(f, stage):
    for _, svg in sorted(stage.stage,key=lambda item:-item[0]):
        f.add(svg)


def open_spread(f,alpha,floor_art,back_art,draw,cover_fn):
    """The canonical cover and book block, with a topic's own paper spread."""
    vs.floor_half(f,floor_art)
    stage = stage_frame()
    _, direction = v.hinge(alpha)
    inside = alpha > .5 and s1.facing(direction((0,0,-1)))
    if inside:
        draw(stage,alpha)
    floor,back = v.surfaces(alpha)
    f.add(clipped(floor,stage.sh["floor"],"spread_floor"))
    vs.lid(f,alpha,back_art,cover_fn=cover_fn)
    if inside:
        f.add(clipped(back,stage.sh["back"],"spread_back"))
        draw_pieces(f,stage)


def turn_spread(f, progress, old_floor, old_back, new_floor, new_back,
                old_draw, new_draw, cover_fn):
    """Calendar leaf folds the old pop-up while the new one rises; same 0.62 s as GPS."""
    u = min(1.,max(0.,progress))
    phi = v.OPEN*s1.ease_io(u)
    vs.floor_half(f,new_floor)
    P,V = v.hinge(phi)
    new_visible = phi > .5 and s1.facing(V((0,0,-1)))
    new_stage = stage_frame()
    if new_visible:
        new_draw(new_stage,phi)
        floor,_ = v.surfaces(phi)
        f.add(clipped(floor,new_stage.sh["floor"],"turn_new_floor"))
    # Old spread is drawn in the turning leaf's reference frame, as in vfilm.old_pass.
    mp = s1.mp
    save = dict(mp.CAM)
    az = math.degrees(math.atan2(save["sa"],save["ca"]))
    el = math.degrees(math.asin(save["se"]))
    try:
        mp.set_cam(az,el-phi)
        mp.CAM.update(S=save["S"],CX=save["CX"],CY=save["CY"])
        alpha = v.OPEN-phi
        vs.lid(f,alpha,old_back,cover_fn=cover_fn)
        if alpha > .5:
            old_stage = stage_frame()
            old_draw(old_stage,alpha)
            floor,back = v.surfaces(alpha)
            f.add(clipped(back,old_stage.sh["back"],"turn_old_back"))
            if s1.facing((0,0,1)):
                f.add(s1.place((-v.PWV/2,0,0),(1,0,0),(0,-1,0),old_floor))
                f.add(clipped(floor,old_stage.sh["floor"],"turn_old_floor"))
            draw_pieces(f,old_stage)
    finally:
        mp.CAM.clear()
        mp.CAM.update(save)
    if new_visible:
        f.add(s1.place(P((-v.PWV/2,-v.PHV,0)),V((1,0,0)),V((0,1,0)),new_back))
        _,back = v.surfaces(phi)
        shade = .16*math.sin(math.pi*u)
        if shade>.005:
            f.add(f'<polygon points="{back}" fill="#000" opacity="{shade:.3f}"/>')
        f.add(clipped(back,new_stage.sh["back"],"turn_new_back"))
        draw_pieces(f,new_stage)


def caption(words,elapsed):
    """Original torn paper strip and Baskerville type; actual voice timestamps."""
    if not words or elapsed < words[0][1]:
        return ""
    # Determine each entire two-row phrase before revealing individual words;
    # this keeps the strip stationary while words appear.
    chunks,chunk,line,lines = [],[],"",1
    for item in words:
        word = item[0]
        trial = (line+" "+word).strip()
        if line and v.CAP_FONT.getlength(trial)>v.CAP_MAXW:
            lines += 1
            line = word
        else:
            line = trial
        if lines>2:
            chunks.append(chunk)
            chunk,line,lines = [],word,1
        chunk.append(item)
    if chunk:
        chunks.append(chunk)
    current = chunks[0]
    for ch in chunks:
        if elapsed >= ch[0][1]:
            current = ch
    shown = sum(start <= elapsed for _,start,_ in current)
    return v.caption(" ".join(word for word,_,_ in current),shown/len(current))
