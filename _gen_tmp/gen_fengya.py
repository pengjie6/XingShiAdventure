# -*- coding: utf-8 -*-
"""风崖追逐云影 — free AI image generation (Pollinations primary, a0.dev fallback).
黛青云崖 + 翻涌云海 + 仙雾留白 + 追影御风风. Zero text/signboard/watermark.
Pollinations output: crop bottom ~5% watermark band.
"""
import os, sys, io, time, hashlib, urllib.request, urllib.parse, ssl
from PIL import Image

ROOT = r"D:/unitystudy/project/小小RPG"
RAW = os.path.join(ROOT, "_gen_tmp", "raw_fengya")
os.makedirs(RAW, exist_ok=True)

STYLE = (
    "xianxia fantasy cloud-cliff adventure game asset, deep dai-qing teal-blue "
    "cliffs and broken precipices floating above a rolling sea of clouds, "
    "suspended wooden plank walkways and sky bridges in swirling mist, "
    "ethereal white cloud negative space, drifting cloud shadows and wind trails, "
    "jade-teal and deep indigo palette with silver-white mist highlights, "
    "stylized clean flat cartoon illustration, crisp outlines, high quality, "
    "absolutely no text no letters no words no signboard no plaque no Chinese writing no watermark"
)

JOBS = {}

def add(name, path, desc, masked=False, aspect="1:1"):
    JOBS[name] = (path, desc + ", " + STYLE, masked, aspect)

# ---- backgrounds (full replace; generated tall then fitted to original 924x1298) ----
add("bg_w00", "Assets/Sprites/bg_w00.png",
    "side-scrolling cloud-cliff battlefield, broken teal cliffs above a rolling sea of clouds, suspended plank sky bridge, drifting cloud shadows and wind trails, layered distant misty peaks", False, "9:16")
add("bg_w01", "Assets/Sprites/bg_w01.png",
    "misty floating cliff cavern of dark teal rock, glowing jade crystals, suspended wooden walkway winding into white cloud mist, ethereal light shafts", False, "9:16")
add("bg_w02", "Assets/Sprites/bg_w02.png",
    "high-altitude rolling sea of clouds with floating teal cliff islands, sky bridges, drifting cloud shadows, jade wind ribbons, vast white mist negative space", False, "9:16")
add("bg_w00_menu", "Assets/Resources/world/bg_w00_menu.png",
    "beautiful menu background, cloud-topped teal cliff village with suspended plank walkways and wind ribbons, rolling cloud sea, deep dai-qing sky", False, "9:16")
add("bg_w01_menu", "Assets/Resources/world/bg_w01_menu.png",
    "menu background, ancient teal cliff gate floating in cloud sea, glowing jade lanterns, suspended sky bridge, ethereal mist, cool deep tones", False, "9:16")
add("bg_w02_menu", "Assets/Resources/world/bg_w02_menu.png",
    "menu background, floating teal precipice islands above a vast cloud sea, drifting shadows, jade wind ribbons, mysterious deep indigo atmosphere", False, "9:16")
add("Background", "Assets/Sprites/Background.png",
    "vertical portrait main menu background, majestic dark teal cloud cliff rising above rolling clouds, floating sky bridge, wind trails, deep dai-qing to silver mist gradient sky", False, "9:16")

# ---- logos (no text; text composited later with PIL) ----
add("GameLogo", "Assets/Resources/Branding/GameLogo.png",
    "round ornate game emblem badge, a deep teal floating cloud cliff above a rolling cloud sea, a jade wind trail and drifting shadow silhouette, silver-white cloud pattern border, circular crest", False, "1:1")
add("GameLogoHome", "Assets/Resources/Branding/GameLogoHome.png",
    "round ornate game emblem badge, a teal cloud cliff wrapped in wind trails above white mist, jade circular border, transparent-safe dark background", False, "1:1")

# ---- hero portrait (reference only; final frames drawn by draw_hero_fengya.py) ----
add("hero_portrait", "_jungle/_hero_fengya_raw.png",
    "cute small xianxia cloud-shadow adventurer character, deep dai-qing teal hooded cloak with misty white trim, flowing jade wind ribbons, cloud-shadow feather crest, determined brave expression, full body standing, thin clean outline, isolated on plain light grey background, single character", False, "3:4")

CTX = ssl.create_default_context()
UA = {"User-Agent": "Mozilla/5.0"}
SEED = lambda n: int(hashlib.md5(n.encode()).hexdigest()[:6], 16) % 999983

def _valid(data):
    return len(data) > 2000 and (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:2] == b"\xff\xd8" or data[:4] == b"RIFF")

def _crop_watermark(im):
    w, h = im.size
    return im.crop((0, 0, w, int(h * 0.95)))

def fetch(name, path, prompt, masked, aspect, force=False):
    out = os.path.join(RAW, name + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 2000 and not force:
        return "cached"
    w, h = (768, 768) if masked else (768, 1024)
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + "?width=%d&height=%d&nologo=true&seed=%d&model=sana" % (w, h, SEED(name)))
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=100, context=CTX) as r:
                data = r.read()
            if _valid(data):
                im = Image.open(io.BytesIO(data)).convert("RGB")
                im = _crop_watermark(im)
                im.save(out, "PNG")
                return "poll"
            print("[warn] poll %s try%d %r" % (name, attempt, data[:80]), flush=True)
        except Exception as e:
            print("[warn] poll %s try%d %s" % (name, attempt, str(e)[:120]), flush=True)
        time.sleep(6)
    # fallback a0.dev (short timeout to avoid long stalls; may carry fake signboards)
    url = "https://api.a0.dev/assets/image?text=" + urllib.parse.quote(prompt) + "&aspect=%s&seed=%d" % (aspect, SEED(name))
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
                data = r.read()
            if _valid(data):
                im = Image.open(io.BytesIO(data)).convert("RGB")
                im.save(out, "PNG")
                return "a0"
            print("[warn] a0 %s try%d %r" % (name, attempt, data[:80]), flush=True)
        except Exception as e:
            print("[warn] a0 %s try%d %s" % (name, attempt, str(e)[:120]), flush=True)
        time.sleep(4)
    return "FAIL"

def main():
    args = sys.argv[1:]
    test = "--test" in args
    force = "--force" in args
    limit = None
    for a in args:
        if a.startswith("--limit="):
            limit = int(a.split("=")[1])
    names = list(JOBS)
    if test:
        names = ["bg_w00", "GameLogoHome", "hero_portrait"]
    if limit:
        names = names[:limit]
    print("JOBS %d, pending %d" % (len(JOBS), len(names)), flush=True)
    stat = {}
    for i, name in enumerate(names):
        path, prompt, masked, aspect = JOBS[name]
        t0 = time.time()
        r = fetch(name, path, prompt, masked, aspect, force)
        stat[r] = stat.get(r, 0) + 1
        print("[%d/%d] %-20s %-6s %.1fs" % (i+1, len(names), name, r, time.time()-t0), flush=True)
        time.sleep(1.5)
    print("DONE", stat, flush=True)

if __name__ == "__main__":
    main()
