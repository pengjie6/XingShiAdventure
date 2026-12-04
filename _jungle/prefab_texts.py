# -*- coding: utf-8 -*-
"""列出 prefab 内所有 TMP 文本节点：名称、字号、颜色、内容、父级路径"""
import sys, re
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, parse_rgba32, hexs, ref


def dump(path):
    B = load_blocks(path)
    go, tr = {}, {}
    for fid, (cls, body) in B.items():
        if cls == 1:
            go[fid] = unescape(field(body, "m_Name"))
        elif cls in (4, 224):
            i, j = body.find("m_Children"), body.find("m_Father")
            kids = [x for x in re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "")] if i >= 0 else []
            tr[fid] = (str(ref(field(body, "m_GameObject"))), str(ref(field(body, "m_Father"))), [str(k) for k in kids])

    texts = {}
    for fid, (cls, body) in B.items():
        if cls != 114:
            continue
        if "m_fontSize" in body:
            m = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
            col = parse_rgba32(body[body.find("m_fontColor32"):]) if "m_fontColor32" in body else None
            gid = str(ref(field(body, "m_GameObject")))
            texts[gid] = ("TMP", unescape(m.group(1)) if m else "", field(body, "m_fontSize"), hexs(col) if col else "?")
        elif "m_FontSize" in body:
            m = re.search(r'm_Text:\s*"((?:[^"\\]|\\.)*)"', body)
            gid = str(ref(field(body, "m_GameObject")))
            texts[gid] = ("Text", unescape(m.group(1)) if m else "", field(body, "m_FontSize"), "?")

    parent = {}
    for tid, (g, f, kids) in tr.items():
        for k in kids:
            parent[k] = tid

    print("=" * 78)
    print(path)

    def path_of(tid):
        names = []
        cur = tid
        guard = 0
        while cur in tr and guard < 30:
            names.append(go.get(tr[cur][0], "?"))
            cur = tr[cur][1]
            guard += 1
        return "/".join(reversed(names))

    for gid, (kind, txt, size, col) in texts.items():
        # 找该 go 的 transform
        tid = next((t for t, v in tr.items() if v[0] == gid), None)
        p = path_of(tid) if tid else gid
        print("  %-4s size=%-5s %-8s %r\n       <- %s" % (kind, size, col, txt, p))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        dump(p)
