# -*- coding: utf-8 -*-
"""丛林闯关奇遇 —— 程序化素材绘制工具（零积分 / 无水印）。

主题语言：
    深翡翠丛林 + 荧光草绿描边 + 琥珀阳光 + 藤蔓/苔藓/叶脉肌理 + 竹节按钮
与旧主题（奶白面板 + 木褐波浪边 + 青绿按钮 + 深蓝夜空）在材质与配色上完全区分。

硬性约束：
    1. 输出尺寸必须与原图完全一致；
    2. 输出 alpha 直接沿用原图 alpha（保证 RectTransform / 九宫格不变）；
    3. 平均亮度尽量贴近原图（保证原有文字颜色依旧可读，不动文字也能看清）。
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import numpy as np

# ------------------------------------------------------------------ 色板
INK        = (12, 26, 18, 255)     # 墨绿黑（描边）
DEEP       = (10, 34, 24, 255)     # 丛林深处
FOREST_D   = (16, 52, 36, 255)
FOREST     = (26, 76, 50, 255)
FOREST_L   = (38, 100, 64, 255)
MOSS       = (86, 130, 68, 255)
LIME       = (140, 208, 74, 255)   # 荧光草绿（描边高光）
LIME_L     = (186, 234, 112, 255)
LEAF       = (74, 158, 78, 255)
SAGE       = (214, 230, 190, 255)  # 日晒苔藓羊皮纸（浅面板）
SAGE_D     = (176, 202, 156, 255)
SAGE_DD    = (146, 176, 128, 255)
BARK       = (104, 70, 42, 255)
BARK_D     = (62, 40, 24, 255)
AMBER      = (236, 170, 62, 255)
AMBER_L    = (255, 214, 132, 255)
AMBER_D    = (168, 106, 34, 255)
SUN        = (255, 240, 186, 255)
STONE      = (112, 122, 108, 255)
MIST       = (198, 222, 196, 255)
CORAL      = (206, 82, 62, 255)    # 危险/关闭
CORAL_D    = (140, 44, 32, 255)
WHITE      = (255, 255, 255, 255)


def clamp(v, a=0, b=255):
    return a if v < a else (b if v > b else v)


def mix(c1, c2, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(4))


def with_a(c, a):
    return (c[0], c[1], c[2], int(a))


# ------------------------------------------------------------------ 渐变
def vgrad(size, c1, c2, gamma=1.0):
    w, h = size
    g = Image.new("RGBA", (1, max(1, h)))
    px = g.load()
    for y in range(h):
        k = (y / max(1, h - 1)) ** gamma
        px[0, y] = mix(c1, c2, k)
    return g.resize((w, h), Image.BICUBIC)


def hgrad(size, c1, c2, gamma=1.0):
    w, h = size
    g = Image.new("RGBA", (max(1, w), 1))
    px = g.load()
    for x in range(w):
        k = (x / max(1, w - 1)) ** gamma
        px[0, x] = mix(c1, c2, k)
    return g.resize((w, h), Image.BICUBIC)


def rgrad(size, c1, c2, cx=0.5, cy=0.35, power=1.6):
    """径向渐变：中心 c1 → 边缘 c2"""
    w, h = size
    sw, sh = max(8, w // 4), max(8, h // 4)
    g = Image.new("RGBA", (sw, sh))
    px = g.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x / max(1, sw - 1)) - cx
            dy = ((y / max(1, sh - 1)) - cy) * (sh / max(1, sw))
            d = min(1.0, (dx * dx + dy * dy) ** 0.5 / 0.75) ** power
            px[x, y] = mix(c1, c2, d)
    return g.resize((w, h), Image.BICUBIC)


# ------------------------------------------------------------------ 蒙版
def rr_mask(size, radius):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=int(radius), fill=255)
    return m


def ring_mask(size, radius, width, inset=0):
    """圆角矩形环"""
    outer = rr_mask(size, radius)
    w, h = size
    inner = Image.new("L", size, 0)
    ImageDraw.Draw(inner).rounded_rectangle(
        [inset + width, inset + width, w - 1 - inset - width, h - 1 - inset - width],
        radius=max(0, int(radius) - width), fill=255)
    return ImageChops.subtract(outer, inner)


# ------------------------------------------------------------------ 肌理
def grain(size, strength=9, scale=2):
    """细颗粒，避免大面积纯色发假"""
    w, h = size
    sw, sh = max(2, w // scale), max(2, h // scale)
    rnd = random.Random(w * 131 + h * 17)
    arr = np.array([[rnd.randint(128 - strength, 128 + strength) for _ in range(sw)] for _ in range(sh)], dtype=np.uint8)
    im = Image.fromarray(arr, "L").resize((w, h), Image.BICUBIC)
    return im


def leaf_veins(size, seed=1, count=7, alpha=90, vertical=True, wobble=0.35):
    """叶脉：主脉 + 侧脉，细而柔"""
    w, h = size
    layer = Image.new("L", size, 0)
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    if vertical:
        span = w
    else:
        span = h
    for i in range(count):
        base = int(span * (i + 0.7) / (count + 0.4))
        off = rnd.randint(-span // 20, span // 20)
        if vertical:
            pts = []
            for t in range(0, 101, 10):
                y = int(h * t / 100.0)
                x = base + off + int(math.sin(t / 100.0 * math.pi * 1.4 + i) * span * 0.03 * wobble * 10)
                pts.append((clamp(x, 0, w - 1), y))
        else:
            pts = []
            for t in range(0, 101, 10):
                x = int(w * t / 100.0)
                y = base + off + int(math.sin(t / 100.0 * math.pi * 1.4 + i) * span * 0.03 * wobble * 10)
                pts.append((x, clamp(y, 0, h - 1)))
        d.line(pts, fill=alpha, width=max(1, min(w, h) // 180 + 1))
        # 侧脉
        for j in range(1, len(pts) - 1):
            ax, ay = pts[j]
            ln = int(min(w, h) * 0.05) + rnd.randint(0, 4)
            ang = 40 + rnd.randint(-14, 14)
            for s in (-1, 1):
                if rnd.random() < 0.28:
                    continue
                rad = math.radians(ang * s)
                if vertical:
                    ex, ey = ax + ln * math.cos(rad) * (1 if s > 0 else -1), ay + ln * math.sin(rad) * 0.6
                else:
                    ex, ey = ax + ln * math.cos(rad) * 0.6, ay + ln * math.sin(rad) * (1 if s > 0 else -1)
                d.line([(ax, ay), (clamp(ex, 0, w - 1), clamp(ey, 0, h - 1))], fill=int(alpha * 0.62), width=1)
    return layer.filter(ImageFilter.GaussianBlur(0.6))


def speckle(size, seed=2, n=160, rmax=2, alpha=70):
    """苔藓斑点"""
    w, h = size
    layer = Image.new("L", size, 0)
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.randint(1, max(1, rmax))
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(int(alpha * 0.4), alpha))
    return layer.filter(ImageFilter.GaussianBlur(0.5))


def sheen(size, radius, alpha=70, height=0.42):
    """顶部阳光高光"""
    w, h = size
    g = Image.new("L", size, 0)
    px = g.load()
    hh = max(2, int(h * height))
    for y in range(hh):
        v = int(alpha * (1 - y / hh) ** 1.5)
        for x in range(w):
            px[x, y] = v
    g = g.filter(ImageFilter.GaussianBlur(max(1, h // 40)))
    return ImageChops.multiply(g, rr_mask(size, radius))


def inner_shadow(size, radius, thick=6, alpha=110, from_bottom=True):
    w, h = size
    m = rr_mask(size, radius)
    inv = Image.new("L", size, 0)
    d = ImageDraw.Draw(inv)
    d.rounded_rectangle([thick, thick, w - 1 - thick, h - 1 - thick], radius=max(0, radius - thick), fill=255)
    edge = ImageChops.subtract(m, inv)
    if not from_bottom:
        top_half = Image.new("L", size, 0)
        ImageDraw.Draw(top_half).rectangle([0, 0, w, h // 2], fill=255)
        edge = ImageChops.multiply(edge, top_half)
    else:
        bot = Image.new("L", size, 0)
        ImageDraw.Draw(bot).rectangle([0, h // 2, w, h], fill=255)
        edge = ImageChops.multiply(edge, bot)
    edge = edge.filter(ImageFilter.GaussianBlur(thick * 0.7))
    return edge.point(lambda v: int(v * alpha / 255))


# ------------------------------------------------------------------ 复合
def paint(base, layer, mask, mode="normal", opacity=1.0):
    """把 layer 以 mask 为形状叠到 base 上"""
    if opacity < 1.0:
        mask = mask.point(lambda v: int(v * opacity))
    if mode == "multiply":
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        lay.paste(ImageChops.multiply(base.convert("RGB"), layer.convert("RGB")).convert("RGBA"), (0, 0), mask)
        return Image.alpha_composite(base, lay)
    if mode == "screen":
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        lay.paste(ImageChops.screen(base.convert("RGB"), layer.convert("RGB")).convert("RGBA"), (0, 0), mask)
        return Image.alpha_composite(base, lay)
    lay = layer.copy()
    lay.putalpha(mask)
    return Image.alpha_composite(base, lay)


def tint(size, color, mask, opacity=1.0):
    lay = Image.new("RGBA", size, color)
    return paint(Image.new("RGBA", size, (0, 0, 0, 0)), lay, mask, opacity=opacity)


def apply_alpha(new, orig):
    """继承原图 alpha（完全沿用轮廓）"""
    o = orig.convert("RGBA")
    out = new.convert("RGBA").copy()
    a = o.getchannel("A")
    # 保留原图的半透明过渡（抗锯齿边）
    out.putalpha(a)
    return out


def lum(img):
    a = np.asarray(img.convert("RGBA")).astype(np.float32)
    m = a[:, :, 3] > 128
    if m.sum() == 0:
        return 0.0
    rgb = a[:, :, :3][m]
    return float((0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2]).mean() / 255.0)


def match_lum(img, target, tol=0.02, max_iter=6):
    """把整体亮度往 target 靠，但保留材质对比"""
    cur = lum(img)
    if abs(cur - target) <= tol:
        return img
    k = (target + 0.001) / (cur + 0.001)
    k = max(0.55, min(1.75, k))
    out = ImageEnhance.Brightness(img).enhance(k)
    return out


# ------------------------------------------------------------------ 组件：面板
def _leaf_poly(cx, cy, ln, wd, ang_deg, n=14):
    """尖头叶形多边形"""
    a = math.radians(ang_deg)
    pts = []
    for i in range(n + 1):
        t = i / n
        # 宽度按 sin 分布，两端收尖
        half = (wd * 0.5) * math.sin(math.pi * t) ** 0.75
        x = cx + math.cos(a) * (t - 0.5) * ln - math.sin(a) * half
        y = cy + math.sin(a) * (t - 0.5) * ln + math.cos(a) * half
        pts.append((x, y))
    for i in range(n, -1, -1):
        t = i / n
        half = (wd * 0.5) * math.sin(math.pi * t) ** 0.75
        x = cx + math.cos(a) * (t - 0.5) * ln + math.sin(a) * half
        y = cy + math.sin(a) * (t - 0.5) * ln - math.cos(a) * half
        pts.append((x, y))
    return pts


def leaf_motif(size, corner, scale, color=None, alpha=200):
    """角上的三叶藤蔓装饰（尖头叶 + 卷须）"""
    w, h = size
    layer = Image.new("L", size, 0)
    d = ImageDraw.Draw(layer)
    pad = scale + 3
    left = "l" in corner
    top = "t" in corner
    cx = pad if left else w - pad
    cy = pad if top else h - pad
    sx = 1 if left else -1
    sy = 1 if top else -1
    S = scale

    # 卷须
    stem = [(cx, cy)]
    for i in range(1, 7):
        t = i / 6
        stem.append((cx + sx * (2 + 9 * t) * S / 13.0 * 1.0,
                     cy + sy * (1 + 10 * t) * S / 13.0))
    d.line(stem, fill=int(alpha * 0.72), width=max(1, S // 6))

    # 主叶（沿对角）
    d.polygon(_leaf_poly(cx + sx * S * 0.85, cy + sy * S * 0.85, S * 1.55, S * 0.78,
                         45 if (sx * sy > 0) else -45), fill=alpha)
    # 上侧小叶
    d.polygon(_leaf_poly(cx + sx * S * 1.15, cy + sy * S * 0.15, S * 0.95, S * 0.50,
                         -18 if (sx * sy > 0) else 18), fill=int(alpha * 0.9))
    # 下侧小叶
    d.polygon(_leaf_poly(cx + sx * S * 0.15, cy + sy * S * 1.15, S * 0.95, S * 0.50,
                         18 if (sx * sy > 0) else -18), fill=int(alpha * 0.9))

    # 叶脉
    d.line([(cx + sx * S * 0.25, cy + sy * S * 0.25), (cx + sx * S * 1.45, cy + sy * S * 1.45)],
           fill=int(alpha * 0.45), width=1)
    return layer.filter(ImageFilter.GaussianBlur(0.45))


def panel(size, radius=14, light=True, veins=True, ornament=True, op=None):
    """丛林面板：日晒苔藓 / 深翡翠，藤叶描边 + 叶脉肌理"""
    w, h = size
    radius = max(2, min(radius, min(w, h) // 2))
    m = rr_mask(size, radius)

    if light:
        base = vgrad(size, (222, 234, 202, 255), (186, 208, 166, 255), gamma=0.95)
        base = Image.alpha_composite(base, rgrad(size, with_a((255, 252, 226, 255), 34), (0, 0, 0, 0), 0.45, 0.0))
        vein_col, vein_op = FOREST_D, 0.20
        moss_col, moss_op = (104, 142, 78, 255), 0.16
        band_col = FOREST
    else:
        base = vgrad(size, (46, 106, 70, 255), (12, 34, 24, 255), gamma=0.95)
        base = Image.alpha_composite(base, rgrad(size, with_a(MOSS, 40), (0, 0, 0, 0), 0.45, 0.05))
        vein_col, vein_op = (6, 24, 16, 255), 0.22
        moss_col, moss_op = LIME, 0.10
        band_col = DEEP

    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(base, (0, 0), m)

    # 颗粒
    g = grain(size, 8 if light else 9)
    out = paint(out, Image.merge("RGBA", (g, g, g, Image.new("L", size, 255))), m, "multiply", 0.11 if light else 0.18)
    # 叶脉
    if veins:
        vm = ImageChops.multiply(leaf_veins(size, seed=w * 3 + h, count=max(3, w // 64),
                                            alpha=120, vertical=(w >= h * 0.9)), m)
        out = paint(out, Image.new("RGBA", size, vein_col), vm, "normal", vein_op)
    # 苔斑
    sp = ImageChops.multiply(speckle(size, seed=w + h * 2, n=max(50, w * h // 3200), rmax=2), m)
    out = paint(out, Image.new("RGBA", size, moss_col), sp, "normal", moss_op)

    # 内暗角
    if light:
        out = paint(out, Image.new("RGBA", size, SAGE_DD), inner_shadow(size, radius, max(3, min(w, h) // 34), 150), "normal", 0.42)
    else:
        out = paint(out, Image.new("RGBA", size, INK), inner_shadow(size, radius, max(4, min(w, h) // 26), 175), "normal", 0.7)

    # 描边：墨绿外线 + 深绿带 + 荧光草绿内线
    ink_w = max(2, min(3, min(w, h) // 90))
    band_w = max(3, min(6, min(w, h) // 44))
    out = paint(out, Image.new("RGBA", size, INK), ImageChops.multiply(ring_mask(size, radius, ink_w), m), "normal", 0.95)
    out = paint(out, Image.new("RGBA", size, band_col), ImageChops.multiply(ring_mask(size, radius, band_w, ink_w), m), "normal", 0.98)
    out = paint(out, Image.new("RGBA", size, LIME if not light else (72, 120, 80, 255)),
                ImageChops.multiply(ring_mask(size, radius, 1, ink_w + band_w), m), "normal", 0.85)

    # 四角藤叶
    if ornament and min(w, h) >= 100:
        sc = max(8, min(17, min(w, h) // 16))
        for c in ("tl", "tr", "bl", "br"):
            lm = ImageChops.multiply(leaf_motif(size, c, sc), m)
            out = paint(out, Image.new("RGBA", size, (46, 92, 54, 255) if light else LIME_L), lm, "normal", 0.72 if light else 0.46)

    out = paint(out, Image.new("RGBA", size, WHITE), sheen(size, radius, 54 if light else 42), "normal", 1.0)
    if op is not None:
        op(out)
    return out


# ------------------------------------------------------------------ 组件：按钮
def button(size, radius=12, kind="leaf", mirrored=False):
    """丛林按钮：竹节/叶片质感 + 琥珀高光 + 荧光草绿描边"""
    w, h = size
    radius = max(2, min(radius, min(w, h) // 2))
    m = rr_mask(size, radius)
    out = Image.new("RGBA", size, (0, 0, 0, 0))

    if kind == "leaf":          # 主按钮：深翡翠 + 叶片高光（白字可读）
        base = vgrad(size, (52, 126, 74, 255), (14, 46, 32, 255), gamma=1.15)
    elif kind == "amber":       # 购买/奖励：琥珀竹节
        base = vgrad(size, (238, 186, 92, 255), (150, 92, 28, 255), gamma=1.1)
    elif kind == "danger":      # 关闭/危险
        base = vgrad(size, (226, 112, 82, 255), (128, 40, 30, 255), gamma=1.1)
    elif kind == "stone":       # 禁用
        base = vgrad(size, (132, 142, 128, 255), (74, 84, 72, 255), gamma=1.0)
    else:
        base = vgrad(size, FOREST_L, DEEP, gamma=1.0)

    out.paste(base, (0, 0), m)
    if kind in ("leaf", "amber"):
        out = Image.alpha_composite(out, Image.composite(
            rgrad(size, with_a(WHITE, 34), (0, 0, 0, 0), 0.5, 0.42), Image.new("RGBA", size, (0, 0, 0, 0)), m))

    if kind == "amber":   # 竹节横纹
        band = Image.new("L", size, 0)
        d = ImageDraw.Draw(band)
        n = max(2, h // 26)
        for i in range(1, n):
            y = int(h * i / n)
            d.line([(0, y), (w, y)], fill=70, width=max(1, h // 60))
        band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(1)), m)
        out = paint(out, Image.new("RGBA", size, AMBER_D), band, "normal", 0.30)

    # 叶脉肌理
    vm = ImageChops.multiply(leaf_veins(size, seed=w * 5 + h, count=max(2, w // 90), alpha=70, vertical=False), m)
    out = paint(out, Image.new("RGBA", size, (8, 30, 20, 255)), vm, "normal", 0.16)

    # 叶形高光（沿顶边的一道柔光，不做大椭圆）
    gloss = Image.new("L", size, 0)
    gd = ImageDraw.Draw(gloss)
    gd.ellipse([-w * 0.30, -h * 0.72, w * 0.72, h * 0.42], fill=58)
    gloss = ImageChops.multiply(gloss.filter(ImageFilter.GaussianBlur(max(2, h * 0.14))), m)
    out = paint(out, Image.new("RGBA", size, WHITE), gloss, "normal", 0.30)

    out = paint(out, Image.new("RGBA", size, INK), inner_shadow(size, radius, max(4, h // 12), 150), "normal", 0.9)
    wd = max(2, min(w, h) // 34)
    out = paint(out, Image.new("RGBA", size, INK), ImageChops.multiply(ring_mask(size, radius, wd + 2), m), "normal", 0.95)
    rimc = LIME if kind in ("leaf", "stone") else AMBER_L
    out = paint(out, Image.new("RGBA", size, rimc), ImageChops.multiply(ring_mask(size, radius, max(2, wd), wd + 1), m), "normal", 0.9)

    # 端部小叶片（镜像可换侧）
    if min(w, h) >= 44:
        deco = Image.new("L", size, 0)
        dd = ImageDraw.Draw(deco)
        cxp = w * 0.11 if not mirrored else w * 0.89
        ln = min(h * 0.78, w * 0.18)
        dd.polygon(_leaf_poly(cxp, h * 0.5, ln, ln * 0.46, 62 if not mirrored else -62), fill=110)
        dd.polygon(_leaf_poly(cxp + (ln * 0.42 if not mirrored else -ln * 0.42), h * 0.5 - ln * 0.30,
                              ln * 0.55, ln * 0.26, 10 if not mirrored else -10), fill=84)
        deco = ImageChops.multiply(deco.filter(ImageFilter.GaussianBlur(0.6)), m)
        out = paint(out, Image.new("RGBA", size, LIME_L if kind != "amber" else AMBER_L), deco, "normal", 0.80)

    out = paint(out, Image.new("RGBA", size, WHITE), sheen(size, radius, 66, 0.34), "normal", 1.0)
    return out


# ------------------------------------------------------------------ 组件：血条
def bar_trough(size, radius=10):
    w, h = size
    radius = max(2, min(radius, min(w, h) // 2))
    m = rr_mask(size, radius)
    base = vgrad(size, (30, 62, 44, 255), (10, 26, 18, 255))
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(base, (0, 0), m)
    g = grain(size, 10)
    out = paint(out, Image.merge("RGBA", (g, g, g, Image.new("L", size, 255))), m, "multiply", 0.25)
    out = paint(out, Image.new("RGBA", size, INK), inner_shadow(size, radius, max(3, h // 10), 200, from_bottom=False), "normal", 0.9)
    out = paint(out, Image.new("RGBA", size, INK), ImageChops.multiply(ring_mask(size, radius, max(2, h // 14) + 1), m), "normal", 0.95)
    out = paint(out, Image.new("RGBA", size, (96, 128, 92, 255)), ImageChops.multiply(ring_mask(size, radius, max(1, h // 20), 2), m), "normal", 0.55)
    return out


def bar_fill(size, c_hi, c_lo, radius=10, stripes=True):
    w, h = size
    radius = max(0, min(radius, min(w, h) // 2))
    m = rr_mask(size, radius) if radius > 1 else Image.new("L", size, 255)
    base = vgrad(size, c_hi, c_lo, gamma=0.8)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(base, (0, 0), m)
    # 竹节高光条
    out = paint(out, Image.new("RGBA", size, WHITE), sheen(size, radius if radius > 1 else 0, 105, 0.46), "normal", 1.0)
    if stripes:
        st = Image.new("L", size, 0)
        d = ImageDraw.Draw(st)
        for x in range(0, w, max(6, h // 3)):
            d.line([(x, 0), (x - h // 2, h)], fill=46, width=max(1, h // 14))
        out = paint(out, Image.new("RGBA", size, WHITE), ImageChops.multiply(st.filter(ImageFilter.GaussianBlur(0.7)), m), "normal", 0.13)
    return out


# ------------------------------------------------------------------ 色相族重映射
def _rgb2hsv(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if d == 0:
        hh = 0
    elif mx == r:
        hh = (60 * ((g - b) / d)) % 360
    elif mx == g:
        hh = 60 * ((b - r) / d) + 120
    else:
        hh = 60 * ((r - g) / d) + 240
    s = 0 if mx == 0 else d / mx
    return hh, s, mx / 255.0


def _hsv2rgb(hh, s, v):
    hh = hh % 360
    c = v * s
    x = c * (1 - abs((hh / 60.0) % 2 - 1))
    m = v - c
    if hh < 60:
        r, g, b = c, x, 0
    elif hh < 120:
        r, g, b = x, c, 0
    elif hh < 180:
        r, g, b = 0, c, x
    elif hh < 240:
        r, g, b = 0, x, c
    elif hh < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return (clamp((r + m) * 255), clamp((g + m) * 255), clamp((b + m) * 255))


def remap_hue(img, anchors, sat_mul=1.0, val_gamma=1.0, sat_add=0.0):
    """anchors: [(原色相, 目标色相), ...] 按色相环线性插值"""
    im = img.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    h = a.shape[0]
    w = a.shape[1]
    rgb = a[:, :, :3] / 255.0
    mx = rgb.max(2)
    mn = rgb.min(2)
    d = mx - mn
    # 色相
    hue = np.zeros_like(mx)
    nz = d > 1e-6
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    m1 = nz & (mx == r)
    hue[m1] = ((60 * ((g - b) / np.where(d == 0, 1, d))) % 360)[m1]
    m2 = nz & (mx == g) & ~m1
    hue[m2] = (60 * ((b - r) / np.where(d == 0, 1, d)) + 120)[m2]
    m3 = nz & (mx == b) & ~m1 & ~m2
    hue[m3] = (60 * ((r - g) / np.where(d == 0, 1, d)) + 240)[m3]
    sat = np.where(mx > 0, d / np.where(mx == 0, 1, mx), 0)
    val = mx

    src = [p[0] for p in anchors]
    dst = [p[1] for p in anchors]
    order = np.argsort(src)
    src = np.array(src, dtype=np.float32)[order]
    dst = np.array(dst, dtype=np.float32)[order]
    newh = np.zeros_like(hue)
    n = len(src)
    for i in range(n):
        a0 = float(src[i])
        a1 = float(src[(i + 1) % n]) + (360.0 if i == n - 1 else 0.0)
        d0 = float(dst[i])
        # 目标色相沿最短弧插值，避免整圈绕行
        delta = ((float(dst[(i + 1) % n]) - d0 + 180.0) % 360.0) - 180.0
        if i < n - 1:
            m = (hue >= a0) & (hue < a1)
            hh = hue
        else:
            m = (hue >= a0) | (hue < float(src[0]))
            hh = np.where(hue < float(src[0]), hue + 360.0, hue)
        t = np.clip((hh - a0) / max(1e-6, (a1 - a0)), 0, 1)
        newh = np.where(m, d0 + delta * t, newh)

    sat2 = np.clip(sat * sat_mul + sat_add, 0, 1)
    val2 = np.clip(val ** val_gamma, 0, 1)
    c = val2 * sat2
    x = c * (1 - np.abs((newh / 60.0) % 2 - 1))
    mm = val2 - c
    sec = (newh // 60).astype(int) % 6
    r2 = np.choose(sec, [c, x, np.zeros_like(c), np.zeros_like(c), x, c])
    g2 = np.choose(sec, [x, c, c, x, np.zeros_like(c), np.zeros_like(c)])
    b2 = np.choose(sec, [np.zeros_like(c), np.zeros_like(c), x, c, c, x])
    out = np.stack([(r2 + mm) * 255, (g2 + mm) * 255, (b2 + mm) * 255, a[:, :, 3]], axis=2)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# 常用色相锚点（把旧的天蓝/青绿世界搬到丛林绿/琥珀）
JUNGLE_ANCHORS = [
    (0, 34),      # 红 → 橙棕
    (30, 38),     # 橙 → 琥珀
    (60, 62),     # 黄 → 保留
    (120, 96),    # 绿 → 橄榄绿
    (170, 88),    # 青 → 嫩叶绿
    (200, 104),   # 天蓝 → 丛林绿
    (230, 118),   # 蓝 → 苔绿
    (260, 100),   # 靛 → 叶绿
    (300, 330),   # 紫 → 洋红
    (330, 14),    # 粉 → 珊瑚
]


def duotone(img, dark, light, gamma=1.0):
    """按亮度把整张图映射到 dark→light 的双色调，保留结构与 alpha。"""
    im = img.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    rgb = a[:, :, :3] / 255.0
    g = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])
    g = np.clip(g, 0, 1) ** gamma
    out = np.zeros_like(a)
    for i in range(3):
        out[:, :, i] = dark[i] + (light[i] - dark[i]) * g
    out[:, :, 3] = a[:, :, 3]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
