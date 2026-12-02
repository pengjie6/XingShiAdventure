# -*- coding: utf-8 -*-
"""第二轮：把"图标符号本身"还是旧主题的元素全部重绘（零积分 / 无水印 / 无 AI）。

覆盖：
    target.*            金色四角星攻击范围 -> 四叶丛林法阵
    coin_ico            黄圆+金星        -> 果核币
    ruby_ico            粉红菱形宝石      -> 琥珀树脂珠
    UI_btn_*            剑/红心/绿星      -> 石刃/兽心/藤篮
    btn_icon_sound/music 金色四角星       -> 叶号角/竹笛
    btn_options/pause/UI_weaponStatus*   金色时钟 -> 日晷
    btn_selection/btn_red  棕金横条       -> 藤编横条
    UI_ads_ico          白摄像机         -> 叶片播放键
    UI_mission_banner   灰绿六边形       -> 藤编织带
    侧边栏 (2)          白圆绿扇         -> 卷叶卷轴
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jkit import *  # noqa
from jkit import _leaf_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = os.path.join(ROOT, "_jungle", "icon_fix")
os.makedirs(OUTD, exist_ok=True)

SS = 3          # 超采样
TAU = math.pi * 2


# ------------------------------------------------------------------ 基础
def blank(w, h, f=SS):
    return Image.new("RGBA", (int(w * f), int(h * f)), (0, 0, 0, 0))


def finish(im, size, f=SS):
    """预乘 alpha 缩放，避免透明区 RGB=0 造成黑边"""
    im = im.convert("RGBa").resize((int(size[0]), int(size[1])), Image.LANCZOS)
    return im.convert("RGBA")


def outline_poly(d, pts, fill, ink=INK, ow=2.0, f=SS):
    d.polygon(pts, fill=ink, outline=ink)
    # 内缩一版填充
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    inner = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        L = max(1e-6, math.hypot(vx, vy))
        k = max(0.0, (L - ow * f) / L)
        inner.append((cx + vx * k, cy + vy * k))
    d.polygon(inner, fill=fill)


def disc_base(size, c_hi=FOREST_L, c_lo=FOREST_D, rim=LIME, ink_w=2.6, ring_w=2.4):
    """标准丛林圆钮底座：墨描边 + 径向渐变 + 荧光草绿内环 + 顶部高光"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    R = min(W, H) * f * 0.5 - ink_w * f * 0.5

    d = ImageDraw.Draw(im)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=INK)

    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    R2 = R - ink_w * f
    md.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=255)

    body = rgrad(im.size, c_hi, c_lo, 0.5, 0.26, 1.7)
    im.paste(body, (0, 0), mask)

    # 细颗粒
    g = grain(im.size, 8, 2 * f)
    gl = Image.merge("RGBA", (g, g, g, Image.new("L", im.size, 255)))
    im = paint(im, gl, mask, "multiply", 0.11)

    # 荧光内环
    if rim:
        d = ImageDraw.Draw(im)
        d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], outline=rim, width=int(ring_w * f))

    # 顶部高光
    hl = Image.new("L", im.size, 0)
    hd = ImageDraw.Draw(hl)
    hd.ellipse([cx - R2 * 0.82, cy - R2 * 1.02, cx + R2 * 0.82, cy + R2 * 0.34], fill=46)
    hl = hl.filter(ImageFilter.GaussianBlur(R2 * 0.16))
    hl = ImageChops.multiply(hl, mask)
    im = paint(im, Image.new("RGBA", im.size, WHITE), hl, "normal", 1.0)
    return im


def paste_rot(base, layer, angle, center):
    """把 layer 旋转后贴到 base 的 center（都是超采样坐标）"""
    r = layer.rotate(angle, resample=Image.BICUBIC, center=(layer.width / 2, layer.height / 2))
    base.alpha_composite(r, (int(center[0] - r.width / 2), int(center[1] - r.height / 2)))
    return base


# ------------------------------------------------------------------ 符号
def sym_soundstone(im, cx, cy, S, color=LIME_L, ink=INK, f=SS):
    """叶卷号角（清晰的喇叭形 + 声波）"""
    d = ImageDraw.Draw(im)
    pts = [(cx - S * 0.98, cy - S * 0.17), (cx - S * 0.40, cy - S * 0.17),
           (cx + S * 0.14, cy - S * 0.88), (cx + S * 0.14, cy + S * 0.88),
           (cx - S * 0.40, cy + S * 0.17), (cx - S * 0.98, cy + S * 0.17)]
    d.polygon(pts, fill=ink)
    inner = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        L = max(1e-6, math.hypot(vx, vy))
        k = max(0.0, (L - 1.5 * f) / L)
        inner.append((cx + vx * k, cy + vy * k))
    d.polygon(inner, fill=color)
    # 管身暗部
    d.rectangle([cx - S * 0.92, cy + S * 0.02, cx - S * 0.46, cy + S * 0.14],
                fill=mix(color, FOREST_D, 0.35))
    # 声波
    for i, k in enumerate((0.42, 0.72, 1.02)):
        d.arc([cx + S * 0.14 - S * k, cy - S * k, cx + S * 0.14 + S * k, cy + S * k],
              -54, 54, fill=color, width=int((2.8 - i * 0.6) * f))


def sym_flute(im, cx, cy, S, color=LIME_L, ink=INK, f=SS):
    """竹笛三管（带藤绳绑扎）"""
    d = ImageDraw.Draw(im)
    tubes = [(-0.56, 0.78, 0.21), (0.0, 1.12, 0.22), (0.54, 0.88, 0.21)]
    for dx, hh, ww in tubes:
        x0 = cx + S * dx - S * ww
        x1 = cx + S * dx + S * ww
        y0 = cy - S * hh * 0.5
        y1 = cy + S * hh * 0.5
        d.rounded_rectangle([x0, y0, x1, y1], radius=S * ww, fill=ink)
        d.rounded_rectangle([x0 + 1.4 * f, y0 + 1.4 * f, x1 - 1.4 * f, y1 - 1.4 * f],
                            radius=S * ww * 0.7, fill=color)
        # 竹节
        d.line([(x0 + 1.4 * f, y0 + (y1 - y0) * 0.40), (x1 - 1.4 * f, y0 + (y1 - y0) * 0.40)],
               fill=mix(color, FOREST_D, 0.55), width=int(1.5 * f))
        # 吹孔
        d.ellipse([cx + S * dx - S * 0.06, y0 + (y1 - y0) * 0.68 - S * 0.06,
                   cx + S * dx + S * 0.06, y0 + (y1 - y0) * 0.68 + S * 0.06], fill=FOREST_D)
    # 横向藤绳绑扎
    for k in (-0.14, 0.20):
        yy = cy + S * k
        d.rounded_rectangle([cx - S * 0.86, yy - S * 0.075, cx + S * 0.86, yy + S * 0.075],
                            radius=S * 0.07, fill=INK)
        d.rounded_rectangle([cx - S * 0.82, yy - S * 0.048, cx + S * 0.82, yy + S * 0.048],
                            radius=S * 0.045, fill=BARK)
        for xx in (-0.62, 0.0, 0.60):
            d.line([(cx + S * xx, yy - S * 0.05), (cx + S * xx + S * 0.10, yy + S * 0.05)],
                   fill=BARK_D, width=int(1.4 * f))


def sym_knife(im, cx, cy, S, f=SS):
    """打制石刃（斜 40°）"""
    lay = blank(S * 3, S * 3, 1)
    lx, ly = S * 1.5, S * 1.5
    d = ImageDraw.Draw(lay)
    # 石片：宽头窄尾
    blade = [(lx - S * 0.12, ly - S * 1.02), (lx + S * 0.44, ly - S * 0.42),
             (lx + S * 0.30, ly + S * 0.30), (lx - S * 0.20, ly + S * 1.02),
             (lx - S * 0.34, ly + S * 0.30), (lx - S * 0.36, ly - S * 0.40)]
    outline_poly(d, blade, STONE, INK, 2.2, 1)
    # 刃口高光（右侧）
    d.line([(lx + S * 0.44, ly - S * 0.42), (lx + S * 0.30, ly + S * 0.30)],
           fill=mix(STONE, WHITE, 0.75), width=int(S * 0.09))
    # 打制纹理
    for k in (-0.5, 0.0, 0.5):
        d.line([(lx - S * 0.15 + S * k * 0.2, ly - S * 0.7), (lx + S * 0.12 + S * k * 0.2, ly + S * 0.55)],
               fill=mix(STONE, INK, 0.45), width=int(S * 0.035))
    # 藤柄
    d.rounded_rectangle([lx - S * 0.30, ly + S * 0.62, lx + S * 0.16, ly + S * 1.34],
                        radius=S * 0.10, fill=INK)
    d.rounded_rectangle([lx - S * 0.26, ly + S * 0.66, lx + S * 0.12, ly + S * 1.30],
                        radius=S * 0.08, fill=BARK)
    for k in range(3):
        y = ly + S * (0.78 + k * 0.18)
        d.line([(lx - S * 0.26, y), (lx + S * 0.12, y - S * 0.03)], fill=BARK_D, width=int(S * 0.035))
    lay = lay.rotate(-38, resample=Image.BICUBIC, center=(lx, ly))
    im.alpha_composite(lay, (int(cx - S * 1.5), int(cy - S * 1.5)))


def heart_pts(cx, cy, s, n=90):
    pts = []
    for i in range(n):
        t = TAU * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16.0, cy + y * s / 16.0 * 1.02))
    return pts


def sym_heart(im, cx, cy, S, f=SS):
    """叶脉兽心"""
    d = ImageDraw.Draw(im)
    pts = heart_pts(cx, cy - S * 0.06, S * 1.02)
    d.polygon(pts, fill=INK)
    inner = heart_pts(cx, cy - S * 0.06, S * 0.90)
    d.polygon(inner, fill=CORAL)
    # 叶脉
    d.line([(cx, cy - S * 0.62), (cx, cy + S * 0.72)], fill=CORAL_D, width=int(1.8 * f))
    for k, dy in enumerate((-0.30, 0.02, 0.32)):
        for sx in (-1, 1):
            d.line([(cx, cy + S * dy), (cx + S * sx * 0.46, cy + S * (dy - 0.26))],
                   fill=CORAL_D, width=int(1.5 * f))
    # 高光
    d.ellipse([cx - S * 0.62, cy - S * 0.62, cx - S * 0.18, cy - S * 0.30],
              fill=mix(CORAL, WHITE, 0.45))
    # 顶部小叶
    for sx in (-1, 1):
        pts2 = _leaf_poly(cx + S * sx * 0.16, cy - S * 0.96, S * 0.30, S * 0.20, 90 + sx * 34, 12)
        d.polygon(pts2, fill=LIME)
        d.line(pts2, fill=INK, width=int(1.4 * f))


def sym_basket(im, cx, cy, S, f=SS):
    """藤篮 + 果核"""
    d = ImageDraw.Draw(im)
    # 提手
    d.arc([cx - S * 0.70, cy - S * 1.05, cx + S * 0.70, cy + S * 0.60],
          180, 360, fill=INK, width=int(S * 0.30))
    d.arc([cx - S * 0.70, cy - S * 1.05, cx + S * 0.70, cy + S * 0.60],
          180, 360, fill=BARK, width=int(S * 0.17))
    # 篮内果核
    for dx, dy, r in ((-0.34, -0.10, 0.24), (0.02, -0.22, 0.26), (0.36, -0.06, 0.23)):
        d.ellipse([cx + S * (dx - r), cy + S * (dy - r), cx + S * (dx + r), cy + S * (dy + r)], fill=INK)
        d.ellipse([cx + S * (dx - r), cy + S * (dy - r), cx + S * (dx + r), cy + S * (dy + r)],
                  fill=AMBER)
        d.ellipse([cx + S * (dx - r * 0.55), cy + S * (dy - r * 0.62),
                   cx + S * (dx + r * 0.05), cy + S * (dy - r * 0.18)], fill=AMBER_L)
    # 篮身
    body = [(cx - S * 0.86, cy + S * 0.06), (cx + S * 0.86, cy + S * 0.06),
            (cx + S * 0.66, cy + S * 0.92), (cx - S * 0.66, cy + S * 0.92)]
    d.polygon(body, fill=INK)
    inner = [(cx - S * 0.78, cy + S * 0.12), (cx + S * 0.78, cy + S * 0.12),
             (cx + S * 0.58, cy + S * 0.84), (cx - S * 0.58, cy + S * 0.84)]
    d.polygon(inner, fill=BARK)
    # 编织
    for k in range(3):
        y = cy + S * (0.26 + k * 0.20)
        d.line([(cx - S * 0.74 + S * k * 0.04, y), (cx + S * 0.74 - S * k * 0.04, y)],
               fill=BARK_D, width=int(1.8 * f))
    for k in (-0.4, 0.0, 0.4):
        d.line([(cx + S * k * 1.6, cy + S * 0.14), (cx + S * k * 1.25, cy + S * 0.84)],
               fill=BARK_D, width=int(1.4 * f))
    # 篮口
    d.rounded_rectangle([cx - S * 0.90, cy + S * 0.00, cx + S * 0.90, cy + S * 0.18],
                        radius=S * 0.09, fill=BARK)
    d.rounded_rectangle([cx - S * 0.82, cy + S * 0.02, cx + S * 0.82, cy + S * 0.10],
                        radius=S * 0.05, fill=mix(BARK, AMBER_L, 0.35))


def sym_sundial(im, cx, cy, S, f=SS, rim_col=LIME_L):
    """日晷：12 刻线 + 指针"""
    d = ImageDraw.Draw(im)
    R = S * 1.02
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=rim_col, width=int(2.4 * f))
    # 刻度
    for i in range(12):
        a = TAU * i / 12 - math.pi / 2
        long_ = (i % 3 == 0)
        r0 = R * (0.72 if long_ else 0.80)
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                (cx + math.cos(a) * R * 0.94, cy + math.sin(a) * R * 0.94)],
               fill=rim_col, width=int((2.2 if long_ else 1.4) * f))
    # 指针
    a1 = -math.pi / 2 + 0.0
    a2 = -math.pi / 2 + TAU * 0.30
    d.line([(cx, cy), (cx + math.cos(a1) * R * 0.62, cy + math.sin(a1) * R * 0.62)],
           fill=rim_col, width=int(3.0 * f))
    d.line([(cx, cy), (cx + math.cos(a2) * R * 0.44, cy + math.sin(a2) * R * 0.44)],
           fill=rim_col, width=int(2.4 * f))
    d.ellipse([cx - S * 0.13, cy - S * 0.13, cx + S * 0.13, cy + S * 0.13], fill=rim_col)
    d.ellipse([cx - S * 0.06, cy - S * 0.06, cx + S * 0.06, cy + S * 0.06], fill=FOREST_D)


# ------------------------------------------------------------------ 单品
def make_target(size=(703, 703)):
    """圆形叶纹法阵（替代金色四角星）：环形压暗 + 琥珀双环 + 8 向叶脉"""
    f = 2
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    R = min(W, H) * f * 0.487

    def circ(r):
        return [cx - R * r, cy - R * r, cx + R * r, cy + R * r]

    # 1) 环形压暗（中心透空，不挡角色）
    band = Image.new("L", im.size, 0)
    ImageDraw.Draw(band).ellipse(circ(0.985), fill=118)
    hole = Image.new("L", im.size, 0)
    ImageDraw.Draw(hole).ellipse(circ(0.30), fill=255)
    band = ImageChops.subtract(band, hole)
    band = band.filter(ImageFilter.GaussianBlur(R * 0.02))
    dark = Image.new("RGBA", im.size, (6, 22, 14, 255))
    dark.putalpha(band)
    im.alpha_composite(dark)

    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    # 2) 8 向叶脉（在环带内）
    for i in range(8):
        a = TAU * i / 8 - math.pi / 2
        r0, r1 = 0.30, 0.905
        x0, y0 = cx + math.cos(a) * R * r0, cy + math.sin(a) * R * r0
        x1, y1 = cx + math.cos(a) * R * r1, cy + math.sin(a) * R * r1
        d.line([(x0, y0), (x1, y1)], fill=with_a(LIME_L, 90), width=int(2.6 * f))
        for s in (-1, 1):
            for t in (0.48, 0.66, 0.82):
                px = cx + math.cos(a) * R * t
                py = cy + math.sin(a) * R * t
                aa = a + s * 0.62
                ln = R * (0.075 * (1.0 - t * 0.4))
                d.line([(px, py), (px + math.cos(aa) * ln, py + math.sin(aa) * ln)],
                       fill=with_a(LIME_L, 70), width=int(2.0 * f))

    # 3) 外环（琥珀三重描边）
    d.ellipse(circ(0.985), outline=with_a(AMBER_D, 235), width=int(9.0 * f))
    d.ellipse(circ(0.975), outline=with_a(AMBER_L, 255), width=int(6.2 * f))
    d.ellipse(circ(0.962), outline=with_a(SUN, 190), width=int(2.2 * f))
    # 4) 内环
    d.ellipse(circ(0.345), outline=with_a(LIME_L, 225), width=int(3.8 * f))
    d.ellipse(circ(0.315), outline=with_a(FOREST_D, 190), width=int(2.2 * f))

    # 5) 环上 8 个叶片节点
    for i in range(8):
        a = TAU * i / 8 - math.pi / 2
        px, py = cx + math.cos(a) * R * 0.93, cy + math.sin(a) * R * 0.93
        for s in (-1, 1):
            pts = _leaf_poly(px, py, R * 0.105, R * 0.058,
                             math.degrees(-a) + 90 + s * 46, 12)
            d.polygon(pts, fill=with_a(LIME_L, 200))
            d.line(pts + [pts[0]], fill=with_a(INK, 120), width=int(1.4 * f))

    # 6) 中心嫩芽
    for s in (-1, 1):
        pts = _leaf_poly(cx + s * R * 0.070, cy - R * 0.03, R * 0.135, R * 0.082,
                         90 + s * 52, 12)
        d.polygon(pts, fill=with_a(LIME_L, 245))
    d.line([(cx, cy + R * 0.03), (cx, cy + R * 0.155)], fill=with_a(LIME_L, 245), width=int(3.6 * f))

    im.alpha_composite(lay)
    return finish(im, size, f)


def make_coin(size=(58, 56)):
    """果核币：木质壳牌 + 12 片果鳞 + 中央琥珀果仁 + 顶部小叶"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2 + 1.2 * f
    R = min(W, H) * f * 0.455
    d = ImageDraw.Draw(im)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=INK)
    # 外环壳底
    body = rgrad(im.size, BARK, BARK_D, 0.44, 0.30, 1.5)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([cx - R * 0.90, cy - R * 0.90, cx + R * 0.90, cy + R * 0.90], fill=255)
    im.paste(body, (0, 0), m)
    d = ImageDraw.Draw(im)
    # 12 片果鳞（扇形块，交替明暗）
    N = 12
    for i in range(N):
        a0 = TAU * i / N - math.pi / 2 + 0.035
        a1 = TAU * (i + 1) / N - math.pi / 2 - 0.035
        r0, r1 = R * 0.90, R * 0.70
        seg = [(cx + math.cos(a0) * r1, cy + math.sin(a0) * r1)]
        for k in range(9):
            a = a0 + (a1 - a0) * k / 8
            seg.append((cx + math.cos(a) * r0, cy + math.sin(a) * r0))
        seg.append((cx + math.cos(a1) * r1, cy + math.sin(a1) * r1))
        col = mix(BARK, AMBER_D, 0.30) if i % 2 == 0 else mix(BARK_D, BARK, 0.35)
        d.polygon(seg, fill=col)
        d.line([(cx + math.cos(a0) * r1, cy + math.sin(a0) * r1),
                (cx + math.cos(a0) * r0, cy + math.sin(a0) * r0)],
               fill=mix(BARK_D, INK, 0.55), width=int(1.4 * f))
    # 内槽
    d.ellipse([cx - R * 0.72, cy - R * 0.72, cx + R * 0.72, cy + R * 0.72], fill=INK)
    rr = R * 0.66
    grad = rgrad(im.size, AMBER_L, AMBER_D, 0.42, 0.34, 1.35)
    m2 = Image.new("L", im.size, 0)
    ImageDraw.Draw(m2).ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
    im.paste(grad, (0, 0), m2)
    d = ImageDraw.Draw(im)
    # 果仁纹理（弧线）
    for k in range(3):
        d.arc([cx - rr * (0.78 - k * 0.16), cy - rr * (0.86 - k * 0.10),
               cx + rr * (0.78 - k * 0.16), cy + rr * (0.86 - k * 0.10)],
              200, 340, fill=with_a(AMBER_D, 160), width=int(1.6 * f))
    # 高光
    d.ellipse([cx - rr * 0.66, cy - rr * 0.80, cx - rr * 0.06, cy - rr * 0.24],
              fill=mix(AMBER_L, WHITE, 0.60))
    # 顶部小叶
    for s in (-1, 1):
        pts = _leaf_poly(cx + s * R * 0.34, cy - R * 0.92, R * 0.42, R * 0.26, 90 + s * 44, 12)
        d.polygon(pts, fill=INK)
        pts2 = _leaf_poly(cx + s * R * 0.34, cy - R * 0.92, R * 0.33, R * 0.18, 90 + s * 44, 12)
        d.polygon(pts2, fill=LIME)
    return finish(im, size, f)


def make_ruby(size=(60, 48)):
    """琥珀切面宝石（替代粉红菱形）：五边切面 + 内部刻面 + 深绿描边"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    Rx, Ry = W * f * 0.44, H * f * 0.46

    def shape(rx, ry):
        return [(cx, cy - ry),
                (cx + rx, cy - ry * 0.26),
                (cx + rx * 0.62, cy + ry * 0.74),
                (cx - rx * 0.62, cy + ry * 0.74),
                (cx - rx, cy - ry * 0.26)]

    d = ImageDraw.Draw(im)
    # 墨描边底
    d.polygon(shape(Rx, Ry), fill=INK)
    outer = shape(Rx * 0.90, Ry * 0.90)
    grad = rgrad(im.size, (255, 186, 74, 255), (146, 68, 12, 255), 0.44, 0.30, 1.25)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(outer, fill=255)
    im.paste(grad, (0, 0), m)
    d = ImageDraw.Draw(im)
    # 桌面（上半亮面）
    table = [(cx, cy - Ry * 0.80),
             (cx + Rx * 0.54, cy - Ry * 0.28),
             (cx - Rx * 0.54, cy - Ry * 0.28)]
    d.polygon(table, fill=(252, 206, 126, 210))
    # 刻面线：浅色反光为主
    # 桌面下缘亮线 + 底部暗面（切面感，不做成门框）
    d.line([(cx - Rx * 0.54, cy - Ry * 0.28), (cx + Rx * 0.54, cy - Ry * 0.28)],
           fill=(255, 238, 186, 190), width=int(2.2 * f))
    d.polygon([(cx - Rx * 0.62, cy + Ry * 0.74), (cx + Rx * 0.62, cy + Ry * 0.74),
               (cx + Rx * 0.54, cy + Ry * 0.30), (cx - Rx * 0.54, cy + Ry * 0.30)],
              fill=(132, 58, 10, 70))
    # 柔光高光
    hl = Image.new("L", im.size, 0)
    ImageDraw.Draw(hl).ellipse([cx - Rx * 0.50, cy - Ry * 0.74, cx + Rx * 0.02, cy - Ry * 0.16],
                              fill=210)
    hl = hl.filter(ImageFilter.GaussianBlur(Rx * 0.10))
    m2 = Image.new("L", im.size, 0)
    ImageDraw.Draw(m2).polygon(shape(Rx * 0.86, Ry * 0.86), fill=255)
    im = paint(im, Image.new("RGBA", im.size, (255, 255, 246, 255)),
               ImageChops.multiply(hl, m2), "normal", 1.0)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - Rx * 0.34, cy - Ry * 0.58, cx - Rx * 0.14, cy - Ry * 0.38],
              fill=(255, 255, 252, 235))
    return finish(im, size, f)


def make_nav_btn(kind, size=(85, 87)):
    im = disc_base(size, FOREST_L, FOREST_D, LIME, 2.6, 2.4)
    f = SS
    cx, cy = size[0] * f / 2, size[1] * f / 2
    S = min(size) * f * 0.5 * 0.76
    if kind == "weapons":
        sym_knife(im, cx, cy + 1 * f, S, f)
    elif kind == "heroes":
        sym_heart(im, cx, cy + 2 * f, S * 0.92, f)
    else:
        sym_basket(im, cx, cy - 2 * f, S * 0.92, f)
    return finish(im, size, f)


def make_icon(kind, size, f=SS):
    """sound / music / *_off"""
    W, H = size
    im = disc_base(size, FOREST_L, FOREST_D, LIME, 2.6, 2.2)
    cx, cy = W * f / 2, H * f / 2
    S = min(W, H) * f * 0.5 * 0.60
    if kind.startswith("sound"):
        sym_soundstone(im, cx - S * 0.10, cy, S * 1.02, LIME_L, INK, f)
    else:
        sym_flute(im, cx, cy, S * 1.06, LIME_L, INK, f)
    if kind.endswith("off"):
        d = ImageDraw.Draw(im)
        d.line([(cx - S * 1.18, cy + S * 1.18), (cx + S * 1.18, cy - S * 1.18)],
               fill=CORAL, width=int(4.5 * f))
        d.line([(cx - S * 1.18, cy + S * 1.18), (cx + S * 1.18, cy - S * 1.18)],
               fill=mix(CORAL, WHITE, 0.35), width=int(1.8 * f))
    return finish(im, size, f)


def make_clock(size, f=SS, overlay=False):
    im = disc_base(size, FOREST_L, FOREST_D, LIME, 2.6, 2.4)
    cx, cy = size[0] * f / 2, size[1] * f / 2
    S = min(size) * f * 0.5 * 0.62
    sym_sundial(im, cx, cy, S, f)
    return finish(im, size, f)


def make_ribbon(size=(178, 81), light=False):
    """藤编横条：替代棕金渐变条（btn_selection / btn_red）"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    rad = H * f * 0.20
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W * f - 1, H * f - 1], radius=rad, fill=INK)
    inset = 2.0 * f
    d.rounded_rectangle([inset, inset, W * f - 1 - inset, H * f - 1 - inset],
                        radius=rad - inset * 0.6,
                        fill=with_a(FOREST, 255) if not light else with_a(SAGE, 255))
    # 竖向渐变
    grad = vgrad(im.size, with_a(FOREST_L if not light else SAGE, 255),
                 with_a(DEEP if not light else SAGE_DD, 255), 0.95)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([inset, inset, W * f - 1 - inset, H * f - 1 - inset],
                                        radius=rad - inset * 0.6, fill=255)
    im.paste(grad, (0, 0), m)
    # 颗粒
    g = grain(im.size, 9, 2 * f)
    im = paint(im, Image.merge("RGBA", (g, g, g, Image.new("L", im.size, 255))), m, "multiply", 0.13)
    d = ImageDraw.Draw(im)
    # 上下荧光细线
    for yy in (H * f * 0.20, H * f * 0.80):
        d.line([(rad * 1.4, yy), (W * f - rad * 1.4, yy)],
               fill=with_a(LIME if not light else FOREST, 210), width=int(1.8 * f))
    # 左侧木端 + 叶片
    endw = H * f * 0.62
    d.rounded_rectangle([inset + 1 * f, inset + 1 * f, inset + endw, H * f - 1 - inset - 1 * f],
                        radius=rad * 0.80, fill=with_a(BARK, 255))
    for k in range(2):
        pts = _leaf_poly(inset + endw * 0.5, H * f * (0.36 + k * 0.28),
                         endw * 0.42, endw * 0.22, 32 + k * 26, 12)
        d.polygon(pts, fill=with_a(LIME, 235))
    # 右侧木端
    d.rounded_rectangle([W * f - 1 - inset - endw, inset + 1 * f,
                         W * f - 1 - inset - 1 * f, H * f - 1 - inset - 1 * f],
                        radius=rad * 0.80, fill=with_a(BARK, 255))
    for k in range(2):
        pts = _leaf_poly(W * f - inset - endw * 0.5, H * f * (0.36 + k * 0.28),
                         endw * 0.42, endw * 0.22, 148 - k * 26, 12)
        d.polygon(pts, fill=with_a(LIME, 235))
    # 顶部高光
    hl = Image.new("L", im.size, 0)
    hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle([inset * 2, inset * 1.6, W * f - inset * 2, H * f * 0.46],
                         radius=rad, fill=58)
    hl = hl.filter(ImageFilter.GaussianBlur(H * f * 0.09))
    im = paint(im, Image.new("RGBA", im.size, WHITE), ImageChops.multiply(hl, m), "normal", 1.0)
    return finish(im, size, f)


def make_ads_ico(size=(44, 40)):
    """广告播放键：白色圆角块 + 镂空三角（运行时 tint 后三角透出底色）"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    d = ImageDraw.Draw(im)
    r = H * f * 0.22
    d.rounded_rectangle([1 * f, 1 * f, W * f - 1 * f, H * f - 1 * f], radius=r, fill=WHITE)
    # 镂空三角
    cx, cy = W * f / 2, H * f / 2
    S = min(W, H) * f * 0.5
    tri = [(cx - S * 0.34, cy - S * 0.62), (cx + S * 0.62, cy), (cx - S * 0.34, cy + S * 0.62)]
    hole = Image.new("L", im.size, 0)
    ImageDraw.Draw(hole).polygon(tri, fill=255)
    newa = ImageChops.subtract(im.getchannel("A"), hole)
    im.putalpha(newa)
    return finish(im, size, f)


def make_banner(size=(285, 80)):
    """藤编织带：六边端头 + 编织纹"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    d = ImageDraw.Draw(im)
    notch = H * f * 0.34
    pts = [(notch, 2 * f), (W * f - notch, 2 * f), (W * f - 2 * f, H * f * 0.5),
           (W * f - notch, H * f - 2 * f), (notch, H * f - 2 * f), (2 * f, H * f * 0.5)]
    d.polygon(pts, fill=INK)
    inner = [(x, y) for x, y in pts]
    cx, cy = W * f / 2, H * f / 2
    inner2 = []
    for x, y in inner:
        vx, vy = x - cx, y - cy
        L = max(1e-6, math.hypot(vx, vy))
        k = max(0.0, (L - 3.0 * f) / L)
        inner2.append((cx + vx * k, cy + vy * k))
    d.polygon(inner2, fill=with_a(FOREST_D, 255))
    grad = vgrad(im.size, with_a(FOREST_L, 255), with_a(DEEP, 255), 0.9)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(inner2, fill=255)
    im.paste(grad, (0, 0), m)
    # 编织斜纹
    d = ImageDraw.Draw(im)
    step = H * f * 0.42
    x = -H * f
    while x < W * f + H * f:
        d.line([(x, H * f), (x + step, 0)], fill=with_a(LIME, 30), width=int(3 * f))
        x += step
    # 上下边缘
    d.line([inner2[0], inner2[1]], fill=with_a(LIME, 190), width=int(2.2 * f))
    d.line([inner2[3], inner2[4]], fill=with_a(LIME, 120), width=int(1.8 * f))
    # 两端叶片
    for s, xx in ((1, notch * 1.15), (-1, W * f - notch * 1.15)):
        for k in range(2):
            pts2 = _leaf_poly(xx, H * f * (0.36 + k * 0.30), H * f * 0.30, H * f * 0.15,
                              30 * s + k * 24 * s, 12)
            d.polygon(pts2, fill=with_a(LIME, 200))
    return finish(im, size, f)


def make_task_ico(size=(50, 45)):
    """任务入口：浅底圆 + 深翡翠圆 + 卷叶笔记（替代三条横线）"""
    f = SS * 2
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    R = min(W, H) * f * 0.5
    d = ImageDraw.Draw(im)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=with_a(SAGE, 255))
    r2 = R * 0.80
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=with_a(FOREST_D, 255))
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2],
              outline=with_a(LIME, 255), width=int(R * 0.10))

    S = r2 * 0.92
    # 卷叶（纸面）
    d.rounded_rectangle([cx - S * 0.62, cy - S * 0.78, cx + S * 0.62, cy + S * 0.78],
                        radius=S * 0.18, fill=with_a(INK, 255))
    d.rounded_rectangle([cx - S * 0.54, cy - S * 0.70, cx + S * 0.54, cy + S * 0.70],
                        radius=S * 0.15, fill=with_a(SAGE, 255))
    # 三条叶脉式文字行
    for k, w in enumerate((0.86, 0.62, 0.76)):
        y = cy - S * 0.40 + k * S * 0.38
        d.line([(cx - S * 0.40, y), (cx - S * 0.40 + S * w * 0.86, y)],
               fill=with_a(FOREST, 235), width=int(S * 0.11))
        d.ellipse([cx - S * 0.52, y - S * 0.07, cx - S * 0.38, y + S * 0.07],
                  fill=with_a(LIME, 255))
    # 上下卷轴
    for yy, sgn in ((cy - S * 0.86, 1), (cy + S * 0.86, -1)):
        d.rounded_rectangle([cx - S * 0.74, yy - S * 0.13, cx + S * 0.74, yy + S * 0.13],
                            radius=S * 0.12, fill=with_a(INK, 255))
        d.rounded_rectangle([cx - S * 0.68, yy - S * 0.08, cx + S * 0.68, yy + S * 0.08],
                            radius=S * 0.08, fill=with_a(BARK, 255))
    return finish(im, size, f)



def make_square_round(size=(125, 125)):
    """通用圆角底块：中性浅底面 + 墨绿外描边 + 白色内衬线 + 淡叶脉
    供运行时 tint 上色，任何颜色都能保持"丛林卡牌"结构。"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    rad = min(W, H) * f * 0.155
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W * f - 1, H * f - 1], radius=rad,
                        fill=with_a(FOREST_D, 105))
    inset = 2.0 * f
    d.rounded_rectangle([inset, inset, W * f - 1 - inset, H * f - 1 - inset],
                        radius=rad - inset * 0.7, fill=(236, 238, 228, 255))
    # 柔渐变
    grad = vgrad(im.size, (255, 255, 250, 255), (206, 212, 196, 255), 0.9)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([inset, inset, W * f - 1 - inset, H * f - 1 - inset],
                                        radius=rad - inset * 0.7, fill=255)
    im.paste(grad, (0, 0), m)
    # 极淡叶脉
    vein = leaf_veins(im.size, seed=17, count=4, alpha=38, vertical=False, wobble=0.30)
    im = paint(im, Image.new("RGBA", im.size, with_a(FOREST_D, 255)),
               ImageChops.multiply(vein, m), "normal", 0.55)
    d = ImageDraw.Draw(im)
    # 内衬：上亮下暗，做出织面厚度（tint 后仍成立）
    d.rounded_rectangle([inset + 1.2 * f, inset + 1.2 * f,
                         W * f - 1 - inset - 1.2 * f, H * f - 1 - inset - 1.2 * f],
                        radius=rad - inset * 0.7, outline=(255, 255, 255, 120),
                        width=int(1.4 * f))

    # 顶部柔光
    hl = Image.new("L", im.size, 0)
    ImageDraw.Draw(hl).rounded_rectangle([inset * 2, inset * 1.6, W * f - inset * 2, H * f * 0.46],
                                         radius=rad, fill=48)
    hl = hl.filter(ImageFilter.GaussianBlur(H * f * 0.10))
    im = paint(im, Image.new("RGBA", im.size, WHITE), ImageChops.multiply(hl, m), "normal", 1.0)
    return finish(im, size, f)

def make_round_counter(size=(30, 30)):
    """圆形计数徽章：深翡翠 + 荧光环（替代金色四角星）"""
    f = SS * 2
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    R = min(W, H) * f * 0.5
    d = ImageDraw.Draw(im)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=with_a(INK, 255))
    r2 = R - R * 0.12
    grad = rgrad(im.size, with_a(FOREST_L, 255), with_a(DEEP, 255), 0.5, 0.28, 1.6)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=255)
    im.paste(grad, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2],
              outline=with_a(LIME, 255), width=int(R * 0.14))
    for k in range(3):
        a = -math.pi / 2 + TAU * k / 3
        d.line([(cx + math.cos(a) * r2 * 0.24, cy + math.sin(a) * r2 * 0.24),
                (cx + math.cos(a) * r2 * 0.60, cy + math.sin(a) * r2 * 0.60)],
               fill=with_a(LIME_L, 210), width=int(R * 0.11))
    return finish(im, size, f)


def make_battery(size=(95, 49)):
    """能量/电能：深翡翠圆 + 竖直大叶 + 叶脉（替代金星）"""
    im = disc_base(size, FOREST_L, FOREST_D, LIME, 2.6, 2.0)
    f = SS
    cx, cy = size[0] * f / 2, size[1] * f / 2
    R = min(size) * f * 0.5
    d = ImageDraw.Draw(im)
    pts = _leaf_poly(cx, cy - R * 0.02, R * 0.74, R * 0.34, 90, 16)
    d.polygon(pts, fill=with_a(INK, 255))
    pts2 = _leaf_poly(cx, cy - R * 0.02, R * 0.64, R * 0.27, 90, 16)
    d.polygon(pts2, fill=with_a(LIME_L, 255))
    d.line([(cx, cy - R * 0.42), (cx, cy + R * 0.44)],
           fill=with_a(FOREST_D, 235), width=int(R * 0.07))
    for k in (-0.24, -0.02, 0.20):
        for sx in (-1, 1):
            d.line([(cx, cy + R * k), (cx + sx * R * 0.22, cy + R * (k - 0.20))],
                   fill=with_a(FOREST_D, 190), width=int(R * 0.055))
    return finish(im, size, f)


def make_scroll(size=(54, 58)):
    """卷叶卷轴（任务入口）"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    d = ImageDraw.Draw(im)
    R = min(W, H) * f * 0.47
    # 底圆
    im2 = disc_base(size, FOREST_L, FOREST_D, LIME, 2.4, 2.2)
    im.alpha_composite(im2)
    d = ImageDraw.Draw(im)
    S = R * 0.62
    # 卷轴纸（卷起的叶）
    d.rounded_rectangle([cx - S * 0.82, cy - S * 0.92, cx + S * 0.82, cy + S * 0.92],
                        radius=S * 0.22, fill=INK)
    d.rounded_rectangle([cx - S * 0.72, cy - S * 0.82, cx + S * 0.72, cy + S * 0.82],
                        radius=S * 0.18, fill=SAGE)
    # 文字行
    for k, w in enumerate((0.92, 0.74, 0.86, 0.58)):
        y = cy - S * 0.50 + k * S * 0.34
        d.line([(cx - S * 0.50, y), (cx - S * 0.50 + S * w * 1.05, y)],
               fill=FOREST_D, width=int(2.0 * f))
    # 卷轴上滚
    d.rounded_rectangle([cx - S * 0.96, cy - S * 1.10, cx + S * 0.96, cy - S * 0.80],
                        radius=S * 0.16, fill=INK)
    d.rounded_rectangle([cx - S * 0.88, cy - S * 1.04, cx + S * 0.88, cy - S * 0.86],
                        radius=S * 0.13, fill=BARK)
    d.rounded_rectangle([cx - S * 0.96, cy + S * 0.86, cx + S * 0.96, cy + S * 1.16],
                        radius=S * 0.16, fill=INK)
    d.rounded_rectangle([cx - S * 0.88, cy + S * 0.90, cx + S * 0.88, cy + S * 1.08],
                        radius=S * 0.13, fill=BARK)
    return finish(im, size, f)


def make_star_small(size, kind="leaf"):
    """target_critical / target_weak 小标记"""
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    S = min(W, H) * f * 0.5
    d = ImageDraw.Draw(im)
    if kind == "leaf":
        for s in (-1, 1):
            pts = _leaf_poly(cx + s * S * 0.30, cy - S * 0.10, S * 0.62, S * 0.34,
                             90 + s * 54, 14)
            d.polygon(pts, fill=INK)
            pts2 = _leaf_poly(cx + s * S * 0.30, cy - S * 0.10, S * 0.54, S * 0.26,
                              90 + s * 54, 14)
            d.polygon(pts2, fill=LIME if s < 0 else LIME_L)
        d.line([(cx, cy + S * 0.10), (cx, cy + S * 0.74)], fill=INK, width=int(S * 0.16))
    return finish(im, size, f)


def make_arrow(size=(36, 32)):
    f = SS
    W, H = size
    im = blank(W, H, f)
    cx, cy = W * f / 2, H * f / 2
    d = ImageDraw.Draw(im)
    pts = [(cx, cy - H * f * 0.44), (cx + W * f * 0.40, cy), (cx + W * f * 0.16, cy),
           (cx + W * f * 0.16, cy + H * f * 0.44), (cx - W * f * 0.16, cy + H * f * 0.44),
           (cx - W * f * 0.16, cy), (cx - W * f * 0.40, cy)]
    d.polygon(pts, fill=INK)
    inner = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        L = max(1e-6, math.hypot(vx, vy))
        k = max(0.0, (L - 2.2 * f) / L)
        inner.append((cx + vx * k, cy + vy * k))
    d.polygon(inner, fill=LIME)
    return finish(im, size, f)


# ------------------------------------------------------------------ 任务表
JOBS = [
    ("Assets/Sprites/target.png", lambda: (make_target(), "keep")),
    ("Assets/Sprites/target_critical.png", lambda: make_star_small((52, 52), "leaf")),
    ("Assets/Sprites/target_weak.png", lambda: make_star_small((52, 52), "leaf")),
    ("Assets/Sprites/target_triangle.png", lambda: make_arrow((36, 32))),
    ("Assets/Sprites/coin_ico.png", lambda: make_coin((58, 56))),
    ("Assets/Sprites/ruby_ico.png", lambda: make_ruby((60, 48))),
    ("Assets/Sprites/UI_btn_weapons.png", lambda: make_nav_btn("weapons", (85, 87))),
    ("Assets/Sprites/UI_btn_heroes.png", lambda: make_nav_btn("heroes", (85, 87))),
    ("Assets/Sprites/UI_btn_shop.png", lambda: make_nav_btn("shop", (85, 87))),
    ("Assets/Sprites/btn_icon_sound.png", lambda: make_icon("sound", (42, 53))),
    ("Assets/Sprites/btn_icon_sound_off.png", lambda: make_icon("sound_off", (81, 81))),
    ("Assets/Sprites/btn_icon_music.png", lambda: make_icon("music", (53, 53))),
    ("Assets/Sprites/btn_icon_music_off.png", lambda: make_icon("music_off", (81, 81))),
    ("Assets/Sprites/btn_options.png", lambda: make_clock((57, 58))),
    ("Assets/Sprites/btn_pause.png", lambda: make_clock((57, 58))),
    ("Assets/Resources/UI/UI_weaponStatusClock.png", lambda: make_clock((75, 77))),
    ("Assets/Resources/UI/UI_weaponStatusOverlay.png", lambda: make_clock((74, 76))),
    ("Assets/Resources/UI/btn_selection.png", lambda: make_ribbon((178, 81), light=True)),
    ("Assets/Resources/UI/btn_red.png", lambda: make_ribbon((178, 81), light=False)),
    ("Assets/Sprites/UI_ads_ico.png", lambda: (make_ads_ico((44, 40)), "keep")),
    ("Assets/Sprites/UI_mission_banner.png", lambda: make_banner((285, 80))),
    ("Assets/AdSDK/AdSDK/Resources/侧边栏 (2).png", lambda: make_scroll((54, 58))),
    ("Assets/Sprites/btn_icon_twitter.png", lambda: make_task_ico((50, 45))),
    ("Assets/Sprites/btn_icon_battery.png", lambda: make_battery((95, 49))),
    ("Assets/Sprites/UI_round_counter.png", lambda: make_round_counter((30, 30))),
    ("Assets/Sprites/square_round.png", lambda: make_square_round((125, 125))),
]


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    for rel, fn in JOBS:
        src = os.path.join(ROOT, rel)
        if not os.path.exists(src):
            print("SKIP missing", rel)
            continue
        if only and not any(o in os.path.basename(rel) for o in only):
            continue
        orig = Image.open(src).convert("RGBA")
        res = fn()
        keep_alpha = False
        if isinstance(res, tuple):
            res, flag = res
            keep_alpha = (flag == "keep")
        new = res
        if new.size != orig.size:
            new = new.resize(orig.size, Image.LANCZOS)
        if not keep_alpha:
            # 默认保留自身 alpha：图标符号已整体重设计，套原 alpha 会产生黑色残影
            keep_alpha = True
        dst = os.path.join(OUTD, os.path.basename(rel))
        new.save(dst, optimize=True)
        print("OK", os.path.basename(rel), orig.size, "(keep-alpha)" if keep_alpha else "")


if __name__ == "__main__":
    main()
