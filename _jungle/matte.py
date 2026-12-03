"""AI 立绘抠图（alpha matting + 确定前景核心）

原理：
1) 色彩判据 + 边界泛洪，得到“确定背景”；
2) 对背景做扩散插值，得到全图背景色估计 B（背景是平滑渐变，扩散很准）；
3) “确定前景核心” = 背景掩码腐蚀，核心内 alpha 恒为 1，避免肤色被误判成半透明；
4) 其余像素用 I = a*F + (1-a)*B 反解 a，并还原前景色 F，消除粉边；
5) 偏粉像素（蓝通道接近绿通道）一律判背景；按靴底裁掉脚下软阴影。

用法：python _jungle/matte.py <src> <out>
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def flood_bg(rgb):
    a = rgb.astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = (r + g + b) // 3
    pink = (b - g >= -6) & (lum > 95) & (r > 90)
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


def diffuse(rgb, known, iters=240):
    h, w, _ = rgb.shape
    B = rgb.astype(np.float32).copy()
    km = known.astype(np.float32)
    B[~known] = 0
    for _ in range(iters):
        acc = np.zeros_like(B)
        cnt = np.zeros((h, w), np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            acc += np.roll(np.roll(B, dy, 0), dx, 1)
            cnt += np.roll(np.roll(km, dy, 0), dx, 1)
        upd = (km < 0.5) & (cnt > 0)
        B[upd] = acc[upd] / cnt[upd][:, None]
        km = np.maximum(km, upd.astype(np.float32))
    return B


def main():
    src, out = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGB")
    W, H = im.size

    small = im.resize((W // 2, H // 2), Image.LANCZOS)
    rgb_s = np.array(small)
    h, w, _ = rgb_s.shape

    wide = rgb_s.copy()
    wide[int(h * 0.94):, int(w * 0.5):] = (206, 155, 160)   # 水印条刷成背景色
    bgm = flood_bg(wide)

    core = np.array(Image.fromarray(((~bgm) * 255).astype(np.uint8))
                    .filter(ImageFilter.MinFilter(13))) > 127   # 腐蚀 ~6px

    B = diffuse(wide, bgm, iters=240)
    diff = np.linalg.norm(rgb_s.astype(np.float32) - B, axis=2)

    a_mat = np.clip((diff - 24.0) / 46.0, 0, 1)
    a_mat[a_mat < 0.25] = 0.0
    g_ = rgb_s[..., 1].astype(np.int16)
    b_ = rgb_s[..., 2].astype(np.int16)
    pinkish = (b_ - g_) >= -8                       # 偏粉（与背景同色系）
    a_mat[pinkish] = 0.0
    alpha = np.where(core, 1.0, a_mat)
    alpha[pinkish] = 0.0                            # 即使落在核心区，偏粉也判背景

    a3 = np.maximum(alpha, 0.28)[..., None]
    F = (rgb_s.astype(np.float32) - (1 - alpha[..., None]) * B) / a3
    F = np.clip(F, 0, 255)
    F = np.where(core[..., None], rgb_s.astype(np.float32), F)

    alpha_full = np.array(Image.fromarray((alpha * 255).astype(np.uint8))
                          .resize((W, H), Image.LANCZOS))
    F_full = np.array(Image.fromarray(F.astype(np.uint8)).resize((W, H), Image.LANCZOS))

    rgb_full = np.array(im)
    lum = rgb_full.astype(np.int16).mean(axis=2)
    band = lum[:int(H * 0.94), int(W * 0.20):int(W * 0.80)]
    dark = np.where((band < 95).sum(axis=1) > 4)[0]
    sole = int(dark.max()) if len(dark) else H
    alpha_full[min(H, sole + 4):, :] = 0

    # 闭运算补掉 1~2px 的细缝，再做中值平滑
    ai = Image.fromarray(alpha_full)
    ai = ai.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    ai = ai.filter(ImageFilter.MedianFilter(3))
    alpha_full = np.array(ai)

    if alpha_full.max() == 0:
        raise SystemExit("抠图失败：全透明")

    rgba = np.dstack([F_full, alpha_full]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    ys, xs = np.nonzero(alpha_full > 30)
    img = img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    img.save(out)
    print("out", out, img.size, "sole", sole)


if __name__ == "__main__":
    main()
