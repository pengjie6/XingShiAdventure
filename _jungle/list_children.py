# -*- coding: utf-8 -*-
"""列出场景某个节点下的直接子节点及其 active 状态"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, ref

path = sys.argv[1]
target_name = sys.argv[2]
B = load_blocks(path)
go, tr = {}, {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = (unescape(field(body, "m_Name")), field(body, "m_IsActive"))
    elif cls in (4, 224):
        i = body.find("m_Children")
        j = body.find("m_Father")
        kids = re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "") if i >= 0 else []
        tr[fid] = (str(ref(field(body, "m_GameObject"))), str(ref(field(body, "m_Father"))), [str(k) for k in kids])

def name_of(tid):
    return go.get(tr[tid][0], ("?", "?"))[0] if tid in tr else "?"

# 找到目标节点，打印它的每一层子树（两层）
for tid, (g, f, kids) in tr.items():
    if name_of(tid) == target_name:
        print("%s(%s) father=%s(%s)" % (name_of(tid), tid, name_of(tr[tid][1]), tr[tid][1]))
        for k in kids:
            kn, ka = go.get(tr[k][0], ("?", "?"))
            print("  - %s(%s) active=%s" % (kn, k, ka))
            for k2 in tr.get(k, ("", "", []))[2]:
                n2, a2 = go.get(tr[k2][0], ("?", "?"))
                print("      . %s(%s) active=%s" % (n2, k2, a2))
