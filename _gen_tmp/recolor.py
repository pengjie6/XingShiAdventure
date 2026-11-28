# -*- coding: utf-8 -*-
"""Recolor character / FX / weapon sprite families (hue-shift per family).
Keeps every animation frame consistent while making the whole game look new."""
import os
import numpy as np
from PIL import Image

ROOT = r"D:/unitystudy/project/小小RPG"
SP = os.path.join(ROOT, "Assets", "Sprites")
RW = os.path.join(ROOT, "Assets", "Resources", "weapons")

def rgb_to_hsv_arr(a):
    # a: float 0..1, h in 0..360
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.max(a[..., :3], axis=-1)
    mn = np.min(a[..., :3], axis=-1)
    df = mx - mn
    h = np.zeros_like(mx)
    m = df > 1e-6
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & (mx == b) & ~rm
    h[rm] = (60 * ((g - b) / df) % 360)[rm]
    h[gm] = (60 * ((b - r) / df) + 120)[gm]
    h[bm] = (60 * ((r - g) / df) + 240)[bm]
    s = np.where(mx > 1e-6, df / np.maximum(mx, 1e-6), 0)
    return h, s, mx

def hsv_to_rgb_arr(h, s, v):
    h = h % 360
    c = v * s
    x = c * (1 - np.abs((h / 60) % 2 - 1))
    m = v - c
    z = np.zeros_like(h)
    conds = [(h < 60), (h < 120), (h < 180), (h < 240), (h < 300), (h >= 300)]
    rgb = np.zeros(h.shape + (3,))
    picks = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    done = np.zeros(h.shape, bool)
    for cond, p in zip(conds, picks):
        mm = cond & ~done
        for i in range(3):
            rgb[..., i][mm] = p[i][mm]
        done |= mm
    return (rgb + m[..., None])

def process(path, ranges, sat_mul=1.0, val_mul=1.0, force_hue=None):
    img = Image.open(path).convert("RGBA")
    a = np.asarray(img).astype(np.float32) / 255.0
    rgb, alpha = a[..., :3], a[..., 3]
    h, s, v = rgb_to_hsv_arr(a)
    if force_hue is not None:
        h = np.full_like(h, force_hue)
        s = np.clip(s * sat_mul, 0, 1)
        v = np.clip(v * val_mul, 0, 1)
    else:
        for (lo, hi, sh) in ranges:
            if lo <= hi:
                m = (h >= lo) & (h <= hi)
            else:
                m = (h >= lo) | (h <= hi)
            h[m] = (h[m] + sh) % 360
        s = np.clip(s * sat_mul, 0, 1)
        v = np.clip(v * val_mul, 0, 1)
    out = hsv_to_rgb_arr(h, s, v)
    res = np.concatenate([np.clip(out * 255, 0, 255), alpha[..., None] * 255], axis=-1).astype(np.uint8)
    Image.fromarray(res, "RGBA").save(path)

def files(prefixes, folder=SP, suffixes=None):
    out = []
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".png"):
            continue
        for p in prefixes:
            if f.startswith(p):
                out.append(os.path.join(folder, f))
                break
    return out

JOBS = [
    # hero + knights + npc : blue/purple -> crimson red
    (files(["hero00_", "knight0", "knight1", "trompettiste"]), [(190, 290, 150), (300, 340, 60)], 1.08, 1.0),
    # chests : brown wood -> crimson lacquer, keep gold
    (files(["chest_", "chest_locked", "unlock_chest_anim"]), [(8, 42, -30)], 1.15, 0.96),
    # monsters, one distinct scheme each
    (files(["acorn_"]), [(10, 48, 155)], 1.1, 1.0),          # brown -> teal
    (files(["dragon_"]), [(65, 165, -85)], 1.15, 1.0),        # green -> crimson
    (files(["eye_"]), [(320, 360, -85), (0, 25, -85)], 1.1, 1.0),  # pink -> indigo
    (files(["fishman_"]), [(65, 165, 140)], 1.1, 1.0),        # green -> blue
    (files(["frog_"]), [(65, 165, 200)], 1.1, 1.0),           # green -> purple
    (files(["ghost_"]), [(190, 255, -45)], 1.1, 1.02),        # blue -> jade
    (files(["leech_"]), [(10, 48, 215)], 1.1, 1.0),           # brown -> blue
    (files(["mushroom_"]), [(330, 360, 70), (0, 15, 70)], 1.1, 1.0),   # red cap -> gold
    (files(["toxic_mushroom"]), [(255, 325, 95)], 1.12, 1.0), # purple -> crimson
    (files(["salamander", "salamanderAttackFX"]), [(8, 55, 145)], 1.1, 1.0),  # orange -> jade
    (files(["skeleton_"]), [(0, 360, 35)], 0.55, 1.06),       # bone -> warm gold tint
    (files(["snake_"]), [(65, 165, 140)], 1.12, 1.0),         # green -> blue
    (files(["spider", "SpiderAttack"]), [(330, 360, 55), (0, 30, 55)], 1.15, 1.0),  # red marks -> gold
    (files(["strawberry"]), [(325, 360, 75), (0, 20, 75)], 1.1, 1.02),  # red -> gold
    (files(["woodlog_"]), [(10, 50, 195)], 1.0, 1.0),         # brown -> slate blue
    (files(["petrified", "petrifying_spell"]), [(0, 360, 130)], 1.5, 1.0),  # gray -> jade tint
    # FX
    (files(["explosion", "impact0", "flame0", "critical_hit", "w_arrow_hit"]), [(15, 55, -25)], 1.12, 1.02),
    (files(["heal_fx"]), [(65, 175, -30)], 1.1, 1.0),          # green -> gold-green
    (files(["splash", "underwater"]), [(175, 245, -30)], 1.1, 1.0),  # blue -> teal
    (files(["toxic_gaz"]), [(55, 165, 210)], 1.15, 1.0),       # green -> purple
    (files(["critical_anim", "miss_anim", "weak_anim", "rays", "sparkling"]), [(0, 360, 0)], 0.9, 1.05),
]

# weapons: force uniform new hue per family (metal + wood all re-tinted)
WEAPON_HUES = {
    "weapon01": 350, "weapon02": 165, "weapon03": 45, "weapon04": 215,
    "weapon04bomb": 10, "weapon05": 280, "weapon06": 120, "weapon07": 200,
    "weapon08": 330, "weapon09": 30,
}

def weapon_files():
    out = []
    for fam, hue in WEAPON_HUES.items():
        d = os.path.join(RW, fam)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".png"):
                out.append((os.path.join(d, f), hue))
    return out

def main():
    n = 0
    for paths, ranges, sm, vm in JOBS:
        for p in paths:
            process(p, ranges, sm, vm)
            n += 1
        print("family done", len(paths), "files", ranges)
    for p, hue in weapon_files():
        process(p, [], sat_mul=1.25, val_mul=0.95, force_hue=hue)
        n += 1
    print("weapons done")
    # combat target markers: red -> gold
    for nme in ["target.png", "target_weak.png", "target_critical.png"]:
        p = os.path.join(SP, nme)
        if os.path.exists(p):
            process(p, [(330, 360, 75), (0, 20, 75)], 1.1, 1.0)
            n += 1
    # inline sprite atlas: blue K icon -> red
    p = os.path.join(ROOT, "Assets", "Resources", "sprite assets", "InlineSpriteAtlas.png")
    process(p, [(195, 255, 150)], 1.15, 1.0)
    n += 1
    print("TOTAL recolored:", n)

if __name__ == "__main__":
    main()
