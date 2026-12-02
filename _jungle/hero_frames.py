# -*- coding: utf-8 -*-
"""参数化生成主角全部动作帧（沙金旅人造型），替换 Assets/Sprites/hero00_*.png
   - 纯 PIL 绘制，零生图额度
   - 每帧输出尺寸与原图一致，内容按原图 alpha 包围盒对齐，动画不会跳位
"""
import os
from PIL import Image, ImageDraw

S = 8
OUT_R = 2.3
OUTLINE = (43, 29, 20, 255)

HAT_L  = (248, 220, 160, 255)
HAT    = (232, 192, 112, 255)
HAT_D  = (198, 152, 79, 255)
BAND   = (196, 70, 47, 255)
BAND_D = (162, 52, 36, 255)
SKIN   = (243, 205, 163, 255)
HAIR   = (82, 52, 33, 255)
EYE    = (46, 33, 25, 255)
BLUSH  = (238, 154, 124, 255)
ROBE   = (234, 203, 146, 255)
ROBE_D = (211, 177, 118, 255)
BELT   = (139, 91, 52, 255)
BUCKLE = (243, 203, 112, 255)
BOOT   = (80, 52, 36, 255)
WHITE  = (255, 253, 246, 255)
MOUTH  = (172, 76, 64, 255)
STAR   = (246, 205, 96, 255)
WOOD   = (150, 104, 62, 255)


def _b(box):
    return [v * S for v in box]


def ell(d, box, fill):
    d.ellipse(_b(box), fill=fill)


def rrect(d, box, r, fill):
    d.rounded_rectangle(_b(box), radius=r * S, fill=fill)


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def line(d, pts, fill, w):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S), joint="curve")


def star(d, cx, cy, r, fill=STAR):
    pts = []
    for i in range(8):
        ang = i * 3.14159 / 4
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * __import__("math").cos(ang), cy + rr * __import__("math").sin(ang)))
    poly(d, pts, fill)


def eyes(d, expr, cx, cy, dx):
    lx, rx = cx - dx, cx + dx
    if expr in ("smile", "hold"):
        ell(d, (lx - 3, cy - 3.2, lx + 3, cy + 3.4), EYE)
        ell(d, (rx - 3, cy - 3.2, rx + 3, cy + 3.4), EYE)
        ell(d, (lx - 1.1, cy - 1.6, lx + 0.9, cy + 0.4), WHITE)
        ell(d, (rx - 1.1, cy - 1.6, rx + 0.9, cy + 0.4), WHITE)
    elif expr == "happy":
        line(d, [(lx - 4.6, cy + 2.6), (lx, cy - 2.2), (lx + 4.6, cy + 2.6)], EYE, 2.4)
        line(d, [(rx - 4.6, cy + 2.6), (rx, cy - 2.2), (rx + 4.6, cy + 2.6)], EYE, 2.4)
    elif expr == "surprised":
        ell(d, (lx - 3.6, cy - 4.2, lx + 3.6, cy + 4.4), WHITE)
        ell(d, (rx - 3.6, cy - 4.2, rx + 3.6, cy + 4.4), WHITE)
        ell(d, (lx - 2, cy - 2.2, lx + 2, cy + 2.4), EYE)
        ell(d, (rx - 2, cy - 2.2, rx + 2, cy + 2.4), EYE)
    elif expr == "closed":
        line(d, [(lx - 4.4, cy + 1.6), (lx, cy - 1.6), (lx + 4.4, cy + 1.6)], EYE, 2.2)
        line(d, [(rx - 4.4, cy + 1.6), (rx, cy - 1.6), (rx + 4.4, cy + 1.6)], EYE, 2.2)
    elif expr == "dead":
        ell(d, (lx - 3.4, cy - 3.4, lx + 3.4, cy + 3.4), WHITE)
        ell(d, (rx - 3.4, cy - 3.4, rx + 3.4, cy + 3.4), WHITE)
        line(d, [(lx - 2.6, cy - 2.6), (lx + 2.6, cy + 2.6)], (120, 90, 80, 255), 1.6)
        line(d, [(lx + 2.6, cy - 2.6), (lx - 2.6, cy + 2.6)], (120, 90, 80, 255), 1.6)
        line(d, [(rx - 2.6, cy - 2.6), (rx + 2.6, cy + 2.6)], (120, 90, 80, 255), 1.6)
        line(d, [(rx + 2.6, cy - 2.6), (rx - 2.6, cy + 2.6)], (120, 90, 80, 255), 1.6)
    elif expr == "spiral":
        for ccx in (lx, rx):
            ell(d, (ccx - 3.4, cy - 3.4, ccx + 3.4, cy + 3.4), WHITE)
            d.arc(_b((ccx - 2.8, cy - 2.8, ccx + 2.8, cy + 2.8)), 20, 300,
                  fill=(120, 90, 80, 255), width=int(1.1 * S))
            d.arc(_b((ccx - 1.4, cy - 1.4, ccx + 1.4, cy + 1.4)), 200, 120,
                  fill=(120, 90, 80, 255), width=int(1.0 * S))


def mouth(d, expr, cx, cy):
    if expr in ("smile", "hold", "closed"):
        line(d, [(cx - 4.2, cy), (cx - 2.0, cy + 2.6), (cx, cy + 3.1),
                 (cx + 2.0, cy + 2.6), (cx + 4.2, cy)], MOUTH, 1.9)
    elif expr == "happy":
        ell(d, (cx - 4.8, cy - 1, cx + 4.8, cy + 5.6), (146, 60, 52, 255))
        ell(d, (cx - 3.7, cy - 0.5, cx + 3.7, cy + 2), WHITE)
    elif expr == "surprised":
        ell(d, (cx - 3.2, cy - 1.6, cx + 3.2, cy + 5.4), (146, 60, 52, 255))
    elif expr == "dead":
        ell(d, (cx - 3.6, cy - 1, cx + 3.6, cy + 5.4), (120, 62, 56, 255))
    elif expr == "spiral":
        line(d, [(cx - 3.4, cy + 2.6), (cx, cy - 1.2), (cx + 3.4, cy + 2.6)], MOUTH, 1.9)


def render(expr="smile", arms="down", legs="stand", prop=False, rot=0, lift=0, dizzy=False):
    W, H = 95, 112
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dy = lift

    # ---- 靴 / 腿 ----
    if legs == "stand":
        l1, l2 = (34, 99 + dy, 45.5, 110 + dy), (49.5, 99 + dy, 61, 110 + dy)
    elif legs == "walk1":
        l1, l2 = (31, 99 + dy, 43, 110 + dy), (51, 97 + dy, 62, 108 + dy)
    elif legs == "walk2":
        l1, l2 = (33, 97 + dy, 44, 108 + dy), (49, 99 + dy, 60, 110 + dy)
    else:  # crouch
        l1, l2 = (35, 94 + dy, 45.5, 105 + dy), (49.5, 94 + dy, 60, 105 + dy)
    rrect(d, l1, 3.0, BOOT)
    rrect(d, l2, 3.0, BOOT)

    # ---- 短袍 ----
    poly(d, [(35.5, 70 + dy), (59.5, 70 + dy), (63.5, 100.5 + dy), (31.5, 100.5 + dy)], ROBE)
    line(d, [(32.6, 98.6 + dy), (62.4, 98.6 + dy)], ROBE_D, 1.8)

    # ---- 手臂 / 手 ----
    def arm_down(sx):
        rrect(d, (sx - 4, 74 + dy, sx + 4, 90 + dy), 3.6, ROBE_D)
        ell(d, (sx - 4.5, 86.5 + dy, sx + 3.5, 94.5 + dy), SKIN)

    if arms == "down":
        arm_down(31.5)
        arm_down(63.5)
    elif arms == "spread":
        line(d, [(33, 78 + dy), (24, 84 + dy)], SKIN, 6.4)
        line(d, [(62, 78 + dy), (71, 84 + dy)], SKIN, 6.4)
        ell(d, (19.5, 79 + dy, 27.5, 87 + dy), SKIN)
        ell(d, (68, 79 + dy, 76, 87 + dy), SKIN)
    elif arms == "up":
        line(d, [(32, 80 + dy), (25, 66 + dy)], SKIN, 6.6)
        line(d, [(63, 80 + dy), (70, 66 + dy)], SKIN, 6.6)
        ell(d, (20.5, 58 + dy, 29.5, 68 + dy), SKIN)
        ell(d, (66, 58 + dy, 75, 68 + dy), SKIN)
    elif arms == "back":  # 攻击：右臂后摆、左臂前伸
        line(d, [(61, 78 + dy), (71, 66 + dy)], SKIN, 6.6)
        ell(d, (68, 58.5 + dy, 77, 67.5 + dy), SKIN)
        line(d, [(33, 78 + dy), (24, 86 + dy)], SKIN, 6.4)
        ell(d, (19.5, 82 + dy, 27.5, 90 + dy), SKIN)
    elif arms == "hold":  # 双手持物
        line(d, [(62, 80 + dy), (70, 84 + dy)], SKIN, 6.4)
        ell(d, (67, 80 + dy, 75, 88 + dy), SKIN)
        line(d, [(33, 80 + dy), (26, 84 + dy)], SKIN, 6.2)
        ell(d, (22, 80 + dy, 30, 88 + dy), SKIN)
    elif arms == "wave":
        line(d, [(63, 80 + dy), (71, 68 + dy)], SKIN, 6.4)
        ell(d, (67.5, 60 + dy, 77, 69.5 + dy), SKIN)
        arm_down(31.5)

    # ---- 腰带 ----
    rrect(d, (33.5, 87 + dy, 61.5, 92.8 + dy), 2.2, BELT)
    ell(d, (43.6, 85.4 + dy, 51.4, 94 + dy), BUCKLE)

    # ---- 脸 ----
    ell(d, (30, 38 + dy, 65, 73 + dy), SKIN)
    ell(d, (28.5, 47 + dy, 35.5, 62 + dy), HAIR)
    ell(d, (59.5, 47 + dy, 66.5, 62 + dy), HAIR)

    eyes(d, expr, 47.5, 56.5 + dy, 7.0)
    mouth(d, expr, 47.5, 65.5 + dy)
    ell(d, (31.5, 62 + dy, 38.5, 67 + dy), BLUSH)
    ell(d, (56.5, 62 + dy, 63.5, 67 + dy), BLUSH)

    # ---- 围巾 ----
    rrect(d, (33.5, 70.5 + dy, 61.5, 76.5 + dy), 2.6, BAND)
    poly(d, [(55, 74.5 + dy), (64, 80 + dy), (61, 86 + dy), (54, 80.5 + dy)], BAND_D)

    # ---- 帽子 ----
    poly(d, [(35.5, 20.5 + dy), (59.5, 20.5 + dy), (65.5, 42 + dy), (29.5, 42 + dy)], HAT)
    poly(d, [(38.5, 22.5 + dy), (48.5, 22.5 + dy), (50, 31 + dy), (37, 31 + dy)], HAT_L)
    poly(d, [(31, 33.5 + dy), (64, 33.5 + dy), (65.5, 40 + dy), (29.5, 40 + dy)], BAND)
    ell(d, (17.5, 38.5 + dy, 77.5, 51.5 + dy), HAT)
    ell(d, (17.5, 44.5 + dy, 77.5, 51.2 + dy), HAT_D)
    ell(d, (19, 38.5 + dy, 76, 48 + dy), HAT)

    # ---- 手持武器（木槌）----
    if prop:
        line(d, [(70, 86 + dy), (82, 62 + dy)], WOOD, 4.6)
        poly(d, [(76.5, 60 + dy), (88, 54 + dy), (91, 63 + dy), (80, 70 + dy)], HAT_D)
        poly(d, [(78.5, 61.5 + dy), (86.5, 57 + dy), (88.5, 62 + dy), (80.5, 67 + dy)], HAT)

    # ---- 头顶晕星 ----
    if dizzy:
        for (sx, sy, r) in [(28, 26 + dy, 4.4), (70, 24 + dy, 3.6), (76, 34 + dy, 3.0)]:
            star(d, sx, sy, r)

    # ---- 统一外描边 ----
    from PIL import ImageFilter
    import numpy as np
    alpha = im.split()[3]
    grown = alpha.filter(ImageFilter.MaxFilter(int(OUT_R * 2) * 2 + 1))
    out = Image.new("RGBA", im.size, OUTLINE)
    out.putalpha(grown)
    out.alpha_composite(im)

    if rot:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
        # 旋转后重新描边（保持边缘干净）
        a2 = out.split()[3].point(lambda v: 255 if v > 90 else 0)
        grown2 = a2.filter(ImageFilter.MaxFilter(int(OUT_R * 2) * 2 + 1))
        base = Image.new("RGBA", out.size, OUTLINE)
        base.putalpha(grown2)
        # 让旋转后的原图叠在描边底上，并保留抗锯齿
        base.alpha_composite(out)

    return base if rot else out


def finish_noblack(im):
    """缩放前把全透明像素 RGB 刷成描边色，缩放后再兜底一次，杜绝黑边"""
    import numpy as np
    arr = np.array(im)
    tr = arr[..., 3] == 0
    arr[tr, 0:3] = OUTLINE[0:3]
    return Image.fromarray(arr, "RGBA")


def place(im, target_size, bbox=None):
    """按 1:1 逻辑像素放置（不缩放），底部对齐画布、水平居中：
       保证各帧角色尺度统一，动画不会忽大忽小"""
    cbox = im.split()[3].getbbox()
    if cbox is None:
        return Image.new("RGBA", target_size, (0, 0, 0, 0))
    body = im.crop(cbox)
    nw, nh = max(1, int(round(body.width / S))), max(1, int(round(body.height / S)))
    body = finish_noblack(body).resize((nw, nh), Image.LANCZOS)
    W, H = target_size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = (W - nw) // 2
    y = H - nh - 1
    canvas.alpha_composite(body, (max(0, x), max(0, y)))
    import numpy as np
    a = np.array(canvas).astype(np.int16)
    dark = (a[..., 3] > 0) & (a[..., 0] + a[..., 1] + a[..., 2] < 60)
    a[dark, 0:3] = OUTLINE[0:3]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# 帧配置：表情 / 手臂 / 腿 / 道具 / 旋转 / 抬升 / 晕星
FRAMES = {
    "idle":        dict(expr="smile",     arms="down",   legs="stand"),
    "win":         dict(expr="happy",     arms="up",     legs="stand", lift=-1),
    "attack":      dict(expr="smile",     arms="back",   legs="walk1"),
    "dodge":       dict(expr="closed",    arms="spread", legs="walk2", rot=8),
    "hit01":       dict(expr="closed",    arms="spread", legs="walk2", rot=14, dizzy=True),
    "hit02":       dict(expr="spiral",    arms="down",   legs="stand", rot=34, dizzy=True),
    "death01":     dict(expr="dead",      arms="spread", legs="stand", rot=16),
    "death02":     dict(expr="spiral",    arms="down",   legs="stand", rot=68),
    "death03":     dict(expr="spiral",    arms="down",   legs="stand", rot=88),
    "jump":        dict(expr="smile",     arms="spread", legs="crouch", lift=-4),
    "run01":       dict(expr="smile",     arms="spread", legs="walk1", rot=-5),
    "run02":       dict(expr="smile",     arms="spread", legs="walk2", rot=-5),
    "surprised":   dict(expr="surprised", arms="spread", legs="stand"),
    "weapon":      dict(expr="hold",      arms="hold",   legs="stand", prop=True),
}


def main():
    src_dir = "Assets/Sprites"
    for name, cfg in FRAMES.items():
        path = os.path.join(src_dir, f"hero00_{name}.png")
        if not os.path.exists(path):
            print("skip", path)
            continue
        orig = Image.open(path)
        bbox = orig.split()[3].getbbox()
        im = render(**cfg)
        out = place(im, orig.size)
        out.save(path)
        print(f"{name:10s} {orig.size} bbox={bbox} -> {out.size}")


if __name__ == "__main__":
    main()
