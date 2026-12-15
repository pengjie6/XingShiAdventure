# -*- coding: utf-8 -*-
"""御风主题：红钻 -> 青玉蓝（确定性色相变换）
只处理红色系像素（保留白色高光/深色描边的明度与饱和结构）。
1) InlineSpriteAtlas_3.png（红钻源图，59x59）
2) InlineSpriteAtlas.png（图集 300x300）中红钻矩形区域 (209,1)-(271,63)
不改 GUID、不改尺寸。
"""
import colorsys
from PIL import Image

TARGET_HUE = 200.0 / 360.0  # 与 ruby_ico 青蓝色 (88,198,254) 同色系


def is_red_pixel(r, g, b):
    """红色系判定：饱和度足够且色相落在红色区间"""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if s < 0.18:
        return False  # 白高光、灰描边不动
    return h < 0.09 or h > 0.92


def shift_pixel(r, g, b, a):
    if a == 0 or not is_red_pixel(r, g, b):
        return (r, g, b, a)
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h = TARGET_HUE
    nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
    return (int(nr * 255 + 0.5), int(ng * 255 + 0.5), int(nb * 255 + 0.5), a)


def process(path, rect=None):
    im = Image.open(path).convert("RGBA")
    px = im.load()
    w, h = im.size
    x0, y0, x1, y1 = rect if rect else (0, 0, w, h)
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            nr, ng, nb, na = shift_pixel(r, g, b, a)
            if (nr, ng, nb, na) != (r, g, b, a):
                px[x, y] = (nr, ng, nb, na)
                n += 1
    im.save(path)
    print(path, "shifted px:", n)


# 1) 源精灵整图
process("Assets/Resources/sprite assets/InlineSpriteAtlas_3.png")
# 2) 主图集只动红钻矩形区域（其余精灵：K徽章/红心/金币/视频/钥匙 不碰）
process("Assets/Resources/sprite assets/InlineSpriteAtlas.png", rect=(209, 1, 271, 63))
print("done")
