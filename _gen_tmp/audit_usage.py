# -*- coding: utf-8 -*-
"""Read-only audit: which images/texts are actually referenced by scenes & prefabs."""
import os, re, json
from collections import defaultdict

ROOT = r"D:/unitystudy/project/小小RPG"
ASSETS = os.path.join(ROOT, "Assets")
os.chdir(ROOT)

# 1) guid -> png path
guid2png = {}
for dp, dn, fn in os.walk(ASSETS):
    for f in fn:
        if f.endswith(".png.meta"):
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="replace").read()
            m = re.search(r"^guid:\s*([0-9a-fA-F]{32})", t, re.M)
            if m:
                guid2png[m.group(1)] = os.path.relpath(p[:-5], ROOT).replace("\\", "/")

# 2) scan yaml-ish files for guid refs
refs = defaultdict(list)
yaml_ext = (".unity", ".prefab", ".asset", ".mat", ".controller")
for dp, dn, fn in os.walk(ASSETS):
    # skip OPS obfuscator logs and third party logs
    if "OPS" in dp or "Plugins" in dp:
        continue
    for f in fn:
        if not f.endswith(yaml_ext):
            continue
        p = os.path.join(dp, f)
        t = open(p, encoding="utf-8", errors="replace").read()
        for g in set(re.findall(r"guid:\s*([0-9a-fA-F]{32})", t)):
            if g in guid2png:
                refs[guid2png[g]].append(os.path.relpath(p, ROOT).replace("\\", "/"))

used = sorted(refs)
print("=== REFERENCED PNG COUNT:", len(used), "/", len(guid2png), "===")
bydir = defaultdict(list)
for p in used:
    bydir[os.path.dirname(p)].append(os.path.basename(p))
for d in sorted(bydir):
    print("\n[%s] %d" % (d, len(bydir[d])))
    print("  " + ", ".join(sorted(bydir[d])))

# 3) logo refs
print("\n=== LOGO REFS ===")
for p in used:
    if "Logo" in p or "logo" in p:
        print(p, "<-", refs[p][:6])

# 4) texts in unity/prefab (decoded)
print("\n=== TEXT SAMPLES (decoded, unique) ===")
seen = set()
for dp, dn, fn in os.walk(os.path.join(ASSETS, "Resources")):
    for f in fn:
        if not f.endswith((".unity", ".prefab")):
            continue
        p = os.path.join(dp, f)
        t = open(p, encoding="utf-8", errors="replace").read()
        for m in re.findall(r'm_text:\s*"((?:[^"\\]|\\.)*)"', t):
            d = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda mm: chr(int(mm.group(1), 16)), m)
            d = d.replace("\\n", "\n").replace('\\"', '"')
            if d.strip() and re.search(r"[\u4e00-\u9fff]", d) and d not in seen:
                seen.add(d)
for d in sorted(seen):
    print(repr(d))

# 5) sprite family frame counts
print("\n=== SPRITE FAMILY FRAME COUNTS (top) ===")
fam = defaultdict(int)
for p in guid2png.values():
    b = os.path.basename(p)
    if not b.endswith(".png"): continue
    key = re.sub(r"\d+\.png$", "", b)
    fam[key] += 1
for k, v in sorted(fam.items(), key=lambda kv: -kv[1])[:40]:
    print(v, k)
print("TOTAL png in assets:", len(guid2png))
