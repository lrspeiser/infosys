"""Find one-frame blinks in a rendered sequence: a frame that differs from both neighbours while
the neighbours match each other. Also reports any frame missing from the sequence.

  python3 flicker_check.py vpngF [fps]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

folder = Path(sys.argv[1])
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
files = sorted(folder.glob("f*.png"))
nums = [int(f.stem[1:]) for f in files]
missing = sorted(set(range(max(nums) + 1)) - set(nums))
small = [np.asarray(Image.open(f).convert("L").resize((108, 192), Image.BILINEAR), dtype=np.float32) for f in files]
scores = []
for i in range(1, len(small) - 1):
    d1 = np.abs(small[i] - small[i - 1]).mean()
    d2 = np.abs(small[i + 1] - small[i]).mean()
    d3 = np.abs(small[i + 1] - small[i - 1]).mean()
    scores.append((min(d1, d2) - d3, i))
scores.sort(reverse=True)
print("frames:", len(files), "missing:", missing[:20])
print("largest one-frame blinks (score, frame, seconds):")
for sc, i in scores[:12]:
    print(f"  {sc:6.2f}  f{nums[i]:04d}  {nums[i] / fps:6.2f} s")
