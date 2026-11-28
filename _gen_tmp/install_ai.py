# -*- coding: utf-8 -*-
"""Install AI-generated art:
- masked icons: bg removal -> cover-fit into original alpha silhouette
- backgrounds: resize to original dims
- logos: composite emblem + Chinese title text
Run AFTER gen_queue.py finishes."""
import os, io, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = r"D:/unitystudy/project/小小RPG"
RAW = os.path.join(ROOT, "_gen_tmp", "raw")
BAK = os.path.join(ROOT, "_ui_backup_original")
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

TARGETS = {
    "bg_w00": "Assets/Sprites/bg_w00.png", "bg_w01": "Assets/Sprites/bg_w01.png",
    "bg_w02": "Assets/Sprites/bg_w02.png",
    "bg_w00_menu": "Assets/Resources/world/bg_w00_menu.png",
    "bg_w01_menu": "Assets/Resources/world/bg_w01_menu.png",
    "bg_w02_menu": "Assets/Resources/world/bg_w02_menu.png",
    "Background": "Assets/Sprites/Background.png",
    "attack_ico": "Assets/Sprites/attack_ico.png", "coin_ico": "Assets/Sprites/coin_ico.png",
    "ruby_ico": "Assets/Sprites/ruby_ico.png", "heart_ico": "Assets/Sprites/heart_ico.png",
    "heart_empty": "Assets/Sprites/heart_empty.png", "heart_full": "Assets/Sprites/heart_full.png",
    "lootCoin": "Assets/Sprites/lootCoin.png", "lootCoinsPack01": "Assets/Sprites/lootCoinsPack01.png",
    "lootCoinsPack02": "Assets/Sprites/lootCoinsPack02.png", "lootCoinsPack03": "Assets/Sprites/lootCoinsPack03.png",
    "lootKey": "Assets/Sprites/lootKey.png", "lootKingToken": "Assets/Sprites/lootKingToken.png",
    "lootLife": "Assets/Sprites/lootLife.png",
    "cards_item_boost": "Assets/Sprites/cards_item_boost.png", "cards_item_hero": "Assets/Sprites/cards_item_hero.png",
    "cards_item_long": "Assets/Sprites/cards_item_long.png", "cards_item_medium": "Assets/Sprites/cards_item_medium.png",
    "cards_item_reward": "Assets/Sprites/cards_item_reward.png", "cards_item_short": "Assets/Sprites/cards_item_short.png",
    "UI_ads_ico": "Assets/Sprites/UI_ads_ico.png", "UI_surprise_ico": "Assets/Sprites/UI_surprise_ico.png",
    "UI_reward_questionmark": "Assets/Sprites/UI_reward_questionmark.png",
    "UI_chest_box": "Assets/Sprites/UI_chest_box.png",
    "UI_chest_ico": "Assets/Resources/UI/UI_chest_ico.png", "chestAds": "Assets/Resources/UI/chestAds.png",
    "UI_shop_chest03": "Assets/Resources/UI/UI_shop_chest03.png",
    "ico_skull_border": "Assets/Sprites/ico_skull_border.png",
    "exclamation_mark01": "Assets/Sprites/exclamation_mark01.png",
    "UI_mini_arrow": "Assets/Sprites/UI_mini_arrow.png", "UI_pink_arrow": "Assets/Sprites/UI_pink_arrow.png",
    "upgrade_available": "Assets/Sprites/upgrade_available.png", "Bomb": "Assets/Sprites/Bomb.png",
    "UI_cards_mini": "Assets/Sprites/UI_cards_mini.png", "UI_price_badge": "Assets/Sprites/UI_price_badge.png",
    "UI_round_counter": "Assets/Sprites/UI_round_counter.png", "UI_mission_banner": "Assets/Sprites/UI_mission_banner.png",
    "UI_bubble": "Assets/Sprites/UI_bubble.png",
    "UI_reward_hero00": "Assets/Resources/UI/UI_reward_hero00.png",
    "shopProductRubies5": "Assets/Resources/UI/shopProductRubies5.png",
    "btn_selection": "Assets/Resources/UI/btn_selection.png", "btn_red": "Assets/Resources/UI/btn_red.png",
    "play_button": "Assets/Resources/UI/play_button.png",
    "UI_weaponStatusOverlay": "Assets/Resources/UI/UI_weaponStatusOverlay.png",
    "UI_weaponStatusRepair": "Assets/Resources/UI/UI_weaponStatusRepair.png",
    "UI_weaponStatusClock": "Assets/Resources/UI/UI_weaponStatusClock.png",
    "UI_weaponStatusUpgrade": "Assets/Resources/UI/UI_weaponStatusUpgrade.png",
}
# masked = icons with original alpha silhouette; backgrounds opaque
MASKED = set(TARGETS) - {"bg_w00", "bg_w01", "bg_w02", "bg_w00_menu", "bg_w01_menu", "bg_w02_menu", "Background"}
LOGOS = {"GameLogo": "Assets/Resources/Branding/GameLogo.png", "GameLogoHome": "Assets/Resources/Branding/GameLogoHome.png"}

def backup_path(rel):
    # backup folders mirror Assets subfolders (Resources/X was copied flat as X)
    p1 = os.path.join(BAK, rel.split("Assets/", 1)[1])
    if os.path.exists(p1):
        return p1
    p2 = p1.replace("Resources" + os.sep, "").replace("Resources/", "")
    return p2

def keep_largest_component(alpha):
    """alpha: L-mode image. Keep only the largest opaque connected blob."""
    m = alpha.copy()
    arr = np.asarray(m)
    best_val, best_n = None, -1
    val = 100
    for _ in range(80):
        arr = np.asarray(m)
        ys, xs = np.where(arr == 255)
        if len(xs) == 0:
            break
        seed = (int(xs[0]), int(ys[0]))
        ImageDraw.floodfill(m, seed, val, thresh=0)
        n = int((np.asarray(m) == val).sum())
        if n > best_n:
            best_n, best_val = n, val
        val += 1
    if best_val is None:
        return alpha
    arr = np.asarray(m)
    out = np.where(arr == best_val, 255, 0).astype(np.uint8)
    return Image.fromarray(out, "L")

def remove_bg(im):
    im = im.convert("RGB")
    w, h = im.size
    # strip watermark zone (bottom-right corner) before removal
    im = im.crop((0, 0, int(w * 0.97), int(h * 0.96)))
    w, h = im.size
    # sentinel flood fill from edges
    SENT = (255, 0, 254)
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
                 (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if im.getpixel(seed) != SENT:
            try:
                ImageDraw.floodfill(im, seed, SENT, thresh=55)
            except Exception:
                pass
    a = np.asarray(im).astype(np.int32)
    sent = (np.abs(a[..., 0] - 255) < 14) & (a[..., 1] < 30) & (np.abs(a[..., 2] - 254) < 14)
    alpha = np.where(sent, 0, 255).astype(np.uint8)
    am = Image.fromarray(alpha, "L")
    am = keep_largest_component(am)
    am = am.filter(ImageFilter.GaussianBlur(1.0))
    out = im.copy().convert("RGBA")
    out.putalpha(am)
    return out

def cover_fit(subject, bbox_w, bbox_h):
    sw, sh = subject.size
    scale = max(bbox_w / sw, bbox_h / sh)
    nw, nh = max(1, int(sw * scale + 0.5)), max(1, int(sh * scale + 0.5))
    im = subject.resize((nw, nh), Image.LANCZOS)
    x = (nw - bbox_w) // 2
    y = (nh - bbox_h) // 2
    return im.crop((x, y, x + bbox_w, y + bbox_h))

def install_masked(name, rel):
    orig = Image.open(backup_path(rel)).convert("RGBA")
    subject = remove_bg(Image.open(os.path.join(RAW, name + ".png")))
    oa = np.asarray(orig)[:, :, 3]
    ys, xs = np.where(oa > 8)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    sub = cover_fit(subject, bw, bh)
    canvas = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    canvas.paste(sub, (x0, y0))
    ca = np.asarray(canvas).astype(np.float32)
    oa_f = (oa > 8).astype(np.float32)[..., None]
    out = ca.copy()
    out[..., 3] = ca[..., 3] * oa_f[..., 0]
    # special case: heart_empty must be hollow (outline only)
    if name == "heart_empty":
        from PIL import ImageFilter as _F
        al = Image.fromarray(out[..., 3].astype(np.uint8), "L")
        outer = np.asarray(al.filter(_F.MaxFilter(5))) > 128
        inner = np.asarray(al.filter(_F.MinFilter(7))) > 128
        ring = (outer & ~inner).astype(np.float32)
        out[..., 3] = out[..., 3] * ring
        # recolor ring to gold-ish dark
        for c, v in enumerate((150, 120, 90)):
            out[..., c] = np.where(ring > 0, v, out[..., c])
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(ROOT, rel))
    print("masked", name, rel)

# per-name bottom crop ratio to remove pollinations watermark (bottom band)
CROP_BOTTOM = {"bg_w00": 0.055, "bg_w01": 0.055, "bg_w02": 0.055, "Background": 0.055,
               "bg_w00_menu": 0.16, "bg_w01_menu": 0.10, "bg_w02_menu": 0.055}

def install_plain(name, rel):
    orig = Image.open(backup_path(rel))
    raw = Image.open(os.path.join(RAW, name + ".png")).convert("RGB")
    w, h = raw.size
    cb = CROP_BOTTOM.get(name, 0.055)
    if cb > 0:
        raw = raw.crop((0, 0, w, int(h * (1 - cb))))
    im = raw.resize(orig.size, Image.LANCZOS).convert("RGBA")
    im.save(os.path.join(ROOT, rel))
    print("plain", name, rel)

def draw_title(d, cx, cy, text, px, gold_w, ink_w):
    f = ImageFont.truetype(FONT, px)
    # outer gold, inner ink stroke, cream fill
    for w, col in [(gold_w, (190, 132, 40)), (ink_w, (51, 39, 42))]:
        d.text((cx, cy), text, font=f, fill=(255, 233, 184), anchor="mm",
               stroke_width=w, stroke_fill=col)
    d.text((cx, cy), text, font=f, fill=(255, 233, 184), anchor="mm")

def install_logos():
    # GameLogo 1024x1024 opaque square with title at bottom
    rel = LOGOS["GameLogo"]
    orig = Image.open(backup_path(rel))
    raw = Image.open(os.path.join(RAW, "GameLogo.png")).convert("RGB")
    w, h = raw.size
    raw = raw.crop((0, 0, w, int(h * 0.945)))  # strip watermark band
    raw = raw.resize(orig.size, Image.LANCZOS)
    d = ImageDraw.Draw(raw)
    W, H = orig.size
    # darken lower band for text readability
    band = Image.new("RGBA", (W, int(H * 0.24)), (36, 27, 30, 160))
    raw.paste(Image.alpha_composite(raw.crop((0, H - int(H * 0.24), W, H)).convert("RGBA"), band).convert("RGB"), (0, H - int(H * 0.24)))
    d = ImageDraw.Draw(raw)
    draw_title(d, W // 2, int(H * 0.865), "乐捏攻克难关", int(H * 0.115), 14, 6)
    raw.convert("RGBA").save(os.path.join(ROOT, rel))
    print("logo GameLogo done")

    # GameLogoHome 784x700 transparent, circular emblem + title
    rel = LOGOS["GameLogoHome"]
    orig = Image.open(backup_path(rel))
    W, H = orig.size
    raw = Image.open(os.path.join(RAW, "GameLogoHome.png")).convert("RGB")
    rw, rh = raw.size
    raw = raw.crop((0, 0, int(rw * 0.96), int(rh * 0.95)))  # strip watermark zone
    d_em = min(W, int(H * 0.62))
    emblem = raw.resize((d_em, d_em), Image.LANCZOS)
    mask = Image.new("L", (d_em, d_em), 0)
    ImageDraw.Draw(mask).ellipse([6, 6, d_em - 6, d_em - 6], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ex = (W - d_em) // 2
    canvas.paste(emblem, (ex, int(H * 0.02)), mask)
    d = ImageDraw.Draw(canvas)
    draw_title(d, W // 2, int(H * 0.76), "乐捏攻克难关", int(H * 0.135), 12, 5)
    canvas.save(os.path.join(ROOT, rel))
    print("logo GameLogoHome done")

def main():
    only_logos = "--logos" in sys.argv
    if not only_logos:
        missing = [n for n in TARGETS if not os.path.exists(os.path.join(RAW, n + ".png"))]
        if missing:
            print("MISSING RAW:", missing)
            sys.exit(1)
        for name, rel in TARGETS.items():
            try:
                if name in MASKED:
                    install_masked(name, rel)
                else:
                    install_plain(name, rel)
            except Exception as e:
                print("ERR", name, e)
    install_logos()
    print("INSTALL DONE")

if __name__ == "__main__":
    main()
