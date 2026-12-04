# -*- coding: utf-8 -*-
"""递归列出某节点的子树中所有 Image 的 sprite guid 与颜色"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, ref, parse_color, hexs

path = sys.argv[1]
root_tid = sys.argv[2]
B = load_blocks(path)
go, tr = {}, {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = (unescape(field(body, "m_Name")), re.findall(r"component: \{fileID: (\d+)\}", body))
    elif cls in (4, 224):
        i = body.find("m_Children")
        j = body.find("m_Father")
        kids = re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "") if i >= 0 else []
        tr[fid] = (str(ref(field(body, "m_GameObject"))), [str(k) for k in kids])

def walk(tid, depth):
    gid = tr[tid][0]
    name, comps = go.get(gid, ("?", []))
    sprite = color = None
    for c in comps:
        if c in B and B[c][0] == 114:
            cb = B[c][1]
            if "m_Sprite" in cb:
                sp = re.search(r"m_Sprite: \{fileID: (\d+), guid: ([0-9a-f]+)", cb)
                col = parse_color(cb, "m_Color")
                sprite = sp.group(2) if sp else "builtin"
                color = hexs(col) if col else "?"
    print("  " * depth + "%s(%s) sprite=%s color=%s" % (name, tid, sprite, color))
    for k in tr.get(tid, ("", []))[1]:
        if k in tr:
            walk(k, depth + 1)

walk(root_tid, 0)
