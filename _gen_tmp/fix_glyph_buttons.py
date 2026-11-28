# -*- coding: utf-8 -*-
"""Redraw circular glyph buttons (close X / options gear / pause bars) in theme."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import sys
sys.path.insert(0, os.path.dirname(__file__))
from pil_ui import make_button, alpha_of, erode, RED_L, RED_D, GOLD_D, CREAM, INK

ROOT = r"D:/unitystudy/project/小小RPG"
S = os.path.join(ROOT, "Assets", "Sprites")

def glyph_layer(w, h, kind):
    S = 4
    W, H = w * S, h * S
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    R = W * 0.30
    lw = max(3 * S, int(W * 0.055))
    if kind == "close":
        r = R * 0.8
        d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=255, width=lw)
        d.line([(cx + r, cy - r), (cx - r, cy + r)], fill=255, width=lw)
    elif kind == "pause":
        bw = W * 0.11
        gap = W * 0.055
        hgt = R * 1.5
        d.rounded_rectangle([cx - gap / 2 - bw, cy - hgt / 2, cx - gap / 2, cy + hgt / 2], radius=bw // 2, fill=255)
        d.rounded_rectangle([cx + gap / 2, cy - hgt / 2, cx + gap / 2 + bw, cy + hgt / 2], radius=bw // 2, fill=255)
    elif kind == "gear":
        r_out = R
        d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=255, width=lw)
        import math
        for k in range(8):
            a = k * math.pi / 4
            x1 = cx + (r_out - lw * 0.6) * math.cos(a)
            y1 = cy + (r_out - lw * 0.6) * math.sin(a)
            x2 = cx + (r_out + lw * 0.9) * math.cos(a)
            y2 = cy + (r_out + lw * 0.9) * math.sin(a)
            d.line([(x1, y1), (x2, y2)], fill=255, width=int(lw * 1.1))
        r_in = r_out * 0.42
        d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=255, width=lw)
    return im.resize((w, h), Image.LANCZOS)

def main():
    for name, kind in [("btn_close", "close"), ("btn_options", "gear"), ("btn_pause", "pause")]:
        p = os.path.join(S, name + ".png")
        img = Image.open(p).convert("RGBA")
        w, h = img.size
        base = make_button(img, top=RED_L, bottom=RED_D, edge=GOLD_D, edge_w=3, highlight=True)
        base = np.asarray(base).astype(np.float32)
        g = np.asarray(glyph_layer(w, h, kind)).astype(np.float32) / 255.0
        cream = np.array(CREAM, np.float32)
        base[..., :3] = base[..., :3] * (1 - g[..., None]) + cream * g[..., None]
        base[..., 3] = np.clip(base[..., 3] + g * 255 * (base[..., 3] == 0), 0, 255)
        Image.fromarray(base.astype(np.uint8), "RGBA").save(p)
        print("glyph button", name)

if __name__ == "__main__":
    main()
