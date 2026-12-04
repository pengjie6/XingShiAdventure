# -*- coding: utf-8 -*-
"""扫描 Unity 场景/预制体中的 UI 文本，输出字号、颜色、背景色与 WCAG 对比度

用法:
  python _jungle/uidump.py <file1.unity|prefab> [file2 ...] [--min-contrast 3] [--max-size 22]
"""
import re, sys


# ---------- YAML 解析 ----------
def load_blocks(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    parts = re.split(r"^--- !u!(\d+) &(\d+)", txt, flags=re.M)
    blocks = {}
    for i in range(1, len(parts) - 2, 3):
        blocks[parts[i + 1]] = (int(parts[i]), parts[i + 2])
    return blocks


def field(body, key, default=None):
    m = re.search(r"^\s*" + key + r":\s*(.*)$", body, re.M)
    return m.group(1).strip() if m else default


def unescape(s):
    if not s:
        return ""
    s = s.strip()
    if s.startswith('"'):
        s = s[1:]
    if s.endswith('"'):
        s = s[:-1]
    s = s.replace("\\n", "\n").replace('\\"', '"')
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)


def ref(s):
    if not s:
        return 0
    m = re.search(r"fileID:\s*(-?\d+)", s)
    return int(m.group(1)) if m else 0


def rgba_from_uint(v):
    # TMP 的 m_fontColor32 是 Color32 结构的小端内存布局：字节顺序 R,G,B,A
    # 即 v = R | G<<8 | B<<16 | A<<24（不是常见的 RRGGBBAA）
    v = int(v)
    r = v & 0xFF
    g = (v >> 8) & 0xFF
    b = (v >> 16) & 0xFF
    a = (v >> 24) & 0xFF
    return (r / 255.0, g / 255.0, b / 255.0, a / 255.0)


def parse_color(body, key):
    m = re.search(key + r":\s*\{r:\s*([\d.eE+-]+),\s*g:\s*([\d.eE+-]+),\s*b:\s*([\d.eE+-]+),\s*a:\s*([\d.eE+-]+)\}", body)
    if m:
        return tuple(float(x) for x in m.groups())
    return None


def parse_rgba32(body):
    m = re.search(r"rgba:\s*(\d+)", body)
    return rgba_from_uint(m.group(1)) if m else None


# ---------- 亮度/对比度 ----------
def lum(c):
    def f(x):
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(fg, bg):
    l1, l2 = lum(fg), lum(bg)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def over(fg, bg):
    """fg 按 alpha 叠在 bg 上"""
    a = fg[3]
    return (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1.0)


def hexs(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x * 255)))) for x in c[:3])


# ---------- 主流程 ----------
def scan(path):
    B = load_blocks(path)
    go, tr, comp = {}, {}, {}
    for fid, (cls, body) in B.items():
        if cls == 1:
            go[fid] = {"name": unescape(field(body, "m_Name")), "active": field(body, "m_IsActive") == "1"}
            comp[fid] = [x for x in re.findall(r"component: \{fileID: (\d+)\}", body)]
        elif cls in (4, 224):
            i = body.find("m_Children")
            j = body.find("m_Father")
            kids = [int(x) for x in re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "")] if i >= 0 else []
            tr[fid] = {
                "go": str(ref(field(body, "m_GameObject"))),
                "father": str(ref(field(body, "m_Father"))),
                "kids": [str(k) for k in kids],
                "rect": cls == 224,
            }

    # 每个 GameObject 的文本/图片属性
    info = {}
    for gid, cl in comp.items():
        d = {"text": None, "size": None, "color": None, "img": None}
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
                d["kind"] = "TMP"
            elif "m_FontSize" in body:
                t = re.search(r'm_Text:\s*"((?:[^"\\]|\\.)*)"', body)
                d["text"] = unescape(t.group(1)) if t else ""
                fs = field(body, "m_FontSize")
                d["size"] = float(fs) if fs else None
                d["color"] = parse_color(body, "m_Color")
                d["kind"] = "Text"
            elif "m_Sprite" in body:
                col = parse_color(body, "m_Color")
                sp = re.search(r"m_Sprite: \{fileID: (-?\d+)", body)
                has = bool(sp and sp.group(1) != "0")
                d["img"] = (col, has)
        info[gid] = d

    roots = [t for t, v in tr.items() if v["father"] == "0"]
    rows = []

    def walk(tid, names, bg, act):
        v = tr[tid]
        gid = v["go"]
        g = go.get(gid, {"name": "?", "active": True})
        act = act and g["active"]
        d = info.get(gid, {})
        if d.get("img"):
            col, has = d["img"]
            if col and col[3] > 0.35 and has:
                bg = col
        path_names = names + [g["name"]]
        if d.get("text") and d["text"].strip():
            fg = d["color"] or (1, 1, 1, 1)
            eff = over(fg, bg) if fg[3] < 1 else fg
            cr = contrast(eff, bg)
            rows.append({
                "path": "/".join(path_names),
                "text": d["text"].replace("\n", " "),
                "size": d["size"],
                "fg": hexs(fg),
                "bg": hexs(bg),
                "cr": cr,
                "active": act,
                "kind": d.get("kind"),
            })
        for k in v["kids"]:
            if k in tr:
                walk(k, path_names, bg, act)

    for r in roots:
        if r in tr:
            walk(r, [], (0.5, 0.5, 0.5, 1), True)
    return rows


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    min_cr = 3.0
    max_size = 22.0
    for a in sys.argv[1:]:
        if a.startswith("--min-contrast"):
            min_cr = float(a.split("=")[1]) if "=" in a else min_cr
        if a.startswith("--max-size"):
            max_size = float(a.split("=")[1]) if "=" in a else max_size
    for p in args:
        rows = scan(p)
        print("=" * 90)
        print(p, " 文本数:", len(rows))
        bad = [r for r in rows if r["active"] and (r["cr"] < min_cr or (r["size"] or 99) < max_size)]
        bad.sort(key=lambda r: (r["cr"], r["size"] or 0))
        for r in bad:
            print("  [cr=%.2f] %-42s %-4s fg=%s bg=%s size=%s  %r" % (
                r["cr"], r["path"][-42:], r["kind"], r["fg"], r["bg"], r["size"], r["text"][:26]))
        if not bad:
            print("  未发现低对比度/小字号文本")


if __name__ == "__main__":
    main()
