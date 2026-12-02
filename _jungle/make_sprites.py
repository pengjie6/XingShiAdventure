# -*- coding: utf-8 -*-
"""把免费工具生成的立绘（_hero_v10.png，已抠图去水印）派生为全部游戏精灵"""
import os
from PIL import Image, ImageFilter

SRC = "_jungle/_hero_v10.png"
SPR = "Assets/Sprites"
UI = "Assets/Resources/heroes"
OUTLINE = (58, 38, 26, 255)

FRAMES = {
    "idle":      (0,   0.00, 0, 1.00),
    "win":       (0,   0.00, 1, 1.00),
    "attack":    (-8,  0.02, 0, 0.99),
    "dodge":     (9,  -0.04, 0, 1.00),
    "hit01":     (13,  0.00, 0, 1.00),
    "hit02":     (30, -0.02, 0, 1.00),
    "death01":   (17,  0.00, 0, 1.00),
    "death02":   (64,  0.00, 0, 1.00),
    "death03":   (84,  0.00, 0, 0.96),
    "jump":      (-3,  0.00,-3, 0.97),
    "run01":     (-5,  0.02, 0, 1.00),
    "run02":     (-5, -0.02, 0, 1.00),
    "surprised": (0,   0.00,-1, 1.00),
    "weapon":    (0,   0.02, 0, 1.00),
}


def base_img():
    im = Image.open(SRC).convert("RGBA")
    bb = im.split()[3].point(lambda v: 255 if v > 60 else 0).getbbox()
    return im.crop(bb)


BASE = base_img()


def fit(height, x_stretch=1.16):
    r = height / BASE.height
    return BASE.resize((max(1, int(BASE.width * r * x_stretch)), int(height)), Image.LANCZOS)


def add_outline(img):
    al = img.split()[3]
    grow = al.filter(ImageFilter.MaxFilter(3))
    o = Image.new("RGBA", img.size, OUTLINE)
    o.putalpha(grow)
    o.alpha_composite(img)
    return o


def put(body, size, dy=0, dx=0):
    tw, th = size
    cv = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    cv.alpha_composite(body, ((tw - body.width) // 2 + int(dx), th - body.height + int(dy)))
    return cv


def main():
    # 1) 全部动作帧
    for name, (rot, px, dy, sc) in FRAMES.items():
        path = os.path.join(SPR, f"hero00_{name}.png")
        if not os.path.exists(path):
            continue
        orig = Image.open(path)
        W, H = orig.size
        body = fit(H * 0.955 * sc)
        if rot:
            body = body.rotate(rot, resample=Image.BICUBIC, expand=True)
        # 超宽则整体缩小
        if body.width > W * 0.98:
            k = W * 0.98 / body.width
            body = body.resize((int(body.width * k), int(body.height * k)), Image.LANCZOS)
        body = add_outline(body)
        out = put(body, (W, H), dy=dy, dx=px * W)
        out.save(path)
        print(f"{name:10s} {orig.size}")

    # 2) 界面用立绘（角色选择/主界面 UI 版）
    for fname, size in (("UI_hero00.png", (95, 112)), ("UI_hero00_happy.png", (95, 108)),
                        ("UI_hero01.png", (112, 145))):
        path = os.path.join(UI, fname)
        if not os.path.exists(path):
            continue
        W, H = size
        body = add_outline(fit(H * 0.96))
        put(body, (W, H), dy=1).save(path)
        print("ui", fname, size)


if __name__ == "__main__":
    main()
