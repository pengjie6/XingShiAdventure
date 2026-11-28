# -*- coding: utf-8 -*-
"""Pollinations.ai free image generation queue (1 req / ~46s, serial + retry)."""
import json, os, sys, time, urllib.request, urllib.parse, ssl

ROOT = r"D:/unitystudy/project/小小RPG"
OUT_RAW = os.path.join(ROOT, "_gen_tmp", "raw")
os.makedirs(OUT_RAW, exist_ok=True)

STYLE = ("Chinese guochao new-year style game asset, crimson red and gold color scheme, "
         "warm cream background, bold clean outlines, festive flat cartoon, high quality, no text, no watermark")

# name -> (path, prompt, masked)   masked=True: keep original alpha silhouette
AI = {
    # backgrounds (opaque, full replace)
    "bg_w00":            ("Assets/Sprites/bg_w00.png", "side-scrolling adventure battlefield landscape, rolling golden hills with red festival banners and paper lanterns, distant ink mountains, warm sunset sky, " + STYLE, False),
    "bg_w01":            ("Assets/Sprites/bg_w01.png", "underground stone dungeon corridor, red lanterns glowing on dark teal stone walls, gold treasure glints, moody atmospheric, " + STYLE, False),
    "bg_w02":            ("Assets/Sprites/bg_w02.png", "misty swamp marshland at dusk, glowing jade green willows, red paper lanterns floating on dark water, mysterious atmosphere, " + STYLE, False),
    "bg_w00_menu":       ("Assets/Resources/world/bg_w00_menu.png", "beautiful menu screen background, guochao village festival scene, red banners gold ribbons stone lanterns, warm gradient sky, " + STYLE, False),
    "bg_w01_menu":       ("Assets/Resources/world/bg_w01_menu.png", "menu screen background, ancient chinese dungeon gate with glowing red lanterns, dark teal stone, gold accents, " + STYLE, False),
    "bg_w02_menu":       ("Assets/Resources/world/bg_w02_menu.png", "menu screen background, misty bamboo swamp with floating red lanterns, jade green tones, mysterious, " + STYLE, False),
    "Background":        ("Assets/Sprites/Background.png", "vertical portrait game main menu background, festive guochao celebration, red silk banners, golden clouds, ink wash mountains at bottom, " + STYLE, False),
    # icons masked
    "attack_ico":        ("Assets/Sprites/attack_ico.png", "swift sword slash attack icon, golden arc with red energy trail, centered single object on plain cream background, " + STYLE, True),
    "coin_ico":          ("Assets/Sprites/coin_ico.png", "round shiny gold coin with a smiling face and a small red chinese knot engraving, fills frame, centered, plain cream background, " + STYLE, True),
    "ruby_ico":          ("Assets/Sprites/ruby_ico.png", "faceted crimson red jade gemstone with gold rim glow, centered, plain cream background, " + STYLE, True),
    "heart_ico":         ("Assets/Sprites/heart_ico.png", "plump shiny red heart with gold outline and glossy highlight, centered, plain cream background, " + STYLE, True),
    "heart_empty":       ("Assets/Sprites/heart_empty.png", "hollow heart outline icon, gold rim with dark ink interior, centered, plain cream background, " + STYLE, True),
    "heart_full":        ("Assets/Sprites/heart_full.png", "plump shiny crimson heart with gold rim and glossy highlight, centered, plain cream background, " + STYLE, True),
    "lootCoin":          ("Assets/Sprites/lootCoin.png", "single bouncy gold coin with red lucky knot symbol, centered, plain cream background, " + STYLE, True),
    "lootCoinsPack01":   ("Assets/Sprites/lootCoinsPack01.png", "small pile of three gold coins with red ribbons, centered, plain cream background, " + STYLE, True),
    "lootCoinsPack02":   ("Assets/Sprites/lootCoinsPack02.png", "medium pile of gold coins with red silk pouch, centered, plain cream background, " + STYLE, True),
    "lootCoinsPack03":   ("Assets/Sprites/lootCoinsPack03.png", "large treasure heap of gold coins with red pouches, centered, plain cream background, " + STYLE, True),
    "lootKey":           ("Assets/Sprites/lootKey.png", "ornate golden chinese key with red tassel, centered, plain cream background, " + STYLE, True),
    "lootKingToken":     ("Assets/Sprites/lootKingToken.png", "round golden royal token medallion with dragon engraving, centered, plain cream background, " + STYLE, True),
    "lootLife":          ("Assets/Sprites/lootLife.png", "red potion flask with heart symbol and gold trim, centered, plain cream background, " + STYLE, True),
    "cards_item_boost":  ("Assets/Sprites/cards_item_boost.png", "small collectible game card tilted, gold border red back with lightning boost emblem, centered, plain cream background, " + STYLE, True),
    "cards_item_hero":   ("Assets/Sprites/cards_item_hero.png", "small collectible game card tilted, gold border red back with hero helmet emblem, centered, plain cream background, " + STYLE, True),
    "cards_item_long":   ("Assets/Sprites/cards_item_long.png", "small collectible game card tilted, gold border red back with long spear emblem, centered, plain cream background, " + STYLE, True),
    "cards_item_medium": ("Assets/Sprites/cards_item_medium.png", "small collectible game card tilted, gold border red back with sword emblem, centered, plain cream background, " + STYLE, True),
    "cards_item_reward": ("Assets/Sprites/cards_item_reward.png", "small collectible game card tilted, gold border red back with gift box emblem, centered, plain cream background, " + STYLE, True),
    "cards_item_short":  ("Assets/Sprites/cards_item_short.png", "small collectible game card tilted, gold border red back with dagger emblem, centered, plain cream background, " + STYLE, True),
    "UI_ads_ico":        ("Assets/Sprites/UI_ads_ico.png", "video play button inside golden gift box icon, centered, plain cream background, " + STYLE, True),
    "UI_surprise_ico":   ("Assets/Sprites/UI_surprise_ico.png", "surprised red firecracker with sparkle burst, centered, plain cream background, " + STYLE, True),
    "UI_reward_questionmark": ("Assets/Sprites/UI_reward_questionmark.png", "big golden question mark with red glow, centered, plain cream background, " + STYLE, True),
    "UI_chest_box":      ("Assets/Sprites/UI_chest_box.png", "ornate treasure chest, crimson lacquer with gold dragon fittings, closed, centered, plain cream background, " + STYLE, True),
    "UI_chest_ico":      ("Assets/Resources/UI/UI_chest_ico.png", "small ornate treasure chest icon, crimson and gold, centered, plain cream background, " + STYLE, True),
    "chestAds":          ("Assets/Resources/UI/chestAds.png", "treasure chest with golden video play emblem, crimson lacquer gold trim, centered, plain cream background, " + STYLE, True),
    "UI_shop_chest03":   ("Assets/Resources/UI/UI_shop_chest03.png", "luxurious royal treasure chest overflowing with gold coins, crimson lacquer gold dragon trim, centered, plain cream background, " + STYLE, True),
    "ico_skull_border":  ("Assets/Sprites/ico_skull_border.png", "stylized golden skull face icon with red accents, centered, plain cream background, " + STYLE, True),
    "exclamation_mark01":("Assets/Sprites/exclamation_mark01.png", "bold golden exclamation mark with red outline glow, centered, plain cream background, " + STYLE, True),
    "UI_mini_arrow":     ("Assets/Sprites/UI_mini_arrow.png", "small right-pointing arrow, gold with red trim, centered, plain cream background, " + STYLE, True),
    "UI_pink_arrow":     ("Assets/Sprites/UI_pink_arrow.png", "left-pointing arrow, crimson red with gold trim, centered, plain cream background, " + STYLE, True),
    "upgrade_available": ("Assets/Sprites/upgrade_available.png", "golden up arrow badge with red radiating sparkles, centered, plain cream background, " + STYLE, True),
    "Bomb":              ("Assets/Sprites/Bomb.png", "round black firecracker bomb with red fuse spark and gold band, centered, plain cream background, " + STYLE, True),
    "UI_cards_mini":     ("Assets/Sprites/UI_cards_mini.png", "small fanned stack of three collectible cards, gold borders crimson backs, centered, plain cream background, " + STYLE, True),
    "UI_price_badge":    ("Assets/Sprites/UI_price_badge.png", "small price tag ribbon badge, crimson silk with gold border, centered, plain cream background, " + STYLE, True),
    "UI_round_counter":  ("Assets/Sprites/UI_round_counter.png", "round wooden tablet plaque with red silk border and gold rim, centered, plain cream background, " + STYLE, True),
    "UI_mission_banner": ("Assets/Sprites/UI_mission_banner.png", "horizontal red silk banner scroll with rolled gold ends, centered, plain cream background, " + STYLE, True),
    "UI_bubble":         ("Assets/Sprites/UI_bubble.png", "speech bubble, cream paper with red border and gold corner, centered, plain background, " + STYLE, True),
    "UI_reward_hero00":  ("Assets/Resources/UI/UI_reward_hero00.png", "brave little chinese warrior hero bust portrait, red armor gold trim, cute determined smile, centered, plain cream background, " + STYLE, True),
    "shopProductRubies5":("Assets/Resources/UI/shopProductRubies5.png", "big pile of crimson red jade gems with gold coins, centered, plain cream background, " + STYLE, True),
    "btn_selection":     ("Assets/Resources/UI/btn_selection.png", "selection highlight frame, gold ornate rounded rectangle frame with red corners, plain cream background, " + STYLE, True),
    "btn_red":           ("Assets/Resources/UI/btn_red.png", "capsule shaped button, crimson red lacquer with gold rim and glossy highlight, centered, plain cream background, " + STYLE, True),
    "play_button":       ("Assets/Resources/UI/play_button.png", "round button with golden play triangle, crimson lacquer ring with gold trim, centered, plain cream background, " + STYLE, True),
    "UI_weaponStatusOverlay": ("Assets/Resources/UI/UI_weaponStatusOverlay.png", "circular status ring frame, gold with red inner glow, centered, plain cream background, " + STYLE, True),
    "UI_weaponStatusRepair":  ("Assets/Resources/UI/UI_weaponStatusRepair.png", "golden hammer and wrench crossed repair icon, centered, plain cream background, " + STYLE, True),
    "UI_weaponStatusClock":   ("Assets/Resources/UI/UI_weaponStatusClock.png", "golden clock icon with red bell alarm, centered, plain cream background, " + STYLE, True),
    "UI_weaponStatusUpgrade": ("Assets/Resources/UI/UI_weaponStatusUpgrade.png", "golden up arrow with sparkle, upgrade icon, centered, plain cream background, " + STYLE, True),
}

# logo emblem prompts handled separately (composite with text afterwards)
LOGO = {
    "GameLogo":     ("Assets/Resources/Branding/GameLogo.png", "round majestic game emblem badge, golden dragon fist crushing a stone wall, crimson silk background with gold cloud pattern, ornate gold border, centered circular emblem, " + STYLE, False),
    "GameLogoHome": ("Assets/Resources/Branding/GameLogoHome.png", "round majestic game emblem badge, golden dragon fist crushing a stone wall, crimson silk background with gold cloud pattern, ornate gold border, centered circular emblem, " + STYLE, False),
}

def fetch(name, path, prompt, masked, w, h):
    out = os.path.join(OUT_RAW, name + ".png")
    if os.path.exists(out) and os.path.getsize(out) > 1500:
        return True
    aspect = "1:1" if abs(w - h) < 8 else ("9:16" if h > w * 1.35 else ("16:9" if w > h * 1.35 else "4:3" if w > h else "3:4"))
    # --- primary: a0.dev free endpoint (no key, no watermark) ---
    url = ("https://api.a0.dev/assets/image?text=" + urllib.parse.quote(prompt)
           + f"&aspect={aspect}&seed={abs(hash(name)) % 999983}")
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180, context=ssl.create_default_context()) as r:
                data = r.read()
            if len(data) > 1500 and (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:2] == b"\xff\xd8" or data[:4] == b"RIFF"):
                import io
                from PIL import Image
                Image.open(io.BytesIO(data)).convert("RGB").save(out, "PNG")
                print(f"[ok] {name} {len(data)}B -> PNG", flush=True)
                return True
            print(f"[warn] {name} attempt {attempt}: {data[:120]}", flush=True)
        except Exception as e:
            print(f"[warn] {name} attempt {attempt}: {e}", flush=True)
        time.sleep(8)
    # --- fallback: pollinations (rate limited) ---
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width={w}&height={h}&nologo=true&seed={abs(hash(name)) % 999983}&model=sana&safe=false")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180, context=ssl.create_default_context()) as r:
                data = r.read()
            if len(data) > 1500 and (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:2] == b"\xff\xd8"):
                import io
                from PIL import Image
                Image.open(io.BytesIO(data)).convert("RGB").save(out, "PNG")
                print(f"[ok-poll] {name} {len(data)}B -> PNG", flush=True)
                return True
            print(f"[warn] {name} attempt {attempt}: {data[:160]}", flush=True)
        except Exception as e:
            print(f"[warn] {name} attempt {attempt}: {e}", flush=True)
        time.sleep(50)
    print(f"[FAIL] {name}", flush=True)
    return False

def main():
    budget_min = 8.0
    args = [a for a in sys.argv[1:]]
    if args:
        budget_min = float(args[0])
    deadline = time.time() + budget_min * 60
    jobs = []
    for name, (path, prompt, masked) in list(AI.items()) + list(LOGO.items()):
        full = os.path.join(ROOT, path)
        from PIL import Image
        w, h = Image.open(full).size
        if masked:
            w = h = 768
        else:
            s = max(1.0, 640 / min(w, h))
            w = min(1024, int(w * s)); h = min(1024, int(h * s))
        jobs.append((name, path, prompt, masked, w, h))
    pending = [j for j in jobs
               if not (os.path.exists(os.path.join(OUT_RAW, j[0] + ".png"))
                       and os.path.getsize(os.path.join(OUT_RAW, j[0] + ".png")) > 1500)]
    print(f"BUDGET {budget_min}min, {len(pending)} pending", flush=True)
    ok = fail = 0
    for i, (name, path, prompt, masked, w, h) in enumerate(pending):
        if time.time() > deadline:
            print("BUDGET REACHED", flush=True)
            break
        t0 = time.time()
        success = fetch(name, path, prompt, masked, w, h)
        ok += success; fail += (not success)
        wait = max(0, 2 - (time.time() - t0))
        if i < len(pending) - 1 and time.time() + wait < deadline:
            time.sleep(wait)
    missing = [j[0] for j in pending
               if not (os.path.exists(os.path.join(OUT_RAW, j[0] + ".png"))
                       and os.path.getsize(os.path.join(OUT_RAW, j[0] + ".png")) > 1500)]
    print(f"CHUNK DONE ok={ok} fail={fail} missing={len(missing)}: {missing[:8]}", flush=True)

if __name__ == "__main__":
    main()
