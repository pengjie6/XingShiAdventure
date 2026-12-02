# -*- coding: utf-8 -*-
"""丛林闯关奇遇 —— 全量 UI 素材重绘。

分类策略：
  A. 结构件（面板 / 按钮 / 血条 / 标签）→ 完全重绘，外形沿用原 alpha
  B. 主题件（宝箱 / 图标 / 箭头 / 徽章 / 特效）→ 色相族迁移（保形，换丛林配色）
  C. 角色怪物帧 → 由 recolor.py 处理

硬约束：尺寸不变、alpha 不变、亮度接近原图（文字不变也能看清）。
"""
import os, sys, json, re
from PIL import Image, ImageChops, ImageFilter
from jkit import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, "Assets", "Sprites")
RESUI = os.path.join(ROOT, "Assets", "Resources", "UI")
RAW = os.path.join(ROOT, "_jungle", "raw_ui")

USED = json.load(open(os.path.join(ROOT, "_gen_tmp", "used_images.json"), encoding="utf-8"))


def target_lum(path):
    return lum(Image.open(path))


# ---------------------------------------------------------------- 分类
PANELS_LIGHT = {
    "box", "boxWhite", "slice9_popup", "popup_weapons", "popup_weapons_small",
    "UI_weapon_menu_bg", "UI_weapon_bg", "UI_weapon_selected_bg", "UI_chest_box",
    "UI_weapon_empty", "UI_vignette", "UI_vignette_empty", "UI_mission_banner",
    "UI_bubble", "UI_weapon_attk_box", "UI_cards_mini",
    "tab_selected", "roundedBar", "box_header",
    "cards_item_boost", "cards_item_hero", "cards_item_long", "cards_item_medium",
    "cards_item_reward", "cards_item_short",
}
PANELS_DARK = {"header_footer"}
BUTTONS = {
    "btn_blue_large": "leaf", "btn_buy": "amber", "btn_buy_large": "amber",
    "btn_disabled": "stone", "btn_upgrade": "leaf",
}
# 血条框内含图标/宝石，一律走配色迁移保结构
BARS = {}

# HUD 件（深蓝底 + 琥珀边 + 红心）：只把蓝/琥珀搬到丛林绿，红色语义保留
HUD = {
    "UI_lifebar", "UI_lifebar_monster", "KT_bar_box", "KT_bar_bg", "KT_bar_fill",
    "UI_btn_heroes", "UI_btn_shop", "UI_btn_weapons", "btn_close", "notification",
    "play_button",
}
HUD_ANCHORS = [(0, 6), (30, 104), (60, 108), (120, 112), (170, 110), (200, 110),
               (240, 118), (300, 340), (330, 2)]
# 纯白/纯灰的 tint 贴图，绝不能改（运行时会被 Image.color 染色）
SKIP = {
    "whiteSquare", "whiteSquareTransparent", "Background", "InputFieldBackground",
    "shadow", "shadow_gradiant", "shadow_gradiant_bottom", "shadow_highlight",
    "rays", "target", "SpiderAttack", "iPhoneX_screenLayout_inverted_portrait", "square_round",
    "bg_w00", "bg_w01", "bg_w02", "bg_w00_menu", "bg_w01_menu", "bg_w02_menu",
    "France", "United-Kingdom",
}


# 语义色必须保留（心=红、宝石=玫红、金币/钥匙=金），避免语义丢失
KEEP_HUE = {
    "heart_full", "heart_empty", "heart_ico", "lootLife",
    "ruby_ico", "lootRuby", "shopProductRubies5", "coin_ico", "lootCoin",
    "key_chest_big", "key_chest_big_overlay", "lootKey", "lootKingToken",
    "lootCoinsPack01", "lootCoinsPack02", "lootCoinsPack03",
}


def classify(name):
    n = name[:-4]
    if n in SKIP:
        return "skip"
    if n in PANELS_LIGHT:
        return "panel_light"
    if n in PANELS_DARK:
        return "panel_dark"
    if n in BUTTONS:
        return "button"
    if n in ("KT_bar_box", "KT_bar_bg"):
        return "barplate"
    if n in HUD:
        return "hud"
    if n in BARS:
        return "bar"
    return "recolor"


def radius_for(size, base=14):
    return max(3, min(base, min(size) // 3))


# ---------------------------------------------------------------- 重绘
def rebuild_panel(path, light):
    orig = Image.open(path).convert("RGBA")
    size = orig.size
    r = radius_for(size, 14 if light else 12)
    new = panel(size, radius=r, light=light)
    new = apply_alpha(new, orig)
    new = match_lum(new, lum(orig), tol=0.03)
    return new


def rebuild_button(path, kind):
    orig = Image.open(path).convert("RGBA")
    size = orig.size
    r = radius_for(size, max(4, min(size) // 4))
    new = button(size, radius=r, kind=kind)
    new = apply_alpha(new, orig)
    new = match_lum(new, lum(orig), tol=0.04)
    return new


def rebuild_bar(path, mode):
    orig = Image.open(path).convert("RGBA")
    size = orig.size
    r = radius_for(size, min(size) // 2)
    if mode == "hero":
        new = bar_fill(size, (172, 216, 92, 255), (86, 152, 52, 255), r)
    elif mode == "monster":
        new = bar_fill(size, (238, 152, 76, 255), (176, 62, 40, 255), r)
    elif mode == "fill":
        new = bar_fill(size, (180, 220, 104, 255), (92, 158, 56, 255), r)
    elif mode == "soft":
        new = bar_fill(size, (128, 168, 112, 255), (58, 96, 58, 255), r, stripes=False)
    else:
        new = bar_trough(size, r)
    new = apply_alpha(new, orig)
    new = match_lum(new, lum(orig), tol=0.05)
    return new


FAMILY = {
    # 家族：不同资产用不同锚点，保证怪物之间仍有差异
    "chest": [(0, 30), (30, 40), (60, 56), (120, 100), (170, 84), (200, 100), (230, 112), (300, 330), (330, 16)],
    "icon": JUNGLE_ANCHORS,
}

# 2D 主角（原：深蓝斗篷 + 青绿背心 + 琥珀腰带）→ 丛林探险家
# 斗篷/兜帽 → 苔绿；背心 → 琥珀；腰带 → 蜜黄；肤色/发色保持自然
HERO_ANCHORS = [
    (0, 34), (20, 30), (35, 42), (60, 66), (120, 114),
    (170, 40), (200, 108), (232, 122), (266, 104), (300, 324), (330, 10),
]
MONSTER_FAMILIES = {
    "skeleton": [(0, 40), (60, 52), (120, 96), (200, 92), (230, 104), (300, 330), (330, 14)],
    "ghost": [(0, 36), (60, 64), (170, 96), (200, 112), (240, 128), (330, 10)],
    "snake": [(0, 30), (60, 58), (120, 104), (170, 92), (210, 112), (330, 12)],
    "dragon": [(0, 18), (40, 74), (60, 102), (90, 118), (140, 128), (200, 108), (240, 120), (330, 350)],
    "frog": [(0, 30), (40, 42), (60, 66), (110, 96), (170, 130), (210, 110), (330, 12)],
    "strawberry": [(0, 18), (40, 40), (60, 70), (120, 104), (200, 108), (330, 12)],
    "mushroom": [(0, 26), (40, 46), (60, 72), (120, 106), (200, 96), (240, 112), (330, 8)],
    "spider": [(0, 10), (60, 50), (120, 96), (200, 104), (260, 110), (330, 350)],
}


def pick_family(name):
    base = name.lower()
    for k, v in MONSTER_FAMILIES.items():
        if base.startswith(k):
            return v, 1.05
    if base.startswith("notification"):
        return [(0, 40), (60, 70), (200, 104), (330, 12)], 1.25
    if base.startswith("hero00"):
        return HERO_ANCHORS, 1.06
    if "chest" in base or "loot" in base or base.startswith("coin") or "ruby" in base:
        return FAMILY["chest"], 1.0
    return FAMILY["icon"], 1.02


def rebuild_recolor(path, anchors=None, sat=1.0, vg=1.0, sat_add=0.0):
    orig = Image.open(path).convert("RGBA")
    new = remap_hue(orig, anchors or JUNGLE_ANCHORS, sat_mul=sat, val_gamma=vg, sat_add=sat_add)
    new = match_lum(new, lum(orig), tol=0.05)
    return new


def main(only=None, dry=False):
    rows = []
    for relpath in sorted(USED):
        if not (relpath.startswith("Assets/Sprites/")
                or relpath.startswith("Assets/Resources/UI/")
                or relpath.startswith("Assets/Resources/weapons/")
                or relpath.startswith("Assets/Resources/heroes/")
                or relpath.startswith("Assets/Resources/monsters/")):
            continue
        name = os.path.basename(relpath)
        p = os.path.join(ROOT, relpath.replace("/", os.sep))
        if not os.path.exists(p):
            continue
        kind = classify(name)
        if only and kind not in only:
            continue
        if kind == "skip":
            continue
        if dry:
            rows.append((kind, name))
            continue
        if kind == "panel_light":
            new = rebuild_panel(p, True)
        elif kind == "panel_dark":
            new = rebuild_panel(p, False)
        elif kind == "button":
            new = rebuild_button(p, BUTTONS[name[:-4]])
        elif kind == "bar":
            new = rebuild_bar(p, BARS[name[:-4]])
        elif kind == "barplate":
            new = duotone(Image.open(p), (26, 66, 46, 255), (234, 245, 216, 255), gamma=0.95)
        elif kind == "hud":
            new = rebuild_recolor(p, HUD_ANCHORS, sat=1.10)
        else:
            anc, sat = pick_family(name)
            new = rebuild_recolor(p, anc, sat=sat)
            if name[:-4] in KEEP_HUE:
                new = Image.blend(Image.open(p).convert("RGBA"), new, 0.22)
        assert new.size == Image.open(p).size, f"尺寸变化 {p}"
        os.makedirs(RAW, exist_ok=True)
        Image.open(p).save(os.path.join(RAW, "old_" + name))
        new.save(p, optimize=True)
        rows.append((kind, name))
    for k, n in rows:
        print(f"{k:14s} {n}")
    print("total", len(rows))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--dry" in args:
        main(dry=True)
    else:
        only = set(a for a in args if not a.startswith("-")) or None
        main(only=only)
