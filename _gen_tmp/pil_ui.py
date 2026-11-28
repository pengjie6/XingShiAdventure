# -*- coding: utf-8 -*-
"""PIL structural UI generator — guochao crimson-gold theme.
Keeps original alpha silhouettes so Unity slicing/sprites never break."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"D:/unitystudy/project/小小RPG"

# palette
RED      = (200, 55, 45)
RED_D    = (156, 38, 32)
RED_L    = (228, 88, 70)
GOLD     = (242, 180, 65)
GOLD_L   = (255, 215, 102)
GOLD_D   = (190, 132, 40)
CREAM    = (255, 243, 220)
PAPER    = (255, 239, 210)
PAPER_D  = (246, 226, 194)
INK      = (51, 39, 42)
INK_D    = (36, 27, 30)
TEAL     = (46, 139, 127)
WHITE    = (255, 255, 255)

def load(path):
    return Image.open(os.path.join(ROOT, path)).convert("RGBA")

def save(img, path):
    img.save(os.path.join(ROOT, path))

def arr(img):
    return np.asarray(img).astype(np.float32)

def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def vgrad(w, h, top, bottom):
    t = np.linspace(0, 1, h).reshape(h, 1, 1)
    top = np.array(top, np.float32).reshape(1, 3)
    bottom = np.array(bottom, np.float32).reshape(1, 3)
    g = top * (1 - t) + bottom * t
    a = np.zeros((h, w, 3), np.float32) + g
    return a

def hgrad(w, h, left, right):
    t = np.linspace(0, 1, w).reshape(1, w, 1)
    left = np.array(left, np.float32).reshape(1, 3)
    right = np.array(right, np.float32).reshape(1, 3)
    g = left * (1 - t) + right * t
    return np.zeros((h, w, 3), np.float32) + g

def alpha_of(img):
    return np.asarray(img)[:, :, 3].astype(np.uint8)

def erode(a, r):
    im = Image.fromarray(a, "L").filter(ImageFilter.MinFilter(r * 2 + 1))
    return np.asarray(im)

def dilate(a, r):
    im = Image.fromarray(a, "L").filter(ImageFilter.MaxFilter(r * 2 + 1))
    return np.asarray(im)

def alpha_bbox(a, thr=8):
    ys, xs = np.where(a > thr)
    if len(xs) == 0:
        return 0, 0, a.shape[1], a.shape[0]
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def canvas_from(img, art_rgb, alpha=None):
    """art_rgb: h,w,3 float array; combine with (given or original) alpha."""
    a = alpha if alpha is not None else alpha_of(img)
    h, w = a.shape
    out = np.zeros((h, w, 4), np.float32)
    out[:, :, :3] = art_rgb[:h, :w]
    out[:, :, 3] = a
    return to_img(out)

# ---------------------------------------------------------------- recipes

def make_button(img, top=RED_L, bottom=RED_D, edge=GOLD_D, edge_w=3, highlight=True):
    a = alpha_of(img)
    h, w = a.shape
    art = vgrad(w, h, top, bottom)
    if highlight:
        x0, y0, x1, y1 = alpha_bbox(a)
        band_h = max(4, int((y1 - y0) * 0.34))
        hl = vgrad(w, h, (255, 255, 255), (255, 255, 255))
        fade = np.ones((h, 1), np.float32)
        yy = np.arange(h, dtype=np.float32)
        # highlight fades from top edge of shape
        fade = np.clip(1.0 - np.abs(yy - (y0 + band_h * 0.5)) / max(1.0, band_h), 0, 1).reshape(h, 1)
        inner = erode(a, edge_w + 1)
        m = (inner > 128).astype(np.float32) * fade
        art = art * (1 - m[:, :, None] * 0.55) + hl * m[:, :, None] * 0.55
    if edge_w > 0:
        e = (a > 128).astype(np.float32) - (erode(a, edge_w) > 128).astype(np.float32)
        e = np.clip(e, 0, 1)
        ec = np.array(edge, np.float32).reshape(1, 1, 3)
        art = art * (1 - e[:, :, None]) + ec * e[:, :, None]
    return canvas_from(img, art)

def make_panel(img, top=PAPER, bottom=PAPER_D, border=RED, border_w=4, gold_line=True, noise=True):
    a = alpha_of(img)
    h, w = a.shape
    art = vgrad(w, h, top, bottom)
    if noise:
        rng = np.random.default_rng(7)
        n = rng.normal(0, 4.0, (h, w, 1))
        art = np.clip(art + n, 0, 255)
    if border_w > 0:
        e = (a > 128).astype(np.float32) - (erode(a, border_w) > 128).astype(np.float32)
        e = np.clip(e, 0, 1)
        bc = np.array(border, np.float32).reshape(1, 1, 3)
        art = art * (1 - e[:, :, None]) + bc * e[:, :, None]
        if gold_line:
            e2 = (erode(a, border_w) > 128).astype(np.float32) - (erode(a, border_w + 2) > 128).astype(np.float32)
            e2 = np.clip(e2, 0, 1)
            gc = np.array(GOLD, np.float32).reshape(1, 1, 3)
            art = art * (1 - e2[:, :, None]) + gc * e2[:, :, None]
    return canvas_from(img, art)

def make_track(img, top=INK, bottom=INK_D, edge=GOLD_D, edge_w=2):
    return make_button(img, top=top, bottom=bottom, edge=edge, edge_w=edge_w, highlight=False)

def make_fill(img):
    a = alpha_of(img)
    h, w = a.shape
    art = hgrad(w, h, RED, GOLD)
    x0, y0, x1, y1 = alpha_bbox(a)
    hl = np.ones((h, 1), np.float32)
    yy = np.arange(h, dtype=np.float32)
    band = max(3, int((y1 - y0) * 0.35))
    fade = np.clip(1.0 - np.abs(yy - (y0 + band * 0.5)) / max(1.0, band), 0, 1).reshape(h, 1)
    inner = erode(a, 2)
    m = (inner > 128).astype(np.float32) * fade
    art = art * (1 - m[:, :, None] * 0.5) + np.array(GOLD_L, np.float32).reshape(1, 1, 3) * m[:, :, None] * 0.5
    return canvas_from(img, art)

def make_frame(img, top=GOLD_L, bottom=GOLD_D, border=RED_D, border_w=3):
    return make_panel(img, top=top, bottom=bottom, border=border, border_w=border_w, gold_line=False)

def make_flat(img, color):
    a = alpha_of(img)
    h, w = a.shape
    art = np.zeros((h, w, 3), np.float32) + np.array(color, np.float32).reshape(1, 1, 3)
    return canvas_from(img, art)

def make_vignette(img, strength=1.0):
    a = alpha_of(img)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w * 0.5, h * 0.5
    d = np.sqrt(((xx - cx) / (w * 0.56)) ** 2 + ((yy - cy) / (h * 0.42)) ** 2)
    d = np.clip(d / d.max(), 0, 1)
    art = np.array(INK_D, np.float32).reshape(1, 1, 3) * np.ones((h, w, 1))
    return canvas_from(img, art)  # keep original alpha gradient shape, ink color

def make_overlay(img, direction="top"):
    a = alpha_of(img)
    h, w = a.shape
    t = np.linspace(0, 1, h).reshape(h, 1)
    if direction == "top":
        t = 1 - t
    alpha = t * a / 255.0 * 255.0
    art = np.zeros((h, w, 3), np.float32) + np.array(INK_D, np.float32).reshape(1, 1, 3)
    out = np.zeros((h, w, 4), np.float32)
    out[:, :, :3] = art
    out[:, :, 3] = alpha
    return to_img(out)

def make_gold_flat(img):
    return make_flat(img, GOLD)

# ---------------------------------------------------------------- glyph icons

def draw_glyph(name, size_wh):
    """redraw settings glyphs, cream colored, transparent bg"""
    w, h = size_wh
    S = 4  # supersample
    W, H = w * S, h * S
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    C = 255
    lw = max(3 * S, W // 9)
    cx, cy = W // 2, H // 2
    if "music" in name:
        # note: two circles + beam
        r = W // 8
        y1 = H - H // 5
        y2 = H // 5 + H // 8
        d.ellipse([cx - W // 3 - r, y1 - r, cx - W // 3 + r, y1 + r], fill=C)
        d.ellipse([cx + W // 5 - r, y2 - r, cx + W // 5 + r, y2 + r], fill=C)
        d.polygon([(cx - W // 3, y1), (cx - W // 3, y1 - H // 3), (cx + W // 5, y2), (cx + W // 5, y2 + H // 6)], fill=C)
    elif "sound" in name:
        # speaker + arcs
        d.polygon([(cx - W // 3, cy - H // 8), (cx - W // 12, cy - H // 8), (cx + W // 8, cy - H // 3),
                   (cx + W // 8, cy + H // 3), (cx - W // 12, cy + H // 8), (cx - W // 3, cy + H // 8)], fill=C)
        if "off" in name:
            d.line([(cx + W // 4, cy - H // 4), (cx + W // 3.2, cy + H // 4)], fill=C, width=lw)
        else:
            for i, rr in enumerate([W // 4, W // 2.6]):
                d.arc([cx + W // 10, cy - rr, cx + W // 10 + rr * 2, cy + rr], start=-55, end=55, fill=C, width=lw)
    elif "battery" in name:
        bw, bh = W * 0.62, H * 0.42
        x0, y0 = cx - bw / 2, cy - bh / 2
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=6 * S, outline=C, width=lw)
        ix1 = min(x0 + bw * 0.55, x0 + bw - lw)
        iy1 = max(y0 + bh - lw, y0 + lw + 1)
        if ix1 > x0 + lw and iy1 > y0 + lw:
            d.rounded_rectangle([x0 + lw, y0 + lw, ix1, iy1], radius=3 * S, fill=C)
        d.rectangle([x0 + bw, cy - H * 0.08, x0 + bw + W * 0.06, cy + H * 0.08], fill=C)
        # lightning notch
        d.polygon([(cx - W * 0.02, y0 + bh * 0.55), (cx + W * 0.1, y0 + bh * 0.2), (cx + W * 0.04, y0 + bh * 0.5), (cx + W * 0.12, y0 + bh * 0.28)], fill=0)
    elif "twitter" in name:
        # lantern (replacing twitter bird)
        d.rounded_rectangle([cx - W * 0.22, cy - H * 0.30, cx + W * 0.22, cy + H * 0.30], radius=8 * S, outline=C, width=lw)
        d.line([(cx, cy - H * 0.30), (cx, cy - H * 0.42)], fill=C, width=lw)
        d.line([(cx - W * 0.12, cy - H * 0.42), (cx + W * 0.12, cy - H * 0.42)], fill=C, width=lw)
        d.ellipse([cx - W * 0.10, cy - H * 0.16, cx + W * 0.10, cy + H * 0.10], fill=C)
    im = im.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    white = Image.new("RGBA", (w, h), CREAM + (255,))
    out.paste(white, (0, 0), im)
    return out

# ---------------------------------------------------------------- main

def main():
    S = "Assets/Sprites/"
    RUI = "Assets/Resources/UI/"
    W = "Assets/Resources/world/"

    buttons_red = ["btn_blue_large", "btn_buy", "btn_buy_large", "btn_options", "btn_pause", "btn_upgrade"]
    for n in buttons_red:
        save(make_button(load(S + n + ".png")), S + n + ".png")
        print("button", n)

    save(make_button(load(S + "btn_disabled.png"), top=(150, 140, 130), bottom=(105, 95, 88), edge=GOLD_D, highlight=False), S + "btn_disabled.png")
    save(make_button(load(S + "tab_selected.png"), top=GOLD_L, bottom=GOLD_D, edge=RED_D, edge_w=2), S + "tab_selected.png")
    save(make_button(load(S + "header_footer.png"), top=INK, bottom=INK_D, edge=GOLD_D, edge_w=2, highlight=False), S + "header_footer.png")

    panels = ["popup_slice9", "slice9_popup", "popup_weapons", "popup_weapons_small",
              "UI_weapon_menu_bg", "InputFieldBackground", "notification", "box", "square_round"]
    for n in panels:
        save(make_panel(load(S + n + ".png")), S + n + ".png")
        print("panel", n)

    save(make_panel(load(S + "box_header.png"), top=RED_L, bottom=RED_D, border=GOLD_D, border_w=3, gold_line=True), S + "box_header.png")
    for n in ["UI_weapon_bg", "UI_weapon_attk_box"]:
        save(make_panel(load(S + n + ".png"), top=(255, 250, 238), bottom=PAPER_D, border=RED, border_w=3), S + n + ".png")
    save(make_panel(load(S + "UI_weapon_empty.png"), top=(240, 232, 214), bottom=(226, 214, 190), border=(170, 150, 120), border_w=3), S + "UI_weapon_empty.png")
    save(make_panel(load(S + "UI_weapon_selected_bg.png"), top=GOLD_L, bottom=GOLD, border=RED_D, border_w=3, gold_line=False), S + "UI_weapon_selected_bg.png")

    save(make_track(load(S + "KT_bar_bg.png")), S + "KT_bar_bg.png")
    save(make_fill(load(S + "KT_bar_fill.png")), S + "KT_bar_fill.png")
    save(make_frame(load(S + "KT_bar_box.png")), S + "KT_bar_box.png")
    save(make_panel(load(S + "UI_lifebar.png"), top=(255, 250, 238), bottom=PAPER_D, border=RED, border_w=3), S + "UI_lifebar.png")
    save(make_track(load(S + "UI_lifebar_monster.png"), top=(60, 46, 40), bottom=(40, 30, 28), edge=GOLD_D, edge_w=2), S + "UI_lifebar_monster.png")
    save(make_flat(load(S + "roundedBar.png"), PAPER), S + "roundedBar.png")
    save(make_flat(load(S + "boxWhite.png"), (255, 248, 232)), S + "boxWhite.png")

    save(make_vignette(load(S + "UI_vignette.png")), S + "UI_vignette.png")
    save(make_vignette(load(S + "UI_vignette_empty.png")), S + "UI_vignette_empty.png")
    save(make_overlay(load(S + "bg_w00_overlayTop.png"), "top"), S + "bg_w00_overlayTop.png")
    save(make_overlay(load(S + "bg_w00_overlayBottom.png"), "bottom"), S + "bg_w00_overlayBottom.png")
    save(make_overlay(load(S + "bg_w01_overlayTop.png"), "top"), S + "bg_w01_overlayTop.png")
    save(make_overlay(load(S + "bg_w02_overlayTop.png"), "top"), S + "bg_w02_overlayTop.png")
    save(make_overlay(load(S + "bg_w02_overlayBottom.png"), "bottom"), S + "bg_w02_overlayBottom.png")

    save(make_gold_flat(load(S + "target_triangle.png")), S + "target_triangle.png")

    for n in ["btn_icon_battery", "btn_icon_music", "btn_icon_music_off", "btn_icon_sound", "btn_icon_sound_off", "btn_icon_twitter"]:
        img = load(S + n + ".png")
        save(draw_glyph(n, img.size), S + n + ".png")
        print("glyph", n)

    print("PIL structural UI done")

if __name__ == "__main__":
    main()
