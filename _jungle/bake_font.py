# -*- coding: utf-8 -*-
"""丛林闯关奇遇 —— 重建中文 SDF 字库（纯 Python，无需 Unity）。

策略：
  * 扫描 Assets 下所有文本中的汉字 + 显式补充新名词用字
  * 用 PIL + 欧氏距离变换生成 SDF 图集（PointSize 60 / Padding 5 / Spread 5，与原资源一致）
  * **只替换 .asset 里的 m_fontInfo 与 m_glyphInfoList**，头部设置与尾部 kerning 原样保留
  * .meta 一律不动（GUID / 导入设置保持，引用不会断）
"""
import os, re, sys
import numpy as np
from PIL import Image, ImageFont, ImageDraw

ROOT = r"D:/unitystudy/project/小小RPG"
os.chdir(ROOT)

FDIR = "Assets/Resources/fonts & materials"
TTF = "Assets/AdSDK/AdSDK/Font/DroidSansFallback.ttf"
SIZE, PAD, SPREAD = 60, 5, 5.0
ATLAS_W, ATLAS_H = 4096, 2048

OUT_PNG = os.path.join(FDIR, "DroidSansFallback SDF Atlas.png")
OUT_ASSET = os.path.join(FDIR, "DroidSansFallback SDF.asset")
BAK = "_jungle/font_bak"

# 显式补充：新游戏名 / 新名词 / 新 UI 文案
EXTRA = (
    "丛林闯关奇遇 森野行者 荧光蕈菇 朽木树妖 松果精怪 野莓刺球 翠鳞飞蜥 白骨藤尸 青藤蛇 "
    "密林毒蛛 雾隐猿灵 独眼蟾王 泥沼蜥人 嗜血蚂蟥 腐毒孢菇 焰尾守宫 鸣泉树蛙 "
    "刀 木槌 弩 藤护手 镰 标枪 小砍刀 狼牙棒 吹箭 果核 琥珀珠 活力 藤钥 试炼 秘境 翡翠宝匣 "
    "雨林游侠 丛林巫祝 丛林工坊 英雄气血 闯关完成 免费果核 添加果核 添加琥珀珠 上一秘境 下一秘境 "
    "解锁下一秘境 试炼 波 回合 "
)


def collect_chars():
    chars = set(chr(c) for c in range(32, 127))
    chars |= set("，。！？：；、（）《》“”‘’…—～·％＋－×÷【】「」『』〈〉￥")
    exts = (".unity", ".prefab", ".cs", ".asset", ".txt", ".json", ".xml", ".csv")
    for dp, dn, fn in os.walk("Assets"):
        if "TextMesh Pro" in dp or "Unity.TextMeshPro" in dp:
            continue
        for f in fn:
            if not f.endswith(exts):
                continue
            try:
                s = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if f.endswith((".unity", ".prefab", ".asset")):
                s = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)
            for ch in s:
                if "\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f" or "\uff00" <= ch <= "\uffef":
                    chars.add(ch)
    chars |= set(EXTRA)
    return sorted(c for c in chars if c not in "\t\r\n")


def edt_1d(f):
    n = len(f)
    d = np.zeros(n)
    v = np.zeros(n, dtype=int)
    z = np.zeros(n + 1)
    k = 0
    v[0] = 0
    z[0] = -1e20
    z[1] = 1e20
    for q in range(1, n):
        s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k])
        while s <= z[k]:
            k -= 1
            s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k])
        k += 1
        v[k] = q
        z[k] = s
        z[k + 1] = 1e20
    k = 0
    for q in range(n):
        while z[k + 1] < q:
            k += 1
        d[q] = (q - v[k]) ** 2 + f[v[k]]
    return d


def edt(mask):
    h, w = mask.shape
    INF = 1e12
    f = np.where(mask, INF, 0.0)
    for y in range(h):
        f[y] = edt_1d(f[y])
    for x in range(w):
        f[:, x] = edt_1d(f[:, x])
    d_out = np.sqrt(f)
    g = np.where(mask, 0.0, INF)
    for y in range(h):
        g[y] = edt_1d(g[y])
    for x in range(w):
        g[:, x] = edt_1d(g[:, x])
    d_in = np.sqrt(g)
    return np.where(mask, d_out, -d_in)


def main():
    os.makedirs(BAK, exist_ok=True)
    for p in (OUT_PNG, OUT_ASSET):
        b = os.path.join(BAK, os.path.basename(p))
        if not os.path.exists(b):
            open(b, "wb").write(open(p, "rb").read())

    chars = collect_chars()
    print("字符数:", len(chars))
    font = ImageFont.truetype(TTF, SIZE)
    ascent, descent = font.getmetrics()
    print("ascent/descent:", ascent, descent)

    glyphs, surfaces = [], {}
    for ch in chars:
        try:
            mask, offset = font.getmask2(ch, mode="L")
        except Exception:
            continue
        w, h = mask.size
        if w <= 0 or h <= 0:
            glyphs.append(dict(ch=ch, x=0, y=0, w=0, h=0, xoff=0, yoff=0,
                               adv=float(font.getlength(ch)), blank=True))
            continue
        arr = np.array(mask, dtype=np.uint8)
        if arr.ndim == 1:
            arr = arr.reshape(h, w)
        binary = arr > 127
        if binary.sum() == 0:
            glyphs.append(dict(ch=ch, x=0, y=0, w=0, h=0, xoff=0, yoff=0,
                               adv=float(font.getlength(ch)), blank=True))
            continue
        sd = edt(binary)
        alpha = 128.0 + 127.0 * np.clip(sd / SPREAD, -1.0, 1.0)
        canvas = np.zeros((h + 2 * PAD, w + 2 * PAD), dtype=np.uint8)
        canvas[PAD:PAD + h, PAD:PAD + w] = alpha.astype(np.uint8)
        xoff = float(offset[0])
        yoff = float(ascent - offset[1])
        adv = float(font.getlength(ch))
        glyphs.append(dict(ch=ch, w=w, h=h, xoff=xoff, yoff=yoff, adv=adv, blank=False))
        surfaces[ch] = canvas

    order = sorted([g for g in glyphs if not g["blank"]], key=lambda g: (-g["h"], -g["w"]))
    atlas = np.zeros((ATLAS_H, ATLAS_W), dtype=np.uint8)
    cx, cy, shelf = PAD, PAD, 0
    for g in order:
        cw, chh = g["w"] + 2 * PAD, g["h"] + 2 * PAD
        if cx + cw + PAD > ATLAS_W:
            cx, cy, shelf = PAD, cy + shelf + PAD, 0
        if cy + chh + PAD > ATLAS_H:
            raise RuntimeError("图集空间不足")
        atlas[cy:cy + chh, cx:cx + cw] = surfaces[g["ch"]]
        g["x"], g["y"] = cx + PAD, cy + PAD
        cx += cw + PAD
        shelf = max(shelf, chh)
    print("占用高度:", cy + shelf + PAD)

    rgba = np.empty((ATLAS_H, ATLAS_W, 4), dtype=np.uint8)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = 255
    rgba[..., 3] = atlas
    Image.fromarray(rgba, "RGBA").save(OUT_PNG)
    print("图集已写")

    cap = 0.0
    try:
        b = font.getbbox("H")
        cap = float(b[3] - b[1])
    except Exception:
        cap = SIZE * 0.7

    def gline(g):
        return (f"  - id: {ord(g['ch'])}\n"
                f"    serializedVersion: 2\n"
                f"    x: {g['x']}\n    y: {g['y']}\n"
                f"    width: {g['w']}\n    height: {g['h']}\n"
                f"    xOffset: {round(g['xoff'], 4)}\n    yOffset: {round(g['yoff'], 4)}\n"
                f"    xAdvance: {round(g['adv'], 4)}\n    scale: 1\n")

    count = len(glyphs)
    space_adv = float(font.getlength(" "))
    fontinfo = f"""  m_fontInfo:
    Name: "Droid Sans Fallback"
    PointSize: {SIZE}
    Scale: 1
    CharacterCount: {count}
    LineHeight: {ascent + descent}
    Baseline: 0
    Ascender: {ascent}
    CapHeight: {round(cap, 4)}
    Descender: {-descent}
    CenterLine: 0
    SuperscriptOffset: {ascent}
    SubscriptOffset: {round(-descent * 0.4, 4)}
    SubSize: 0.5
    Underline: {round(-descent * 0.4, 4)}
    UnderlineThickness: {round(SIZE * 0.05, 4)}
    strikethrough: {round(cap / 2.5, 4)}
    strikethroughThickness: {round(SIZE * 0.05, 4)}
    TabWidth: {round(space_adv * 10, 4)}
    Padding: {PAD}
    AtlasWidth: {ATLAS_W}
    AtlasHeight: {ATLAS_H}
"""
    src = open(OUT_ASSET, encoding="utf-8", errors="ignore").read()
    head = src.split("  m_fontInfo:")[0]
    tail = "  m_kerningInfo:" + src.split("  m_kerningInfo:", 1)[1]
    out = head + fontinfo + "  m_glyphInfoList:\n" + "".join(
        gline(g) for g in sorted(glyphs, key=lambda g: ord(g["ch"]))) + tail
    open(OUT_ASSET, "w", encoding="utf-8", newline="\n").write(out)
    print("字体资源已写, 字形数:", count)


if __name__ == "__main__":
    main()
