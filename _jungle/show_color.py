# -*- coding: utf-8 -*-
"""查看指定文本组件的颜色字段（诊断 m_fontColor 与 m_fontColor32 是否一致）"""
import sys, re
sys.path.insert(0, "_jungle")
from uidump import load_blocks, unescape

path = sys.argv[1]
name = sys.argv[2]
B = load_blocks(path)
for fid, (cls, body) in B.items():
    if cls != 114 or "m_fontColor32" not in body:
        continue
    t = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
    txt = unescape(t.group(1)) if t else ""
    if name not in txt:
        continue
    print("组件", fid, "文本:", repr(txt))
    i = body.find("m_fontColor:")
    print(body[i:i + 320])
    break
