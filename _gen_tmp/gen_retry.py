# -*- coding: utf-8 -*-
"""Regenerate specific jobs with stronger no-text prompts (rate-limited pacing)."""
import os, time, urllib.request, urllib.parse, ssl, sys

ROOT = r"D:/unitystudy/project/小小RPG"
OUT_RAW = os.path.join(ROOT, "_gen_tmp", "raw")

STYLE = ("Chinese guochao new-year style game background, crimson red and gold color scheme, "
         "bold clean outlines, festive flat cartoon, blank banners with no writing, "
         "absolutely no text no letters no characters no symbols no watermark, plain unmarked surfaces")
EXTRA = {
    "bg_w00_menu": "beautiful menu screen background, guochao village festival scene, red lanterns gold ribbons stone lanterns, warm gradient sky, clean empty walls, all banners completely blank without any writing, " + STYLE,
    "bg_w01_menu": "menu screen background, ancient chinese dungeon gate with glowing red lanterns, dark teal stone walls, gold accents, clean blank stone surfaces, no signboard no plaque no writing, " + STYLE,
}

def fetch(name, prompt, w, h):
    out = os.path.join(OUT_RAW, name + ".png")
    if os.path.exists(out):
        os.remove(out)
    url = ("https://api.a0.dev/assets/image?text=" + urllib.parse.quote(prompt)
           + "&aspect=1:1&seed=" + str(abs(hash(name + 'v3')) % 999983))
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180, context=ssl.create_default_context()) as r:
                data = r.read()
            if len(data) > 1500 and (data[:8] == b"\x89PNG\r\n\x1a\n" or data[:2] == b"\xff\xd8" or data[:4] == b"RIFF"):
                import io
                from PIL import Image
                Image.open(io.BytesIO(data)).convert("RGB").save(out, "PNG")
                print(f"[ok] {name} {len(data)}B", flush=True)
                return True
            print(f"[warn] {name} attempt {attempt}: {str(data[:100])}", flush=True)
        except Exception as e:
            print(f"[warn] {name} attempt {attempt}: {e}", flush=True)
        time.sleep(10)
    return False

def main():
    from PIL import Image
    paths = {"bg_w00_menu": "Assets/Resources/world/bg_w00_menu.png",
             "bg_w01_menu": "Assets/Resources/world/bg_w01_menu.png"}
    for name, prompt in EXTRA.items():
        w, h = Image.open(os.path.join(ROOT, paths[name])).size
        w = min(w, 1024); h = min(h, 1024)
        fetch(name, prompt, w, h)
        time.sleep(12)
    print("RETRY DONE")

if __name__ == "__main__":
    main()
