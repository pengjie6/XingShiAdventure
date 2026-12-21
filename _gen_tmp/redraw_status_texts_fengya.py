# -*- coding: utf-8 -*-
"""重绘 status 弹字动画帧 v2: 逐字绘制+字间距, 保证小尺寸可读
CRITICAL!/MISS!/WEAK! -> 暴击!/落空!/虚弱!"""
from PIL import Image, ImageDraw, ImageFont
import os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'Assets', 'Sprites')
FONT = 'C:/Windows/Fonts/msyhbd.ttc'

GROUPS = [
    (r'critical_anim%02d.png', 15, ['暴', '击', '!']),
    (r'miss_anim%02d.png',     15, ['落', '空', '!']),
    (r'weak_anim%02d.png',     15, ['虚', '弱', '!']),
]

FILL_TOP = (170, 218, 252, 255)
FILL_BOT = (78, 152, 220, 255)
STROKE   = (18, 46, 84, 255)
SHEAR    = 0.15

def render_chars(chars, px, rot=0.0):
    """逐字绘制, 字间距 12%, 描边 9%, 渐变填充, 再切变斜体"""
    font = ImageFont.truetype(FONT, int(px))
    sw = max(2, int(px * 0.09))
    gap = int(px * 0.12)
    # 先量每个字宽度
    widths = []
    for c in chars:
        b = font.getbbox(c, stroke_width=sw)
        widths.append(b[2] - b[0])
    total_w = sum(widths) + gap * (len(chars) - 1)
    asc, desc = font.getmetrics()
    total_h = asc + desc + sw * 2
    pad = sw * 3 + int(px * 0.3)
    img = Image.new('RGBA', (total_w + pad * 2, total_h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for c, cw in zip(chars, widths):
        d.text((x, pad), c, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=STROKE)
        x += cw + gap
    bbox = img.getbbox()
    img = img.crop(bbox)
    # 渐变填充 (保留描边: 只对非描边区域太难, 直接整体渐变, 描边色深不受影响)
    grad = Image.new('RGBA', img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y0, y1 = 0, img.height
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        r = int(FILL_TOP[0] + (FILL_BOT[0] - FILL_TOP[0]) * t)
        g = int(FILL_TOP[1] + (FILL_BOT[1] - FILL_TOP[1]) * t)
        b = int(FILL_TOP[2] + (FILL_BOT[2] - FILL_TOP[2]) * t)
        gd.line([(0, y), (img.width, y)], fill=(r, g, b, 255))
    # 用原 alpha 蒙版: 描边+文字都用渐变也行, 但描边会变蓝。改为:
    # 文字主体(无描边)重画一遍作为内部蒙版
    inner = Image.new('RGBA', img.size, (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    # 重新按相同布局画内部文字
    return img, grad  # 占位

def render(chars, px, rot=0.0):
    font = ImageFont.truetype(FONT, int(px))
    sw = max(2, int(px * 0.09))
    gap = int(px * 0.12)
    widths = []
    for c in chars:
        b = font.getbbox(c, stroke_width=sw)
        widths.append(b[2] - b[0])
    total_w = sum(widths) + gap * (len(chars) - 1)
    asc, desc = font.getmetrics()
    total_h = asc + desc + sw * 2
    pad = sw * 3 + int(px * 0.3)
    W, H = total_w + pad * 2, total_h + pad * 2
    # 1) 带描边整字
    outer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(outer)
    x = pad
    for c, cw in zip(chars, widths):
        d.text((x, pad), c, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=STROKE)
        x += cw + gap
    # 2) 仅内部文字 (无描边) -> 渐变蒙版
    inner = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(inner)
    x = pad
    for c, cw in zip(chars, widths):
        d2.text((x, pad), c, font=font, fill=(255, 255, 255, 255))
        x += cw + gap
    bbox = inner.getbbox()
    if bbox:
        grad = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        y0, y1 = bbox[1], bbox[3]
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            r = int(FILL_TOP[0] + (FILL_BOT[0] - FILL_TOP[0]) * t)
            g = int(FILL_TOP[1] + (FILL_BOT[1] - FILL_TOP[1]) * t)
            b = int(FILL_TOP[2] + (FILL_BOT[2] - FILL_TOP[2]) * t)
            gd.line([(0, y), (W, y)], fill=(r, g, b, 255))
        inner_alpha = inner.split()[3]
        grad.putalpha(inner_alpha)
        outer.alpha_composite(grad)
    # 3) 斜体切变
    out = outer.transform(outer.size, Image.AFFINE, (1, SHEAR, -SHEAR * H / 2, 0, 1, 0),
                          resample=Image.BICUBIC)
    if rot:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out

for pat, n, chars in GROUPS:
    for i in range(1, n + 1):
        fp = os.path.join(SPR, pat % i)
        orig = Image.open(fp)
        w, h = orig.size
        rnd = random.Random(2000 + i)
        px = int(h * (0.80 + rnd.uniform(-0.03, 0.03)))
        rot = rnd.uniform(-2.0, 2.0)
        txt = render(chars, px, rot=rot)
        # 等比缩放适配原帧, 上下留 4% 边距
        avail_h = int(h * 0.96)
        avail_w = int(w * 0.96)
        scale = min(avail_h / txt.height, avail_w / txt.width)
        tw, th = max(1, int(txt.width * scale)), max(1, int(txt.height * scale))
        txt = txt.resize((tw, th), Image.LANCZOS)
        canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        canvas.paste(txt, ((w - tw) // 2, (h - th) // 2), txt)
        canvas.save(fp)
        print('ok', pat % i, (w, h), '->', (tw, th))

print('done')
