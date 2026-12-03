"""AI 立绘抠图：从边界泛洪去背景（按相邻像素色差，可跨越渐变色），
保留最大连通主体、填洞、边缘抗锯齿、颜色去污染。

用法：python _jungle/cut_ai.py <src.png> <out.png>
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def flood_bg(rgb, tol=13):
    """从四边向内泛洪，相邻像素每通道差 <= tol 视为背景。
    返回 True 表示背景。"""
    h, w, _ = rgb.shape
    bg = np.zeros((h, w), bool)
    q = deque()

    def push(y, x):
        if not bg[y, x]:
            bg[y, x] = True
            q.append((y, x))

    for x in range(w):
        push(0, x)
        push(h - 1, x)
    for y in range(h):
        push(y, 0)
        push(y, w - 1)

    a = rgb.astype(np.int16)
    while q:
        y, x = q.popleft()
        c = a[y, x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx]:
                d = np.abs(a[ny, nx] - c)
                if d.max() <= tol:
                    bg[ny, nx] = True
                    q.append((ny, nx))
    return bg


def largest_component(mask):
    """保留最大连通域（8 邻域）"""
    from scipy import ndimage  # 若无 scipy 走退化路径
    lbl, n = ndimage.label(mask, structure=np.ones((3, 3), int))
    if n <= 1:
        return mask
    sizes = ndimage.sum(mask, lbl, range(1, n + 1))
    return lbl == (int(np.argmax(sizes)) + 1)


def fill_holes(mask):
    from scipy import ndimage
    return ndimage.binary_fill_holes(mask)


def main():
    src, out = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGB")
    rgb = np.array(im)
    h, w, _ = rgb.shape

    bg = flood_bg(rgb, tol=13)
    fg = ~bg

    try:
        fg = largest_component(fg)
        fg = fill_holes(fg)
    except Exception as e:                                    # scipy 缺失时退化
        print("scipy 不可用，跳过连通域处理:", e)

    # 腐蚀 1px 去掉白边，再模糊做抗锯齿
    a = Image.fromarray((fg * 255).astype(np.uint8))
    a = a.filter(ImageFilter.MinFilter(3))
    a = a.filter(ImageFilter.GaussianBlur(0.9))
    alpha = np.array(a)

    # 颜色去污染：把主体外扩 3px 内的颜色向内传播，替换边缘被背景污染的 RGB
    known = fg.copy()
    rgb_f = rgb.astype(np.float32)
    known_f = known.astype(np.float32)
    cur = rgb_f.copy()
    for _ in range(3):
        acc = np.zeros_like(cur)
        cnt = np.zeros((h, w), np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sh = np.roll(np.roll(cur, dy, 0), dx, 1)
            km = np.roll(np.roll(known_f, dy, 0), dx, 1)
            acc += sh * km[..., None]
            cnt += km
        need = (~known) & (cnt > 0)
        cur[need] = acc[need] / cnt[need][:, None]
        known = known | need

    rgba = np.dstack([np.clip(cur, 0, 255), alpha]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    bb = alpha > 40
    ys, xs = np.nonzero(bb)
    img = img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    img.save(out)
    print("out", out, img.size, "背景占比", round(float(bg.mean()), 3))


if __name__ == "__main__":
    main()
