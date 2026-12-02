# -*- coding: utf-8 -*-
"""丛林闯关奇遇 —— AI 底图后处理 + Logo 合成。

要点：
  * 裁掉右下角水印带（生成模型自带的 "AI生成 WORKBUDDY" 角标）
  * 目标分辨率严格对齐：关卡背景 924x1298，主菜单 924x1298
  * 底部压暗 + 暗角，保证 HUD 与文字可读
  * Logo：抠白底 -> 加投影 -> 金色标题，输出 1024x1024 与 784x700(透明)
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageFont

ROOT = r"D:/unitystudy/project/小小RPG"
AI = os.path.join(ROOT, "_jungle", "ai")
OUT = os.path.join(ROOT, "_jungle", "out")
os.makedirs(OUT, exist_ok=True)

BG_SRC = [
    ("w00", "Cute_cartoon_2D_mobile_game_ba_2026-12-01T06-34-57.png"),  # 阳光雨林
    ("w01", "Cute_cartoon_2D_mobile_game_ba_2026-12-01T06-35-08.png"),  # 沼泽迷雾
    ("w02", "Cute_cartoon_2D_mobile_game_ba_2026-12-01T06-35-21.png"),  # 古庙遗迹
]
EMBLEM = "Mobile_game_logo_emblem_icon___2026-12-01T06-34-30.png"
TARGET = (924, 1298)
# 水印位于原图右下角，裁掉底部 98px 即可完全移除（同时把 2:3 修成 0.712 比例）
CROP_BOTTOM = 98

FONT_BOLD = r"C:/Windows/Fonts/msyhbd.ttc"


# ---------------------------------------------------------------- 工具
def vignette(size, strength=0.55, power=2.0):
    w, h = size
    m = Image.new("L", (w, h), 0)
    px = m.load()
    cx, cy = w / 2.0, h / 2.0
    maxd = math.hypot(cx, cy)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            d = math.hypot(x - cx, (y - cy) * 1.05) / maxd
            v = int(255 * strength * max(0.0, d - 0.35) ** power * 2.2)
            px[x, y] = min(255, v)
            if x + 1 < w:
                px[x + 1, y] = min(255, v)
            if y + 1 < h:
                px[x, y + 1] = min(255, v)
    return m.filter(ImageFilter.GaussianBlur(6))


def bottom_fade(size, start=0.62, strength=190):
    w, h = size
    g = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(g)
    y0 = int(h * start)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        d.line([(0, y), (w, y)], fill=int(strength * t ** 1.5))
    return g


def top_fade(size, start=0.22, strength=120):
    w, h = size
    g = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(g)
    y1 = int(h * start)
    for y in range(0, y1):
        t = 1 - y / max(1, y1)
        d.line([(0, y), (w, y)], fill=int(strength * t ** 1.4))
    return g


def grade(im, sat=1.10, con=1.05, bri=1.0):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    im = ImageEnhance.Brightness(im).enhance(bri)
    return im


def load_bg(fn):
    im = Image.open(os.path.join(AI, fn)).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, h - CROP_BOTTOM))
    # 居中裁切到目标比例再缩放，避免拉伸
    tw, th = TARGET
    ar_t = tw / th
    cw, ch = im.size
    ar_s = cw / ch
    if ar_s > ar_t:
        nw = int(ch * ar_t)
        im = im.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / ar_t)
        im = im.crop((0, 0, cw, nh))
    return im.resize(TARGET, Image.LANCZOS)


# ---------------------------------------------------------------- 背景
def build_backgrounds():
    for tag, fn in BG_SRC:
        im = load_bg(fn)
        im = grade(im, 1.10, 1.06, 1.02)
        dark = Image.new("RGBA", TARGET, (6, 26, 18, 255))
        im = Image.composite(dark, im.convert("RGBA"), vignette(TARGET, 0.60))
        im = Image.composite(dark, im, bottom_fade(TARGET, 0.60, 205))
        im = Image.composite(dark, im, top_fade(TARGET, 0.16, 95))
        im.save(os.path.join(OUT, f"bg_{tag}.png"), optimize=True)

        # 主菜单版本：再压暗一点，让角色和 Logo 更跳
        m = im.copy()
        m = ImageEnhance.Brightness(m).enhance(0.80)
        m = ImageEnhance.Color(m).enhance(0.92)
        m = Image.composite(Image.new("RGBA", TARGET, (4, 20, 14, 255)), m, vignette(TARGET, 0.72))
        m = m.filter(ImageFilter.GaussianBlur(1.6))
        m.save(os.path.join(OUT, f"bg_{tag}_menu.png"), optimize=True)
        print("bg", tag, im.size)


# ---------------------------------------------------------------- Logo
def cutout_emblem():
    im = Image.open(os.path.join(AI, EMBLEM)).convert("RGB")
    w, h = im.size
    work = im.copy()
    SENT = (255, 0, 255)
    for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        try:
            ImageDraw.floodfill(work, corner, SENT, thresh=72)
        except Exception:
            pass
    import numpy as np
    a = np.asarray(work)
    mask = np.all(a == np.array(SENT, dtype=a.dtype), axis=2)
    alpha = np.where(mask, 0, 255).astype("uint8")
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(alpha, "L"))
    # 轻微收边，去掉白边毛刺
    # 去掉白边毛刺：alpha 腐蚀 2px 再羽化
    a2 = out.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
    out.putalpha(a2)
    bbox = out.getbbox()
    out = out.crop(bbox)
    out.save(os.path.join(OUT, "emblem.png"))
    print("emblem", out.size)
    return out


def text_layer(text, font_path, size, gap=0, fill_top=(255, 236, 170), fill_bot=(226, 158, 46),
               outline=(12, 42, 28), glow=None):
    font = ImageFont.truetype(font_path, size)
    # 逐字测量
    widths = []
    for ch in text:
        bb = font.getbbox(ch)
        widths.append(bb[2] - bb[0])
    total = sum(widths) + gap * (len(text) - 1)
    asc, desc = font.getmetrics()
    H = asc + desc
    W = total + size

    # 描边层
    stroke = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stroke)
    x = size // 2
    for ch, cw in zip(text, widths):
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                if dx * dx + dy * dy <= 36:
                    sd.text((x + dx, dy), ch, font=font, fill=outline + (255,))
        x += cw + gap
    stroke = stroke.filter(ImageFilter.GaussianBlur(0.6))

    # 渐变填充
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = y / max(1, H - 1)
        gd.line([(0, y), (W, y)], fill=tuple(int(fill_top[i] + (fill_bot[i] - fill_top[i]) * t) for i in range(3)) + (255,))
    fillmask = Image.new("L", (W, H), 0)
    fd = ImageDraw.Draw(fillmask)
    x = size // 2
    for ch, cw in zip(text, widths):
        fd.text((x, 0), ch, font=font, fill=255)
        x += cw + gap
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fill.paste(grad, (0, 0), fillmask)

    # 顶部白高光
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    x = size // 2
    for ch, cw in zip(text, widths):
        hd.text((x, -2), ch, font=font, fill=(255, 255, 255, 150))
        x += cw + gap
    hi = hi.filter(ImageFilter.GaussianBlur(1.2))
    hi.putalpha(ImageChops.multiply(hi.getchannel("A"), fillmask.point(lambda v: int(v * 0.42))))

    out = Image.alpha_composite(stroke, fill)
    out = Image.alpha_composite(out, hi)
    return out


def drop_shadow(layer, offset=(0, 10), blur=14, opacity=120, color=(0, 0, 0)):
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1]))
    canvas = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", canvas.size, color + (0,))
    # 以 alpha 做阴影
    a = Image.new("L", canvas.size, 0)
    a.paste(layer.getchannel("A"), (pad + offset[0], pad + offset[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity / 255))
    sh.putalpha(a)
    canvas = Image.alpha_composite(canvas, sh)
    canvas.alpha_composite(layer, (pad, pad))
    return canvas


def build_logos():
    emblem = cutout_emblem()
    title = "丛林闯关奇遇"

    # ---- 主页角标：784x700，透明底，徽章在上、标题在下
    HW, HH = 784, 700
    home = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
    eh = 452
    ew = int(emblem.width * eh / emblem.height)
    em = emblem.resize((ew, eh), Image.LANCZOS)
    em_s = drop_shadow(em, offset=(0, 12), blur=18, opacity=110)
    home.alpha_composite(em_s, ((HW - em_s.width) // 2, 18 + (0 if em_s.height <= 480 else 0)))

    tl = text_layer(title, FONT_BOLD, 118, gap=6)
    tl = tl.crop(tl.getbbox())
    if tl.width > HW - 40:
        k = (HW - 40) / tl.width
        tl = tl.resize((int(tl.width * k), int(tl.height * k)), Image.LANCZOS)
    tl_s = drop_shadow(tl, offset=(0, 8), blur=12, opacity=130)
    home.alpha_composite(tl_s, ((HW - tl_s.width) // 2, 470 - 6))
    home.save(os.path.join(OUT, "GameLogoHome.png"), optimize=True)
    print("home logo", home.size)

    # ---- Boot 大图：1024x1024，带深绿底
    BS = 1024
    boot = Image.new("RGBA", (BS, BS), (0, 0, 0, 0))
    d = ImageDraw.Draw(boot)
    for y in range(BS):
        t = y / (BS - 1)
        col = (int(18 + 10 * (1 - t)), int(58 + 34 * (1 - t)), int(40 + 22 * (1 - t)), 255)
        d.line([(0, y), (BS, y)], fill=col)
    # 中心柔光
    glow = Image.new("L", (BS // 4, BS // 4), 0)
    ImageDraw.Draw(glow).ellipse([0, 0, BS // 4, BS // 4], fill=110)
    glow = glow.resize((BS, BS), Image.BICUBIC).filter(ImageFilter.GaussianBlur(BS // 8))
    boot = Image.composite(Image.new("RGBA", (BS, BS), (210, 240, 170, 255)), boot, glow.point(lambda v: int(v * 0.55)))
    boot = Image.composite(Image.new("RGBA", (BS, BS), (4, 22, 14, 255)), boot, vignette((BS, BS), 0.55))

    eh2 = 600
    ew2 = int(emblem.width * eh2 / emblem.height)
    em2 = emblem.resize((ew2, eh2), Image.LANCZOS)
    em2s = drop_shadow(em2, offset=(0, 14), blur=22, opacity=120)
    boot.alpha_composite(em2s, ((BS - em2s.width) // 2, 40))
    tl2 = text_layer(title, FONT_BOLD, 132, gap=8)
    tl2 = tl2.crop(tl2.getbbox())
    if tl2.width > BS - 60:
        k = (BS - 60) / tl2.width
        tl2 = tl2.resize((int(tl2.width * k), int(tl2.height * k)), Image.LANCZOS)
    tl2s = drop_shadow(tl2, offset=(0, 10), blur=14, opacity=140)
    boot.alpha_composite(tl2s, ((BS - tl2s.width) // 2, 660))
    boot.save(os.path.join(OUT, "GameLogo.png"), optimize=True)
    print("boot logo", boot.size)


if __name__ == "__main__":
    build_backgrounds()
    build_logos()
