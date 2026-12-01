"""Portable structural and cover regression tests (no Mac font dependency)."""
import ast
import json
import unittest
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
GPS=ROOT/"videos/gps-history/anim"


def function(path,name):
    """Execute only the pure artwork function to test without importing Mac fonts."""
    tree=ast.parse(path.read_text())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    ns={"escape":escape,"HEAD":"'Big Caslon', Baskerville, serif","FONT":"Baskerville, serif"}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),"exec"),ns)
    return ns[name]


class StyleTests(unittest.TestCase):
    def test_cover_catalog(self):
        rows=json.loads((ROOT/"style/covers.json").read_text())
        props=json.loads((ROOT/"series/props.json").read_text())
        self.assertEqual(set(rows),{str(i) for i in range(30)})
        fn=function(GPS/"scene1.py","cover_art")
        original=fn(652,864)
        self.assertIn(">GPS</text>",original)
        self.assertIn(">VOLUME G</text>",original)
        self.assertIn("url(#mottle)",original)
        self.assertIn(">An Illustrated Encyclopedia</text>",original)
        for i,row in rows.items():
            self.assertIn(row["emblem"],props)
            self.assertLessEqual(len(row["title"].splitlines()),2)
            art=fn(652,864,title=row["title"],subtitle=row["subtitle"],
                   volume=row["volume"],emblem='<circle r="8"/>')
            ET.fromstring("<svg>"+art+"</svg>")
            self.assertIn('fill="#5c1a15"',art)
            self.assertIn('x="34" y="34"',art)
            self.assertIn('x="46" y="46"',art)
            self.assertIn('y1="418"',art)
            self.assertIn('y1="612"',art)
            self.assertIn('>VOLUME '+row["volume"]+'</text>',art)

    def test_original_spine_default(self):
        fn=function(GPS/"vertical.py","spine_top")
        self.assertIn('font-size="34" letter-spacing="6" fill="url(#gold)">GPS</text>',fn(815,90))
        ET.fromstring("<svg>"+fn(815,90,title="AT&T")+"</svg>")

    def test_reference_images_identical(self):
        pairs={
            "reference/book-cover.png":"popup-01-cover.png",
            "reference/pop-up-illustration.png":"popup-04.png",
            "reference/vertical-open-spread.png":"vertical-scene1-full.png",
            "reference/vertical-scene-test.png":"vertical-test-scene1.png",
            "rejected/high-camera-angle.png":"v2-high-angle-frame.png",
            "rejected/cropped-landscape.png":"vertical-problem.png",
            "rejected/early-python-treatment.png":"v1-python-style-frame.png",
        }
        for target,source in pairs.items():
            self.assertEqual((ROOT/"style"/target).read_bytes(),
                             (ROOT/"videos/gps-history/frame"/source).read_bytes(),target)

    def test_all_modified_python_parses(self):
        for rel in ["series/house_style.py","series/popup.py","series/sound.py",
                    "videos/cosmic-pigeons/anim/scenes.py",
                    "tools/extract_style_frames.py","tools/series_video.py","tools/music_check.py",
                    "videos/gps-history/anim/scene1.py","videos/gps-history/anim/vertical.py",
                    "videos/gps-history/anim/vscene1.py"]:
            ast.parse((ROOT/rel).read_text(),filename=rel)


if __name__=="__main__":
    unittest.main()
