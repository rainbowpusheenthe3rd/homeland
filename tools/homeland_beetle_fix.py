"""Erases each stag beetle's third mandible in dream_acorn.tga (a stag beetle has two; Luke, 28 Nov 2026: "three stabby bits"). The painted source still has three, so rerun this after a re-cut.

Usage: python tools/homeland_beetle_fix.py <in.tga> <out.tga> <preview.png>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

src, out, preview = sys.argv[1:4]
img = Image.open(src).convert("RGBA")
im = np.array(img).astype(int)
r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
orange = (a > 40) & (r > 120) & (r - b > 70) & (g < r * 0.75)
# (box, the extra mandible's x range): left beetle's far-left prong; right beetle's far-right prong (its mirror)
JOBS = (((20, 420, 90, 470), (44, 53)), ((422, 420, 492, 470), (457, 467)))
erase = np.zeros(orange.shape, bool)
for (x0, y0, x1, y1), (ex0, ex1) in JOBS:
    m = np.zeros_like(orange)
    m[y0:y1, x0:x1] = orange[y0:y1, x0:x1]
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if ex0 <= xs.mean() <= ex1 and ys.mean() < 450:  # above the head: a mandible, not the body
            erase |= lab == k
# the prong's soft edge: 2 px around it, only where the pixel is translucent or horn-coloured (never the dark head)
grown = ndimage.binary_dilation(erase, iterations=3)
edge = grown & ~erase & ((a < 200) | ((r > 60) & (r - b > 25)))
erase |= edge
im[..., 3][erase] = 0
fixed = Image.fromarray(im.astype("uint8"), "RGBA")
fixed.save(out)
bg = Image.new("RGBA", fixed.size, (20, 30, 25, 255))
bg.alpha_composite(fixed)
row = Image.new("RGBA", (880, 400))
for i, (x0, y0) in enumerate(((20, 420), (422, 420))):
    row.paste(bg.crop((x0, y0, x0 + 70, y0 + 64)).resize((420, 384), Image.LANCZOS), (i * 450, 0))
row.save(preview)
print("erased", int(erase.sum()), "px")
