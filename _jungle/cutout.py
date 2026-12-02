# -*- coding: utf-8 -*-
"""把 AI 立绘（渐变纯色背景）抠成透明底 sprite：逐行背景参考 + 最大连通域 + 边缘羽化"""
import numpy as np
from PIL import Image, ImageFilter
from collections import deque


def row_bg(a):
    """每行用左右边缘像素的中值作为该行背景色（适配竖向渐变）"""
    h, w, _ = a.shape
    pad = max(6, w // 40)
    left = a[:, :pad].astype(np.float32)
    right = a[:, -pad:].astype(np.float32)
    edge = np.concatenate([left, right], axis=1)
    return np.median(edge, axis=1)  # (h,3)


def largest_component(mask):
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    best = np.zeros((h, w), dtype=bool)
    best_n = 0
    ys, xs = np.nonzero(mask)
    for sy, sx in zip(ys, xs):
        if seen[sy, sx]:
            continue
        q = deque([(sy, sx)])
        seen[sy, sx] = True
        comp = []
        while q:
            y, x = q.popleft()
            comp.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(comp) > best_n:
            best_n = len(comp)
            best = np.zeros((h, w), dtype=bool)
            for y, x in comp:
                best[y, x] = True
    return best


def fill_holes(mask):
    """从边界 flood 背景，剩下的空洞补成前景"""
    h, w = mask.shape
    bg = ~mask
    seen = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and bg[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    holes = bg & ~seen
    return mask | holes


def cut(path, out_path, thr=30, remove_shadow=True):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    h, w, _ = a.shape
    bg = row_bg(a)[:, None, :]
    diff = np.sqrt(((a - bg) ** 2).sum(axis=2))

    fg = diff > thr

    # 阴影：亮度低于本行背景但色差中等（多数为低饱和灰）
    if remove_shadow:
        lum = a.mean(axis=2)
        bgl = bg[:, 0, :].mean(axis=1)[:, None]
        shadowish = (lum < bgl - 6) & (diff < thr * 2.2) & (np.abs(a[..., 0] - a[..., 2]) < 26)
        # 只去掉靠下、靠外的阴影区（避免动到靴子的深色描边）
        shadowish[: int(h * 0.72)] = False
        fg = fg & ~shadowish

    # 去孤点 + 连通域
    fg = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(
        ImageFilter.MedianFilter(5))) > 127
    fg = largest_component(fg)
    fg = fill_holes(fg)

    alpha = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.8))).astype(np.float32)

    # 颜色去边：把 alpha 边缘向内收缩 2px 取色，避免背景色溢出
    rgb = a.copy()
    inner = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(
        ImageFilter.MinFilter(5))).astype(np.float32) / 255.0
    src = a * inner[..., None] + rgb * (1 - inner[..., None])
    edge = (alpha > 5) & (inner < 0.9)
    rgb[edge] = src[edge]

    out = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    bbox = img.split()[3].point(lambda v: 255 if v > 20 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    img.save(out_path)
    print("cut ->", out_path, img.size)
    return img


if __name__ == "__main__":
    cut("_jungle/_hero_ai02.png", "_jungle/_hero_cut.png")
