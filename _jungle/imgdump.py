# -*- coding: utf-8 -*-
"""列出 prefab 内所有 Image 节点及其 sprite 资源路径"""
import sys, os, re, glob
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, parse_color, ref


def guid_map():
    m = {}
    for meta in glob.glob("Assets/**/*.png.meta", recursive=True) + glob.glob("Assets/**/*.asset.meta", recursive=True):
        try:
            head = open(meta, encoding="utf-8", errors="replace").read(400)
        except Exception:
            continue
        g = re.search(r"^guid: ([0-9a-f]{32})", head, re.M)
        if g:
            m[g.group(1)] = meta[:-5]
    return m


def dump(path, gm):
    B = load_blocks(path)
    go, tr, parent = {}, {}, {}
    for fid, (cls, body) in B.items():
        if cls == 1:
            go[fid] = unescape(field(body, "m_Name"))
        elif cls in (4, 224):
            i, j = body.find("m_Children"), body.find("m_Father")
            kids = [x for x in re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "")] if i >= 0 else []
            tr[fid] = (str(ref(field(body, "m_GameObject"))), str(ref(field(body, "m_Father"))), [str(k) for k in kids])
    for tid, (g, f, kids) in tr.items():
        for k in kids:
            parent[k] = tid

    def path_of(tid):
        names, cur, guard = [], tid, 0
        while cur in tr and guard < 30:
            names.append(go.get(tr[cur][0], "?"))
            cur = tr[cur][1]
            guard += 1
        return "/".join(reversed(names))

    print("=" * 78)
    print(path)
    for fid, (cls, body) in B.items():
        if cls != 114 or "m_Sprite" not in body or "m_fontSize" in body:
            continue
        sp = re.search(r"m_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)", body)
        col = parse_color(body, "m_Color")
        gid = str(ref(field(body, "m_GameObject")))
        tid = next((t for t, v in tr.items() if v[0] == gid), None)
        if sp:
            asset = gm.get(sp.group(2), "(内置/未找到)")
            print("  %-8s %-46s <- %s" % (col, os.path.basename(asset), path_of(tid) if tid else gid))
        else:
            print("  %-8s %-46s <- %s" % (col, "(无sprite)", path_of(tid) if tid else gid))


if __name__ == "__main__":
    gm = guid_map()
    for p in sys.argv[1:]:
        dump(p, gm)
