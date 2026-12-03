# -*- coding: utf-8 -*-
"""导出 Unity 场景的 GameObject 层级（含 RectTransform 位置、激活状态、文本内容）

用法： python _jungle/scene_dump.py Assets/Scenes/Game.unity _jungle/scene_tree.txt
"""
import re, sys, json


def load_blocks(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    parts = re.split(r"^--- !u!(\d+) &(\d+)", txt, flags=re.M)
    blocks = {}
    for i in range(1, len(parts) - 2, 3):
        cls, fid, body = parts[i], parts[i + 1], parts[i + 2]
        blocks[fid] = (int(cls), body)
    return blocks


def field(body, key, default=None):
    m = re.search(r"^\s*" + key + r":\s*(.*)$", body, re.M)
    return m.group(1).strip() if m else default


def unescape(s):
    if not s:
        return s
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


def vec(s, k):
    if not s:
        return None
    m = re.search(k + r":\s*(-?[\d.eE+-]+)", s)
    return float(m.group(1)) if m else None


def main():
    scene = sys.argv[1] if len(sys.argv) > 1 else "Assets/Scenes/Game.unity"
    out = sys.argv[2] if len(sys.argv) > 2 else "_jungle/scene_tree.txt"
    B = load_blocks(scene)

    go = {}          # goid -> dict
    tr = {}          # trid -> dict
    texts = {}       # goid -> text
    comps = {}       # goid -> list of component class ids

    for fid, (cls, body) in B.items():
        if cls == 1:
            name = unescape(field(body, "m_Name"))
            active = field(body, "m_IsActive")
            cl = [int(x) for x in re.findall(r"component:\s*\{fileID:\s*(-?\d+)\}", body)]
            go[fid] = {"name": name, "active": active == "1"}
            comps[fid] = cl
        elif cls in (4, 224):
            gid = ref(field(body, "m_GameObject"))
            i = body.find("m_Children")
            j = body.find("m_Father")
            child_ids = []
            if i >= 0:
                seg = body[i:j] if j > i else body[i:]
                child_ids = [int(x) for x in re.findall(r"fileID:\s*(-?\d+)", seg)]
            tr[fid] = {
                "go": gid,
                "father": ref(field(body, "m_Father")),
                "children": child_ids,
                "pos": field(body, "m_AnchoredPosition") or field(body, "m_LocalPosition"),
                "size": field(body, "m_SizeDelta"),
                "isrect": cls == 224,
            }
        elif cls == 114:
            gid = ref(field(body, "m_GameObject"))
            t = field(body, "m_Text")
            if t is not None:
                texts[gid] = unescape(t)

    # goid -> transform id
    go2tr = {}
    for tid, t in tr.items():
        go2tr.setdefault(t["go"], tid)

    roots = [tid for tid, t in tr.items() if t["father"] == 0]

    lines = []

    def walk(tid, depth, parent_active):
        t = tr[tid]
        gid = str(t["go"])
        g = go.get(gid, {"name": "?", "active": True})
        act = parent_active and g["active"]
        comp_ids = comps.get(gid, [])
        comp_short = ",".join(str(B[str(c)][0]) if str(c) in B else "?" for c in comp_ids)
        txt = texts.get(gid, "")
        txt = txt.replace("\n", "\\n")
        if len(txt) > 40:
            txt = txt[:40] + "…"
        ay = vec(t["pos"], "y") if t["pos"] else None
        line = "%s%s%s  [go %s] active=%s  %s  pos=%s size=%s  comps=%s%s" % (
            "  " * depth,
            "[X] " if not act else "",
            g["name"],
            t["go"],
            "1" if g["active"] else "0",
            "rect" if t["isrect"] else "tr",
            t["pos"], t["size"], comp_short,
            ("  TEXT=" + txt) if txt else "",
        )
        lines.append(line)
        for c in t["children"]:
            cs = str(c)
            if cs in tr:
                walk(cs, depth + 1, act)

    for r in roots:
        walk(r, 0, True)

    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("写出 %d 行 -> %s" % (len(lines), out))


if __name__ == "__main__":
    main()
