# -*- coding: utf-8 -*-
"""御风跨越险途 — free AI image generation (a0.dev primary, pollinations fallback).
青灰山岩 + 飘带疾风 + 鹰羽云梯 御风攀登冒险风. Zero text/signboard/watermark.
"""
import os, sys, io, time, hashlib, urllib.request, urllib.parse, ssl
from PIL import Image

ROOT = r"D:/unitystudy/project/小小RPG"
RAW = os.path.join(ROOT, "_gen_tmp", "raw_yufeng")
os.makedirs(RAW, exist_ok=True)

STYLE = (
    "xianxia fantasy mountain climbing adventure game asset, "
    "blue-grey slate mountain rocks with layered striations, "
    "flowing wind ribbons and swirling mist, feathered cloud stairways, eagle feathers, "
    "jade-cyan and cool slate-grey palette with silver-white highlights, "
    "stylized clean flat cartoon illustration, crisp outlines, high quality, "
    "absolutely no text no letters no words no signboard no plaque no Chinese writing no watermark"
)

JOBS = {}

def add(name, path, desc, masked=False, aspect="1:1"):
    JOBS[name] = (path, desc + ", " + STYLE, masked, aspect)

# ---- backgrounds (full replace) ----
add("bg_w00", "Assets/Sprites/bg_w00.png",
    "side-scrolling mountain climbing battlefield, towering blue-grey slate cliffs with feather-shaped cloud platforms, wind ribbons streaming across a misty sky, layered distant peaks", False, "16:9")
add("bg_w01", "Assets/Sprites/bg_w01.png",
    "misty ancient stone cave corridor carved in blue-grey slate rock, glowing jade crystals, feather-shaped lanterns, a cloud stairway leading upward", False, "16:9")
add("bg_w02", "Assets/Sprites/bg_w02.png",
    "high altitude sea of clouds with floating slate rock islands, eagle feather totems, swirling wind ribbons, a jade cloud stairway", False, "16:9")
add("bg_w00_menu", "Assets/Resources/world/bg_w00_menu.png",
    "beautiful menu background, misty slate mountain village with feather banners and jade wind ribbons, cloud stairway, cool blue-grey sky", False, "9:16")
add("bg_w01_menu", "Assets/Resources/world/bg_w01_menu.png",
    "menu background, ancient slate mountain gate with glowing jade lanterns, wind ribbons, feathered cloud steps, cool misty atmosphere", False, "9:16")
add("bg_w02_menu", "Assets/Resources/world/bg_w02_menu.png",
    "menu background, floating slate peaks above a cloud sea, eagle feathers drifting, jade wind ribbons, mysterious cool tones", False, "9:16")
add("Background", "Assets/Sprites/Background.png",
    "vertical portrait main menu background, majestic slate mountain peak above swirling clouds, flowing wind ribbons, feather cloud stairway, cool blue-grey gradient sky", False, "9:16")

# ---- logos (no text; text composited later with PIL) ----
add("GameLogo", "Assets/Resources/Branding/GameLogo.png",
    "round ornate game emblem badge, a blue-grey slate mountain peak pierced by a jade wind ribbon, an eagle feather above, silver-white cloud pattern border, circular crest", False, "1:1")
add("GameLogoHome", "Assets/Resources/Branding/GameLogoHome.png",
    "round ornate game emblem badge, a blue-grey slate mountain peak wrapped by flowing wind ribbons, eagle feather detail, silver jade circular border, transparent-safe dark background", False, "1:1")

# ---- hero portrait (source for derived frames) ----
add("hero_portrait", "_jungle/_hero_yufeng_raw.png",
    "cute small xianxia adventurer character, blue-grey slate hooded cloak, flowing jade wind ribbons, eagle feather shoulder mantle, determined brave expression, full body standing, thin clean outline, isolated on plain light grey background, single character", False, "3:4")

# ---- masked icons (AI content clipped to original alpha silhouette) ----
ICONS = {
 "attack_ico": "swift sword slash attack icon, jade-cyan energy arc with silver wind trail",
 "coin_ico": "round shiny silver-jade coin with a small wind swirl engraving",
 "ruby_ico": "faceted jade-cyan gemstone with silver rim glow",
 "heart_ico": "plump shiny jade heart with silver outline and glossy highlight",
 "heart_empty": "hollow heart outline icon, silver rim with dark slate interior",
 "heart_full": "plump shiny jade heart with silver rim and glossy highlight",
 "lootCoin": "single bouncy silver-jade coin with wind swirl symbol",
 "lootCoinsPack01": "small pile of three silver coins with jade ribbons",
 "lootCoinsPack02": "medium pile of silver coins with a slate pouch",
 "lootCoinsPack03": "large treasure heap of silver coins with jade pouches",
 "lootKey": "ornate silver mountain key with jade tassel",
 "lootKingToken": "round silver medallion with eagle feather engraving",
 "lootLife": "jade potion flask with heart symbol and silver trim",
 "cards_item_boost": "small collectible card tilted, silver border jade back with wind emblem",
 "cards_item_hero": "small collectible card tilted, silver border jade back with hero hood emblem",
 "cards_item_long": "small collectible card tilted, silver border jade back with long spear emblem",
 "cards_item_medium": "small collectible card tilted, silver border jade back with sword emblem",
 "cards_item_reward": "small collectible card tilted, silver border jade back with gift emblem",
 "cards_item_short": "small collectible card tilted, silver border jade back with dagger emblem",
 "UI_ads_ico": "video play button inside a jade gift box icon",
 "UI_surprise_ico": "surprised silver feather with sparkle burst",
 "UI_reward_questionmark": "big silver question mark with jade glow",
 "UI_chest_box": "ornate treasure chest, blue-grey slate with silver fittings, closed",
 "UI_chest_ico": "small ornate treasure chest icon, slate and silver",
 "chestAds": "treasure chest with jade video play emblem, slate and silver",
 "UI_shop_chest03": "luxurious slate treasure chest overflowing with silver coins, silver trim",
 "ico_skull_border": "stylized silver skull face icon with jade accents",
 "exclamation_mark01": "bold silver exclamation mark with jade outline glow",
 "UI_mini_arrow": "small right-pointing arrow, silver with jade trim",
 "UI_pink_arrow": "left-pointing arrow, jade with silver trim",
 "upgrade_available": "silver up arrow badge with jade radiating sparkles",
 "Bomb": "round slate bomb with jade fuse spark and silver band",
 "UI_cards_mini": "small fanned stack of three collectible cards, silver borders jade backs",
 "UI_price_badge": "small price tag ribbon, slate silk with silver border",
 "UI_round_counter": "round slate tablet plaque with jade silk border and silver rim",
 "UI_mission_banner": "horizontal slate silk banner scroll with rolled silver ends",
 "UI_bubble": "speech bubble, pale paper with slate border and silver corner",
 "UI_reward_hero00": "brave little mountain adventurer bust portrait, slate cloak silver trim, cute determined smile",
 "shopProductRubies5": "big pile of jade-cyan gems with silver coins",
 "btn_selection": "selection highlight frame, silver ornate rounded rectangle with jade corners",
 "btn_red": "capsule shaped button, blue-grey slate with silver rim and glossy highlight",
 "play_button": "round button with jade play triangle, slate ring with silver trim",
 "UI_weaponStatusOverlay": "circular status ring frame, silver with jade inner glow",
 "UI_weaponStatusRepair": "silver hammer and wrench crossed repair icon",
 "UI_weaponStatusClock": "silver clock icon with jade bell alarm",
 "UI_weaponStatusUpgrade": "silver up arrow with sparkle, upgrade icon",
}
PATHS = {
 "UI_chest_ico":"Assets/Resources/UI/UI_chest_ico.png",
 "chestAds":"Assets/Resources/UI/chestAds.png",
 "UI_shop_chest03":"Assets/Resources/UI/UI_shop_chest03.png",
 "UI_reward_hero00":"Assets/Resources/UI/UI_reward_hero00.png",
 "shopProductRubies5":"Assets/Resources/UI/shopProductRubies5.png",
 "btn_selection":"Assets/Resources/UI/btn_selection.png",
 "btn_red":"Assets/Resources/UI/btn_red.png",
 "play_button":"Assets/Resources/UI/play_button.png",
 "UI_weaponStatusOverlay":"Assets/Resources/UI/UI_weaponStatusOverlay.png",
 "UI_weaponStatusRepair":"Assets/Resources/UI/UI_weaponStatusRepair.png",
 "UI_weaponStatusClock":"Assets/Resources/UI/UI_weaponStatusClock.png",
 "UI_weaponStatusUpgrade":"Assets/Resources/UI/UI_weaponStatusUpgrade.png",
}
# UI icons are NOT AI-generated: they are recolored from existing silhouettes
# by recolor_yufeng.py (keeps Unity slicing/alpha shape intact, zero watermark risk).
# if you still want AI icons, uncomment the next line:
# for k, v in ICONS.items():
#     add(k, PATHS.get(k, "Assets/Sprites/%s.png" % k), v, True, "1:1")

CTX = ssl.create_default_context()
UA = {"User-Agent": "Mozilla/5.0"}
SEED = lambda n: int(hashlib.md5(n.encode()).hexdigest()[:6], 16) % 999983

def _valid(data):
    return len(data) > 2000 and (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:2] == b"\xff\xd8" or data[:4] == b"RIFF")

def _crop_watermark(im):
    # Pollinations sometimes leaves a watermark strip on the bottom ~5%
    w, h = im.size
    return im.crop((0, 0, w, int(h * 0.95)))

def fetch(name, path, prompt, masked, aspect, force=False):
    out = os.path.join(RAW, name + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 2000 and not force:
        return "cached"
    # primary: pollinations (verified reliable, crop bottom 5% watermark band)
    w, h = (768, 768) if masked else (1024, 1024)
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
    # fallback: a0.dev (fast when available, no watermark) — short timeout to avoid long stalls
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
        names = ["bg_w00", "GameLogoHome", "hero_portrait", "btn_red"]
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
