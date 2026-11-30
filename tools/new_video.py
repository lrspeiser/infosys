"""Start a new video folder.

  python3 tools/new_video.py <slug> "Working title" [--from gps-history]

Creates videos/<slug>/ with the template README and script, an empty output/ folder, and a copy
of the source video's code (anim/*.py, frame/make_popup_frame.py and build.sh): the book, camera, page flips,
pop-up pieces, captions, sound mix, renderer and checks. The copied scene code still tells the
source video's story; rewrite it for the new one. Narration, music and finished films are not copied.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"

ap = argparse.ArgumentParser()
ap.add_argument("slug", help="folder name, lowercase with hyphens, e.g. moon-landing")
ap.add_argument("title", help="working title")
ap.add_argument("--from", dest="source", default="gps-history", help="video folder to copy the code from")
args = ap.parse_args()

if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.slug):
    sys.exit("slug must be lowercase letters, digits and hyphens, e.g. moon-landing")
src = VIDEOS / args.source
dst = VIDEOS / args.slug
if not src.is_dir():
    sys.exit(f"no video folder {src}")
if dst.exists():
    sys.exit(f"{dst} already exists")

for sub in ("anim/vo", "anim/vo11", "anim/music", "frame", "output", "notes"):
    (dst / sub).mkdir(parents=True)
for f in sorted((src / "anim").glob("*.py")):
    shutil.copy2(f, dst / "anim" / f.name)
shutil.copy2(src / "frame" / "make_popup_frame.py", dst / "frame" / "make_popup_frame.py")
build = (src / "build.sh").read_text().replace(args.source, args.slug)
(dst / "build.sh").write_text(build)
(dst / "build.sh").chmod(0o755)
for name in ("README.md", "script.md"):
    text = (VIDEOS / "_template" / name).read_text()
    (dst / name).write_text(text.replace("[Title]", args.title).replace("[TITLE]", args.title.upper()).replace("[slug]", args.slug))

print(f"created {dst.relative_to(ROOT)}")
print("next: write script.md, then follow HOW_TO_MAKE_A_VIDEO.md (and add the video to the table in README.md)")
