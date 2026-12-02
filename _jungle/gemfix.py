# -*- coding: utf-8 -*-
"""第三轮：宝石类/代币类图标统一到丛林色系（零积分）。

处理对象：
    所有 *Ruby* 系列（粉红宝石 + 深蓝底座）  -> 琥珀珠 + 深翡翠底座
    lootKingToken（金色四角星）              -> 果核徽章
    attack_ico（金色小剑）                   -> 石刃
"""
import os, sys, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jkit import *  # noqa
from jkit import _leaf_poly
from iconfix import blank, finish, disc_base, SS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = os.path.join(ROOT, "_jungle", "icon_fix2")
os.makedirs(OUTD, exist_ok=True)

# 色相映射：品红/紫 -> 琥珀金；蓝/靛 -> 丛林绿；红 -> 暖赭
GEM_ANCHORS = [
    (0, 8), (18, 20), (35, 38), (55, 46),
    (95, 118), (130, 132), (165, 146),
    (195, 152), (225, 150), (255, 142),
    (285, 34), (310, 40), (330, 40), (348, 34),
]


def recolor_gem(im):
    out = remap_hue(im, GEM_ANCHORS, sat_mul=1.05, val_gamma=1.02)
    return out


def make_king_token(size=(47, 49)):
    """果核徽章：深翡翠圆 + 琥珀果核 + 叶饰（替代金色四角星）"""
    im = disc_base(size, FOREST_L, FOREST_D, LIME, 2.2, 1.8)
    f = SS
    cx, cy = size[0] * f / 2, size[1] * f / 2
    R = min(size) * f * 0.5
    d = ImageDraw.Draw(im)
    r = R * 0.52
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=with_a(INK, 255))
    grad = rgrad(im.size, AMBER_L, AMBER_D, 0.44, 0.30, 1.35)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86], fill=255)
    im.paste(grad, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r * 0.52, cy - r * 0.62, cx - r * 0.04, cy - r * 0.14],
              fill=with_a(mix(AMBER_L, WHITE, 0.6), 235))
    # 顶部小叶
    for s in (-1, 1):
        pts = _leaf_poly(cx + s * r * 0.34, cy - r * 0.92, r * 0.46, r * 0.26, 90 + s * 46, 12)
        d.polygon(pts, fill=with_a(INK, 255))
        pts2 = _leaf_poly(cx + s * r * 0.34, cy - r * 0.92, r * 0.36, r * 0.19, 90 + s * 46, 12)
        d.polygon(pts2, fill=with_a(LIME, 255))
    return finish(im, size, f)


def make_attack_ico(size=(26, 26)):
    """攻击标记：三道爪痕（替代金色小剑，26px 下更清晰）"""
    f = SS * 4
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    S = min(W, H) * f * 0.5
    for k in range(3):
        off = (k - 1) * S * 0.46
        # 每道痕：上细下粗的斜条
        pts = [(cx + off - S * 0.20, cy - S * 0.86),
               (cx + off + S * 0.02, cy - S * 0.80),
               (cx + off + S * 0.30, cy + S * 0.86),
               (cx + off - S * 0.02, cy + S * 0.78)]
        # 让爪痕整体倾斜（越往下越偏右）
        pts = [(x + (y - cy) * 0.30, y) for x, y in pts]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.polygon(pts, fill=INK)
        ax = cx + off + S * 0.05
        inner = []
        for x, y in pts:
            vx, vy = x - ax, y - cy
            L = max(1e-6, math.hypot(vx, vy))
            kk = max(0.0, (L - 2.0 * f) / L)
            inner.append((ax + vx * kk, cy + vy * kk))
        d.polygon(inner, fill=AMBER_L if k == 1 else LIME_L)
        im.alpha_composite(lay)
    return finish(im, size, f)


def main():
    jobs = []
    for p in sorted(glob.glob(os.path.join(ROOT, "Assets/Resources/UI/*Ruby*.png"))):
        jobs.append((p, "gem"))
    for p in sorted(glob.glob(os.path.join(ROOT, "Assets/Resources/UI/shopProductRubies*.png"))):
        jobs.append((p, "gem"))
    jobs.append((os.path.join(ROOT, "Assets/Sprites/lootKingToken.png"), "token"))
    jobs.append((os.path.join(ROOT, "Assets/Sprites/attack_ico.png"), "sword"))

    for src, kind in jobs:
        if not os.path.exists(src):
            print("SKIP", src)
            continue
        orig = Image.open(src).convert("RGBA")
        if kind == "gem":
            new = recolor_gem(orig)
        elif kind == "token":
            new = make_king_token(orig.size)
        else:
            new = make_attack_ico(orig.size)
        if new.size != orig.size:
            new = new.resize(orig.size, Image.LANCZOS)
        new.save(os.path.join(OUTD, os.path.basename(src)), optimize=True)
        print("OK", os.path.basename(src), kind, orig.size)


if __name__ == "__main__":
    main()
