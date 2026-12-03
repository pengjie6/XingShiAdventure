"""从 AI 立绘抠出角色（粉紫渐变背景）—— 抗粉边版

步骤：
1) 色彩判据 + 边界泛洪，得到背景掩码；
2) 主体腐蚀 3px 作为“核心”，彻底甩掉与粉色混合的边缘像素；
3) 用核心颜色向外扩散填充 RGB（防止缩放时把粉色拉进来）；
4) 按最暗行（靴底）裁掉脚下的软阴影。

用法：python _jungle/cut_pink.py <src> <out>
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def key_pink(rgb):
    a = rgb.astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = (r + g + b) // 3
    pink = (b - g >= 0) & (lum > 95) & (r > 90)
    h, w = pink.shape

    out = np.zeros((h, w), bool)
    q = deque()

    def push(y, x):
        if pink[y, x] and not out[y, x]:
            out[y, x] = True
            q.append((y, x))

    for x in range(w):
        push(0, x)
        push(h - 1, x)
    for y in range(h):
        push(y, 0)
        push(y, w - 1)

    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and pink[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True
                q.append((ny, nx))
    return out


def main():
    src, out = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGB")
    rgb = np.array(im)
    h, w, _ = rgb.shape

    wide = rgb.copy()
    wide[int(h * 0.945):, int(w * 0.55):] = (206, 155, 160)   # 水印条刷成背景色
    bg = key_pink(wide)
    fg = ~bg

    # 核心：腐蚀 3px
    core = np.array(Image.fromarray((fg * 255).astype(np.uint8))
                    .filter(ImageFilter.MinFilter(7))) > 127

    # 按靴底裁掉软阴影：只看中间区域（避开角标文字），最下方仍出现深色像素的行
    lum = rgb.astype(np.int16).mean(axis=2)
    band = lum[:int(h * 0.94), int(w * 0.20):int(w * 0.80)]
    dark_rows = np.where((band < 95).sum(axis=1) > 4)[0]
    sole = int(dark_rows.max()) if len(dark_rows) else h
    cut_y = min(h, sole + 4)
    core[cut_y:, :] = False

    # 颜色外扩（只用核心像素的颜色）
    rgb_f = rgb.astype(np.float32)
    known = core.astype(np.float32)
    cur = rgb_f.copy()
    for _ in range(6):
        acc = np.zeros_like(cur)
        cnt = np.zeros((h, w), np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sh = np.roll(np.roll(cur, dy, 0), dx, 1)
            km = np.roll(np.roll(known, dy, 0), dx, 1)
            acc += sh * km[..., None]
            cnt += km
        need = (known < 0.5) & (cnt > 0)
        cur[need] = acc[need] / cnt[need][:, None]
        known = np.maximum(known, need.astype(np.float32))

    alpha = (core * 255).astype(np.uint8)
    alpha_img = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.array(alpha_img)

    rgba = np.dstack([np.clip(cur, 0, 255), alpha]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")

    m = alpha > 40
    ys, xs = np.nonzero(m)
    img = img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    img.save(out)
    print("out", out, img.size, "sole_y", sole)


if __name__ == "__main__":
    main()
