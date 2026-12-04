# -*- coding: utf-8 -*-
"""对比度体检：文本颜色 vs 最近一层图片底图的实际平均色

思路：UI 卡片的底色大多来自 sprite 贴图（Image 的 m_Color 是白色），
所以直接采样贴图像素算平均色，比读 Image.color 准得多。

用法： python _jungle/contrast_scan.py <prefab或场景> [...]
"""
import sys, os, re, glob
from PIL import Image as PILImage

sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, ref, parse_color, parse_rgba32, hexs, lum, contrast

_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def guid_map():
    m = {}
    for meta in glob.glob(os.path.join(_root, "Assets/**/*.png.meta"), recursive=True):
        try:
            head = open(meta, encoding="utf-8", errors="replace").read(300)
        except Exception:
            continue
        g = re.search(r"^guid: ([0-9a-f]{32})", head, re.M)
        if g:
            m[g.group(1)] = meta[:-5]
    return m


_cache = {}


def sprite_avg_color(path):
    if path in _cache:
        return _cache[path]
    try:
        im = PILImage.open(path).convert("RGBA")
    except Exception:
        _cache[path] = None
        return None
    im = im.resize((32, 32))
    px = list(im.getdata())
    # 只统计不透明的像素，避免透明边导致平均色发白
    solid = [(r, g, b) for r, g, b, a in px if a > 200]
    if not solid:
        _cache[path] = None
        return None
    n = len(solid)
    c = (sum(p[0] for p in solid) / n / 255.0,
         sum(p[1] for p in solid) / n / 255.0,
         sum(p[2] for p in solid) / n / 255.0, 1.0)
    _cache[path] = c
    return c


def scan(path, gm, threshold):
    B = load_blocks(path)
    go, tr, comp = {}, {}, {}
    for fid, (cls, body) in B.items():
        if cls == 1:
            go[fid] = unescape(field(body, "m_Name"))
            comp[fid] = re.findall(r"component: \{fileID: (\d+)\}", body)
        elif cls in (4, 224):
            i, j = body.find("m_Children"), body.find("m_Father")
            kids = [x for x in re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "")] if i >= 0 else []
            tr[fid] = (str(ref(field(body, "m_GameObject"))), str(ref(field(body, "m_Father"))), [str(k) for k in kids])

    info = {}
    for gid, cl in comp.items():
        d = {"text": None, "size": None, "color": None, "sprite": None}
        for c in cl:
            if c not in B:
                continue
            cls, body = B[c]
            if cls != 114:
                continue
            if "m_fontSize" in body:
                t = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
                d["text"] = unescape(t.group(1)) if t else ""
                fs = field(body, "m_fontSize")
                d["size"] = float(fs) if fs else None
                d["color"] = parse_rgba32(body[body.find("m_fontColor32"):]) if "m_fontColor32" in body else None
            elif "m_FontSize" in body:
                t = re.search(r'm_Text:\s*"((?:[^"\\]|\\.)*)"', body)
                d["text"] = unescape(t.group(1)) if t else ""
                fs = field(body, "m_FontSize")
                d["size"] = float(fs) if fs else None
                d["color"] = parse_color(body, "m_Color")
            elif "m_Sprite" in body:
                sp = re.search(r"m_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})", body)
                if sp and sp.group(1) in gm:
                    col = parse_color(body, "m_Color")
                    # 只有接近纯白/不透明的图才算真正的底
                    if col and col[3] > 0.9:
                        d["sprite"] = gm[sp.group(1)]
        info[gid] = d

    parent = {}
    for tid, (g, f, kids) in tr.items():
        for k in kids:
            parent[k] = tid
    kids_of = {tid: v[2] for tid, v in tr.items()}
    roots = [t for t, v in tr.items() if v[1] == "0"]

    rows = []

    def walk(tid, bg, bgname, names):
        v = tr[tid]
        gid = v[0]
        name = go.get(gid, "?")
        names = names + [name]
        d = info.get(gid, {})
        if d.get("sprite"):
            c = sprite_avg_color(d["sprite"])
            if c:
                bg, bgname = c, os.path.basename(d["sprite"])
        if d.get("text") and d["text"].strip() and bg:
            fg = d["color"] or (1, 1, 1, 1)
            eff = fg if fg[3] >= 1 else (fg[0] * fg[3] + bg[0] * (1 - fg[3]),
                                        fg[1] * fg[3] + bg[1] * (1 - fg[3]),
                                        fg[2] * fg[3] + bg[2] * (1 - fg[3]), 1)
            rows.append({
                "path": "/".join(names),
                "text": d["text"].replace("\n", " "),
                "size": d["size"],
                "fg": hexs(fg),
                "bg": hexs(bg),
                "sprite": bgname,
                "cr": contrast(eff, bg),
            })
        # 按绘制顺序：先画的兄弟节点的贴图，会作为后面兄弟的底
        run_bg, run_name = bg, bgname
        for k in kids_of.get(tid, []):
            if k in tr:
                walk(k, run_bg, run_name, names)
                kd = info.get(tr[k][0], {})
                if kd.get("sprite"):
                    c = sprite_avg_color(kd["sprite"])
                    if c:
                        run_bg, run_name = c, os.path.basename(kd["sprite"])

    for r in roots:
        if r in tr:
            walk(r, None, None, [])

    bad = sorted([r for r in rows if r["cr"] < threshold], key=lambda r: r["cr"])
    print("=" * 88)
    print(path, " 文本:", len(rows), " 对比度 < %.1f:" % threshold, len(bad))
    for r in bad:
        print("  %.2f  %-9s size=%-5s bg=%-8s %-22s %r\n        %s" % (
            r["cr"], r["fg"], r["size"], r["bg"], r["sprite"][:22], r["text"][:24], r["path"][-60:]))


if __name__ == "__main__":
    gm = guid_map()
    th = 2.5
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--th="):
            th = float(a.split("=")[1])
    for p in paths:
        scan(p, gm, th)
