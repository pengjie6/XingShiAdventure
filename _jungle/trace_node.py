# -*- coding: utf-8 -*-
"""打印场景中某文本节点的完整父链，以及其所在 section 的兄弟结构"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, ref

path = sys.argv[1]
target = sys.argv[2]  # 节点名或文本关键字
B = load_blocks(path)
go, tr, comp = {}, {}, {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = unescape(field(body, "m_Name"))
        comp[fid] = [x for x in re.findall(r"component: \{fileID: (\d+)\}", body)]
    elif cls in (4, 224):
        i = body.find("m_Children")
        j = body.find("m_Father")
        kids = re.findall(r"fileID:\s*(-?\d+)", body[i:j] if i >= 0 and j > i else "") if i >= 0 else []
        tr[fid] = (str(ref(field(body, "m_GameObject"))), str(ref(field(body, "m_Father"))), [str(k) for k in kids])

parent = {}
for tid, (g, f, kids) in tr.items():
    for k in kids:
        parent[k] = tid

def name_of(tid):
    return go.get(tr[tid][0], "?") if tid in tr else "?"

def chain(tid):
    out = []
    cur = tid
    guard = 0
    while cur in tr and guard < 40:
        out.append("%s(%s)" % (name_of(cur), cur))
        cur = tr[cur][1]
        guard += 1
    return list(reversed(out))

# 找名字或文本含 target 的节点
hits = set()
for fid, n in go.items():
    if target in n:
        hits.add(fid)
for tid, (g, f, kids) in tr.items():
    gid = g
    if gid in B:
        _, gb = B[gid]
        for c in re.findall(r"component: \{fileID: (\d+)\}", gb):
            if c in B and B[c][0] == 114 and target in B[c][1]:
                hits.add(gid)

for gid in hits:
    tid = next((t for t, v in tr.items() if v[0] == str(gid)), None)
    if tid:
        print(" => ".join(chain(tid)))
        # 打印顶层 section 的所有子节点
        ch = chain(tid)
        if len(ch) >= 3:
            sec = ch[-3].split("(")[1].rstrip(")")
            kids = tr.get(sec, ("", "", []))[2] if sec in tr else []
            print("  [%s 的子节点]: %s" % (ch[-3], ", ".join("%s(%s)%s" % (name_of(k), k, "active" if field(B[tr[k][0]][1], "m_IsActive") == "1" else "INACTIVE") for k in kids)))
