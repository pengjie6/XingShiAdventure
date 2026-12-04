# -*- coding: utf-8 -*-
"""在场景/预制体中按节点名查找 TMP 文本颜色"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, parse_rgba32, hexs, ref

path = sys.argv[1]
keys = sys.argv[2].split(",") if len(sys.argv) > 2 else []
B = load_blocks(path)
go = {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = unescape(field(body, "m_Name"))

for fid, (cls, body) in B.items():
    if cls != 114:
        continue
    if "m_fontSize" not in body:
        continue
    m = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
    t = unescape(m.group(1)) if m else ""
    gid = str(ref(field(body, "m_GameObject")))
    name = go.get(gid, "?")
    col = parse_rgba32(body[body.find("m_fontColor32"):]) if "m_fontColor32" in body else None
    hit = any(k.lower() in name.lower() for k in keys) or any(k in t for k in keys)
    if hit:
        print("%-12s %-30s %-9s %r" % (fid, name, hexs(col) if col else "?", t[:24]))
