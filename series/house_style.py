"""House-style cover, spine and captions for the series.

The book, camera, calendar page turn and ending live in series/popup.py, which drives
each episode's own pop-up spreads (videos/<slug>/anim/scenes.py).
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "videos/gps-history/anim"))
import scene1 as s1
import vertical as v

COVERS = json.loads((ROOT / "style/covers.json").read_text())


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


def caption(words,elapsed,break_before=()):
    """Original torn paper strip and Baskerville type; actual voice timestamps."""
    if not words or elapsed < words[0][1]:
        return ""
    # Determine each entire two-row phrase before revealing individual words;
    # this keeps the strip stationary while words appear.
    chunks,chunk,line,lines = [],[],"",1
    for index,item in enumerate(words):
        if index in break_before and chunk:
            chunks.append(chunk)
            chunk,line,lines = [],"",1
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
