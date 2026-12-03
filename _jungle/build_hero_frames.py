"""把抠好的 AI 立绘派生成 14 帧动作图 + 2 张界面头像。

- 尺寸严格等于原帧尺寸（从 _backup_jungle/heroes_20261202/frames 读取）
- 统一底部对齐，保证动画中角色不上下跳
- 每帧用旋转/缩放/位移/染色表达姿态，避免多画一张图（省额度）

用法：python _jungle/build_hero_frames.py
"""
import os

import numpy as np
from PIL import Image, ImageEnhance

SRC = "_jungle/_hero_m.png"
OUT_DIR = "Assets/Sprites"
BAK_DIR = "_backup_jungle/heroes_20261202/frames"

# 帧配置：旋转角度、X/Y 位移（相对画布宽度比例）、缩放、染色(亮度, 饱和度, 色调乘子)
FRAMES = {
    "idle":        dict(rot=0,   dx=0.00, dy=0,  zoom=1.00, tint=None),
    "run01":       dict(rot=5,   dx=0.03, dy=-1, zoom=1.00, tint=None),
    "run02":       dict(rot=-5,  dx=-0.03, dy=0, zoom=1.00, tint=None),
    "attack":      dict(rot=-11, dx=0.06, dy=0,  zoom=1.00, tint=None),
    "jump":        dict(rot=0,   dx=0.00, dy=-7, zoom=1.02, tint=None),
    "dodge":       dict(rot=13,  dx=0.06, dy=1,  zoom=1.00, tint=None),
    "hit01":       dict(rot=9,   dx=-0.04, dy=1, zoom=0.99, tint=(1.04, 1.0, (1.16, 0.90, 0.90))),
    "hit02":       dict(rot=-13, dx=-0.05, dy=2, zoom=0.97, tint=(0.98, 1.0, (1.28, 0.84, 0.84))),
    "surprised":   dict(rot=0,   dx=0.00, dy=-4, zoom=1.06, tint=None),
    "weapon":      dict(rot=-6,  dx=0.02, dy=0,  zoom=1.00, tint=None),
    "win":         dict(rot=-3,  dx=0.00, dy=-5, zoom=1.03, tint=(1.08, 1.05, None)),
    "death01":     dict(rot=30,  dx=0.02, dy=6,  zoom=0.95, tint=(0.88, 0.85, None)),
    "death02":     dict(rot=62,  dx=0.04, dy=9,  zoom=0.92, tint=(0.78, 0.70, None)),
    "death03":     dict(rot=80,  dx=0.02, dy=6,  zoom=0.96, tint=(0.66, 0.55, None)),
}


def prep(src):
    im = src.convert("RGBA")
    a = np.array(im).astype(np.int16)
    # 透明区 RGB 刷成描边色，缩放时不产生黑边
    tr = a[..., 3] == 0
    a[tr, 0:3] = (58, 38, 26)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def build(src, size, cfg):
    tw, th = size

    # 先旋转（expand=True，绝不裁切），再按内容框缩放到目标尺寸
    body = src
    if cfg["rot"]:
        body = body.rotate(cfg["rot"], resample=Image.BICUBIC, expand=True)
    bb = body.split()[3].getbbox()
    if bb:
        body = body.crop(bb)

    sc = min(tw * 0.98 * cfg["zoom"] / body.width,
             th * 0.99 * cfg["zoom"] / body.height)
    nw, nh = max(1, int(body.width * sc)), max(1, int(body.height * sc))
    body = body.resize((nw, nh), Image.LANCZOS)

    if cfg["tint"]:
        bright, sat, mul = cfg["tint"]
        body = ImageEnhance.Brightness(body).enhance(bright)
        body = ImageEnhance.Color(body).enhance(sat)
        if mul:
            arr = np.array(body).astype(np.float32)
            arr[..., 0] *= mul[0]
            arr[..., 1] *= mul[1]
            arr[..., 2] *= mul[2]
            body = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    x = (tw - body.width) // 2 + int(cfg["dx"] * tw)
    y = th - body.height - 1 + cfg["dy"]
    canvas.alpha_composite(body, (x, y))

    # 越界裁切后，透明区偏黑像素刷回描边色
    a = np.array(canvas).astype(np.int16)
    dark = (a[..., 3] > 0) & (a[..., 0] + a[..., 1] + a[..., 2] < 60)
    a[dark, 0:3] = (58, 38, 26)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def main():
    src = prep(Image.open(SRC))
    made = []
    for name, cfg in FRAMES.items():
        ref = os.path.join(BAK_DIR, f"hero00_{name}.png")
        size = Image.open(ref).size
        out = build(src, size, cfg)
        path = os.path.join(OUT_DIR, f"hero00_{name}.png")
        out.save(path)
        made.append((name, size))
    for n, s in made:
        print(f"{n:10s} {s}")

    # 界面头像：UI_hero00 (95x112)、UI_hero00_happy (95x108)
    ui_hero = build(src, (95, 112), dict(rot=0, dx=0, dy=0, zoom=1.0, tint=None))
    ui_hero.save("Assets/Resources/heroes/UI_hero00.png")
    ui_happy = build(src, (95, 108), dict(rot=-4, dx=0, dy=-3, zoom=1.04,
                                          tint=(1.10, 1.08, None)))
    ui_happy.save("Assets/Resources/heroes/UI_hero00_happy.png")
    print("UI_hero00 / UI_hero00_happy 已更新")


if __name__ == "__main__":
    main()
