# -*- coding: utf-8 -*-
"""程序化绘制新主角（沙金旅人造型），替换 UI_hero00 / UI_hero00_happy / UI_hero01
   纯 PIL 几何绘制 + 超采样，不消耗任何生图额度。
   策略：内部部件靠色差与细线分隔，最后用 alpha 膨胀统一外描边（轮廓干净）。
"""
import os
from PIL import Image, ImageDraw, ImageFilter

S = 8
OUT_R = 2.3  # 外描边半径（最终像素）

OUTLINE = (43, 29, 20, 255)

HAT_L  = (248, 220, 160, 255)
HAT    = (232, 192, 112, 255)
HAT_D  = (198, 152, 79, 255)
BAND   = (196, 70, 47, 255)
BAND_D = (162, 52, 36, 255)
SKIN   = (243, 205, 163, 255)
SKIN_D = (222, 176, 134, 255)
HAIR   = (82, 52, 33, 255)
EYE    = (46, 33, 25, 255)
BLUSH  = (238, 154, 124, 255)
CAPE   = (178, 62, 44, 255)
ROBE   = (234, 203, 146, 255)
ROBE_D = (211, 177, 118, 255)
BELT   = (139, 91, 52, 255)
BUCKLE = (243, 203, 112, 255)
BOOT   = (80, 52, 36, 255)
WHITE  = (255, 253, 246, 255)
MOUTH  = (172, 76, 64, 255)
TEAL   = (72, 138, 112, 255)
TEAL_D = (52, 108, 88, 255)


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


def face(d, happy, eye_y=56.5, eye_dx=7.0, cx=47.5):
    """五官：眼睛 / 腮红 / 嘴"""
    lx, rx = cx - eye_dx, cx + eye_dx
    if happy:
        line(d, [(lx - 5, eye_y + 3.5), (lx, eye_y - 1.5), (lx + 5, eye_y + 3.5)], EYE, 2.4)
        line(d, [(rx - 5, eye_y + 3.5), (rx, eye_y - 1.5), (rx + 5, eye_y + 3.5)], EYE, 2.4)
        ell(d, (cx - 4.8, eye_y + 7, cx + 4.8, eye_y + 13.6), (146, 60, 52, 255))
        ell(d, (cx - 3.7, eye_y + 7.5, cx + 3.7, eye_y + 10), WHITE)
    else:
        ell(d, (lx - 3, eye_y - 3.2, lx + 3, eye_y + 3.4), EYE)
        ell(d, (rx - 3, eye_y - 3.2, rx + 3, eye_y + 3.4), EYE)
        ell(d, (lx - 1.1, eye_y - 1.6, lx + 0.9, eye_y + 0.4), WHITE)
        ell(d, (rx - 1.1, eye_y - 1.6, rx + 0.9, eye_y + 0.4), WHITE)
        line(d, [(cx - 4.2, eye_y + 9.0), (cx - 2.0, eye_y + 11.6), (cx, eye_y + 12.1), (cx + 2.0, eye_y + 11.6), (cx + 4.2, eye_y + 9.0)], MOUTH, 1.9)
    ell(d, (cx - 16, eye_y + 5.5, cx - 9, eye_y + 10.5), BLUSH)
    ell(d, (cx + 9, eye_y + 5.5, cx + 16, eye_y + 10.5), BLUSH)


def body(d, robe=ROBE, robe_d=ROBE_D, cape=CAPE, girl=False):
    """躯干：肩饰 / 靴 / 短袍 / 手臂 / 手 / 腰带"""
    # 肩部装饰（可选）
    if cape is not None:
        poly(d, [(30, 72), (36.5, 68.5), (38, 77), (31, 79)], cape)
        poly(d, [(65, 72), (58.5, 68.5), (57, 77), (64, 79)], cape)
    # 靴
    rrect(d, (34, 99, 45.5, 110), 3.0, BOOT)
    rrect(d, (49.5, 99, 61, 110), 3.0, BOOT)
    # 短袍
    poly(d, [(35.5, 70), (59.5, 70), (63.5, 100.5), (31.5, 100.5)], robe)
    # 下摆
    line(d, [(32.6, 98.6), (62.4, 98.6)], robe_d, 1.8)
    # 手臂
    rrect(d, (27.5, 74, 35.5, 90), 3.6, robe_d)
    rrect(d, (59.5, 74, 67.5, 90), 3.6, robe_d)
    # 手
    ell(d, (27, 86.5, 35, 94.5), SKIN)
    ell(d, (60, 86.5, 68, 94.5), SKIN)
    # 腰带
    rrect(d, (33.5, 87, 61.5, 92.8), 2.2, BELT)
    ell(d, (43.6, 85.4, 51.4, 94), BUCKLE)


def boy(happy=False):
    W, H = 95, 112
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    body(d, cape=None)

    # 举起的手臂（happy）
    if happy:
        # 露出的手臂 + 张开的小手
        line(d, [(63.5, 84), (70, 67)], SKIN, 7.0)
        ell(d, (67, 56, 77, 66), SKIN)

    # 脸
    ell(d, (30, 38, 65, 73), SKIN)
    # 鬓发
    ell(d, (28.5, 47, 35.5, 62), HAIR)
    ell(d, (59.5, 47, 66.5, 62), HAIR)

    face(d, happy)

    # 围巾
    rrect(d, (33.5, 70.5, 61.5, 76.5), 2.6, BAND)
    poly(d, [(55, 74.5), (64, 80), (61, 86), (54, 80.5)], BAND_D)

    # 帽子：帽冠 → 帽带 → 帽檐
    poly(d, [(35.5, 20.5), (59.5, 20.5), (65.5, 42), (29.5, 42)], HAT)
    poly(d, [(38.5, 22.5), (48.5, 22.5), (50, 31), (37, 31)], HAT_L)
    poly(d, [(31, 33.5), (64, 33.5), (65.5, 40), (29.5, 40)], BAND)
    ell(d, (17.5, 38.5, 77.5, 51.5), HAT)
    ell(d, (17.5, 44.5, 77.5, 51.2), HAT_D)
    ell(d, (19, 38.5, 76, 48), HAT)

    return finish_outline(im)


def girl():
    W, H = 95, 112
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 长发后层（先画，作为头发外轮廓）
    ell(d, (26.5, 38, 68.5, 80), HAIR)
    body(d, cape=TEAL, robe=(236, 216, 174, 255), robe_d=(216, 194, 150, 255))

    # 脸
    ell(d, (31, 40.5, 64, 74), SKIN)
    # 齐刘海（整块圆弧，不做挖洞）
    ell(d, (29.5, 37.5, 65.5, 53.5), HAIR)
    # 两侧长发下垂
    rrect(d, (27.5, 48, 37, 80), 4.5, HAIR)
    rrect(d, (58, 48, 67.5, 80), 4.5, HAIR)

    # 青绿领巾
    rrect(d, (37.5, 71, 57.5, 76.5), 2.4, TEAL)
    poly(d, [(52, 75), (60, 80), (58, 86), (52, 81)], TEAL)

    face(d, False, eye_y=57.5, eye_dx=6.8)

    # 叶形发饰
    poly(d, [(62, 43), (72, 35.5), (70.5, 46.5), (64, 49)], (142, 187, 95, 255))
    line(d, [(64, 47), (70, 39.5)], (110, 152, 70, 255), 1.5)

    return finish_outline(im)


def finish_outline(im):
    alpha = im.split()[3]
    grown = alpha.filter(ImageFilter.MaxFilter(int(OUT_R * 2) * 2 + 1))
    out = Image.new("RGBA", im.size, OUTLINE)
    out.putalpha(grown)
    out.alpha_composite(im)
    return out


def finish(im, size):
    """缩放前把全透明像素的 RGB 刷成描边色，避免 LANCZOS 插值产生黑边"""
    import numpy as np
    arr = np.array(im)
    transparent = arr[..., 3] == 0
    arr[transparent, 0:3] = OUTLINE[0:3]  # 只刷 RGB，alpha 保持 0
    out = Image.fromarray(arr, "RGBA").resize(size, Image.LANCZOS)
    return out


def place(im, out_size, content_box, shift_y=0):
    body_img = im.crop([v * S for v in content_box])
    tw, th = out_size
    lw, lh = body_img.width / S, body_img.height / S
    sc = min(tw * 0.95 / lw, th * 0.97 / lh)
    nw, nh = max(1, int(lw * sc)), max(1, int(lh * sc))
    body_img = finish(body_img, (nw, nh))
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.alpha_composite(body_img, ((tw - nw) // 2, th - nh - shift_y))
    # 终检：把半透明区域里偏黑的像素刷回描边色，杜绝黑边
    import numpy as np
    a = np.array(canvas).astype(np.int16)
    dark = (a[..., 3] > 0) & (a[..., 0] + a[..., 1] + a[..., 2] < 60)
    a[dark, 0:3] = OUTLINE[0:3]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


if __name__ == "__main__":
    base = "Assets/Resources/heroes"
    place(boy(False), (95, 112), (15, 18, 80, 111), 1).save(os.path.join(base, "UI_hero00.png"))
    place(boy(True), (95, 108), (15, 18, 80, 111), 0).save(os.path.join(base, "UI_hero00_happy.png"))
    place(girl(), (112, 145), (25, 34, 74, 111), 1).save(os.path.join(base, "UI_hero01.png"))
    print("done")
