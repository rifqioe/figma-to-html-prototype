#!/usr/bin/env python3
"""Print content rows and element boxes of a 2x frame, in design points (px / 2).

Usage: python3 bbox.py <frame.png> [x0 y0 x1 y1]   (optional crop, in 2x px)
"""
import sys

import numpy as np
from PIL import Image


def runs(v):
    out, s = [], None
    for i, f in enumerate(v):
        if f and s is None:
            s = i
        if not f and s is not None:
            out.append((s, i))
            s = None
    return out + ([(s, len(v))] if s is not None else [])


def main() -> None:
    if len(sys.argv) not in (2, 6):
        sys.exit(__doc__)
    img = Image.open(sys.argv[1]).convert('RGB')
    ox = oy = 0
    if len(sys.argv) == 6:
        ox, oy, x1, y1 = map(int, sys.argv[2:6])
        img = img.crop((ox, oy, x1, y1))
    a = np.array(img).astype(int)
    bg = a[0, 0]  # local background, sampled at the crop's corner
    ink = np.abs(a - bg).sum(-1) > 12
    for y0, y1 in runs(ink.any(1)):
        cols = runs(ink[y0:y1].any(0))
        boxes = [((ox + c0) / 2, (ox + c1) / 2) for c0, c1 in cols]
        print(f"y {(oy + y0) / 2:g}-{(oy + y1) / 2:g} pt:", boxes)


if __name__ == '__main__':
    main()
