# -*- coding: utf-8 -*-
"""AdSDK 侧边栏素材重绘（用户指定：侧边栏按钮、背景栏、激励/领取按钮）。

只动 4 张：侧边栏底板 / 按钮 / 领取按钮 / 游戏名条幅。
其余（金币、视频图标、关闭叉、微信截图等）保持原样。
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jkit import *  # noqa
from jkit import _leaf_poly

ROOT = r"D:/unitystudy/project/小小RPG"
AD = os.path.join(ROOT, "Assets", "AdSDK", "AdSDK", "Resources")
FONT_BOLD = r"C:/Windows/Fonts/msyhbd.ttc"
EMBLEM = os.path.join(ROOT, "_jungle", "out", "emblem.png")


def leaf_tab(draw, box, fill, outline=None, w=3):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=min(14, (x1 - x0) // 2), fill=fill, outline=outline, width=w)


def sidebar_plate(size=(312, 283)):
    W, H = size
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 主体：深翡翠挂牌
    body = panel((W, H - 14), radius=22, light=False)
    out.alpha_composite(body, (0, 14))
    # 顶部悬挂吊环带
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([W // 2 - 62, 0, W // 2 + 62, 30], radius=12,
                        fill=(38, 100, 64, 255), outline=INK, width=4)
    d.rounded_rectangle([W // 2 - 52, 6, W // 2 + 52, 22], radius=8, fill=(LIME[0], LIME[1], LIME[2], 235))
    # 藤蔓装饰（左右上角）
    for side in (-1, 1):
        pts = []
        for t in range(0, 21):
            k = t / 20.0
            x = W / 2 + side * (66 + 78 * k)
            y = 8 + 46 * k + 10 * math.sin(k * 9)
            pts.append((x, y))
        d.line(pts, fill=(30, 86, 54, 255), width=7, joint="curve")
        d.line(pts, fill=(74, 158, 78, 255), width=3, joint="curve")
    out = out.filter(ImageFilter.GaussianBlur(0.4))
    # 重新锐化描边
    return out


def pill(size, c_top, c_bot, rim=LIME_L, shadow=True):
    W, H = size
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = H // 2
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=255)
    base = vgrad((W, H), c_top, c_bot, gamma=1.05)
    out.paste(base, (0, 0), m)
    # 顶部高光
    out = paint(out, Image.new("RGBA", (W, H), WHITE), sheen((W, H), r, 96, 0.42), "normal", 1.0)
    # 竹节纹
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    for x in range(0, W, max(24, H // 2)):
        bd.line([(x, 4), (x - H // 3, H - 4)], fill=40, width=max(1, H // 22))
    band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(1)), m)
    out = paint(out, Image.new("RGBA", (W, H), INK), band, "normal", 0.20)
    # 内阴影
    out = paint(out, Image.new("RGBA", (W, H), INK), inner_shadow((W, H), r, max(4, H // 8), 150), "normal", 0.85)
    # 描边
    out = paint(out, Image.new("RGBA", (W, H), INK), ring_mask((W, H), r, max(3, H // 16)), "normal", 0.95)
    out = paint(out, Image.new("RGBA", (W, H), rim), ring_mask((W, H), r, max(2, H // 24), max(3, H // 16)), "normal", 0.85)
    # 两端小叶
    for side in (1, -1):
        deco = Image.new("L", (W, H), 0)
        dd = ImageDraw.Draw(deco)
        cx = 16 if side > 0 else W - 16
        dd.polygon(_leaf_poly(cx, H / 2, H * 0.62, H * 0.26, 62 if side > 0 else -62), fill=120)
        deco = ImageChops.multiply(deco.filter(ImageFilter.GaussianBlur(0.7)), m)
        out = paint(out, Image.new("RGBA", (W, H), LIME_L), deco, "normal", 0.55)
    if shadow:
        pad = 6
        c = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
        a = Image.new("L", c.size, 0)
        a.paste(out.getchannel("A"), (pad, pad + 3))
        a = a.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.5))
        sh.putalpha(a)
        c = Image.alpha_composite(c, sh)
        c.alpha_composite(out, (pad, pad))
        return c
    return out


def name_banner(size=(336, 118)):
    W, H = size
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bg = panel((W, H), radius=18, light=False, ornament=False)
    out.alpha_composite(bg)
    # 徽章
    if os.path.exists(EMBLEM):
        em = Image.open(EMBLEM).convert("RGBA")
        eh = int(H * 0.78)
        ew = int(em.width * eh / em.height)
        em = em.resize((ew, eh), Image.LANCZOS)
        out.alpha_composite(em, (10, (H - eh) // 2))
        tx = 10 + ew + 8
    else:
        tx = 16
    # 标题
    font = ImageFont.truetype(FONT_BOLD, 42)
    text = "丛林闯关奇遇"
    tw = sum(font.getbbox(c)[2] - font.getbbox(c)[0] for c in text)
    while tw > W - tx - 12 and font.size > 18:
        font = ImageFont.truetype(FONT_BOLD, font.size - 1)
        tw = sum(font.getbbox(c)[2] - font.getbbox(c)[0] for c in text)
    d = ImageDraw.Draw(out)
    x = tx + (W - tx - 10 - tw) // 2
    y = (H - font.size) // 2 - 4
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (2, -2), (-2, 2)]:
        d.text((x + dx, y + dy), text, font=font, fill=(10, 34, 22, 255))
    d.text((x, y), text, font=font, fill=(255, 226, 138, 255))
    return out


def main():
    jobs = [
        ("侧边栏底板.png", lambda s: sidebar_plate(s)),
        ("按钮.png", lambda s: pill(s, (76, 168, 92, 255), (26, 82, 46, 255), LIME_L)),
        ("领取按钮.png", lambda s: pill(s, (250, 200, 96, 255), (176, 104, 28, 255), AMBER_L)),
        ("闯越奇境解锁征途cbl.png", lambda s: name_banner(s)),
    ]
    for fn, fnmake in jobs:
        p = os.path.join(AD, fn)
        if not os.path.exists(p):
            print("missing", fn)
            continue
        orig = Image.open(p)
        size = orig.size
        new = fnmake(size)
        if new.size != size:
            new = new.resize(size, Image.LANCZOS)
        bak = os.path.join(ROOT, "_jungle", "raw_ui", "old_" + fn)
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        orig.save(bak)
        new.save(p, optimize=True)
        print("done", fn, size)


if __name__ == "__main__":
    main()
