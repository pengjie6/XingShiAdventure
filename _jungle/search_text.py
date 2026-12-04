# -*- coding: utf-8 -*-
"""按文本内容搜索场景/预制体中的 TMP 节点"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, ref

path = sys.argv[1]
keys = sys.argv[2].split(",")
B = load_blocks(path)
go = {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = unescape(field(body, "m_Name"))

for fid, (cls, body) in B.items():
    if cls != 114 or "m_fontSize" not in body:
        continue
    m = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
    t = unescape(m.group(1)) if m else ""
    if any(k in t for k in keys):
        gid = str(ref(field(body, "m_GameObject")))
        print("%-16s %r" % (go.get(gid, "?"), t[:44]))
