# -*- coding: utf-8 -*-
"""dump prefab/scene 中 TMP 的字体材质引用及材质的 _FaceColor/_OutlineColor"""
import re, sys
sys.path.insert(0, "_jungle")
from uidump import load_blocks, field, unescape, parse_rgba32, hexs, ref, parse_color

path = sys.argv[1]
B = load_blocks(path)
go = {}
for fid, (cls, body) in B.items():
    if cls == 1:
        go[fid] = unescape(field(body, "m_Name"))

# 收集场景内嵌材质
mats = {}
for fid, (cls, body) in B.items():
    if cls in (21, 134):
        mats[fid] = (field(body, "m_Name"), body)

for fid, (cls, body) in B.items():
    if cls != 114 or "m_fontSize" not in body:
        continue
    gid = str(ref(field(body, "m_GameObject")))
    name = go.get(gid, "?")
    fa = re.search(r"m_fontAsset:\s*\{fileID:\s*(\d+)", body)
    fm = re.search(r"m_fontMaterial:\s*\{fileID:\s*(\d+)", body)
    col = parse_rgba32(body[body.find("m_fontColor32"):]) if "m_fontColor32" in body else None
    matid = fm.group(1) if fm else None
    info = ""
    if matid and matid in mats:
        mn, mb = mats[matid]
        face = parse_color(mb, "_FaceColor")
        outl = parse_color(mb, "_OutlineColor")
        ow = field(mb, "_OutlineWidth")
        info = "mat=%s face=%s outline=%s w=%s" % (mn, hexs(face) if face else "?", hexs(outl) if outl else "?", ow)
    print("%-12s %-28s vcol=%-9s mat=%s %s" % (fid, name, hexs(col) if col else "?", matid, info))
