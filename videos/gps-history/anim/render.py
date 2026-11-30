"""Render SVG frames to PNG with headless Chrome, several at a time.

usage: python3 render.py <svg dir> <png dir> [workers]
Each worker keeps its own Chrome profile folder so they don't collide.
"""
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def size(svg):
    """The frame size from the SVG's own width/height (1920x1080 landscape, 1080x1920 vertical)."""
    m = re.search(r'width="(\d+)" height="(\d+)"', svg.read_text()[:400])
    return f"{m.group(1)},{m.group(2)}" if m else "1920,1080"


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 9
    dst.mkdir(parents=True, exist_ok=True)
    svgs = sorted(src.glob("*.svg"))
    profiles = Path(tempfile.mkdtemp(prefix="chrome-render-"))
    failed = []

    def run(k):
        prof = profiles / f"p{k}"
        for svg in svgs[k::workers]:
            out = dst / (svg.stem + ".png")
            out.unlink(missing_ok=True)
            for attempt in range(3):   # a hung Chrome (e.g. after the Mac sleeps) is killed and retried
                try:
                    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                        f"--user-data-dir={prof}", f"--window-size={size(svg)}",
                                        f"--screenshot={out}", svg.resolve().as_uri()],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
                    if r.returncode == 0 and out.exists():
                        break
                except subprocess.TimeoutExpired:
                    pass
            else:
                failed.append(svg.name)

    threads = [threading.Thread(target=run, args=(k,)) for k in range(workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    print(f"rendered {len(svgs) - len(failed)}/{len(svgs)} frames into {dst}")
    if failed:
        print("failed:", " ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
