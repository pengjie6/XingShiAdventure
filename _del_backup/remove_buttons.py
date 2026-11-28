# -*- coding: utf-8 -*-
"""删除设置面板中的「兑换码」与「联系我们」按钮（含子物体、组件、父节点引用）"""
import re
import io

SCENE = "Assets/Scenes/Game.unity"

# 待删除的 fileID：两个按钮各自的 GO/RectTransform/CanvasRenderer/Image/Button + 子 Text 四件套
DELETE = {
    "1790666223191544584", "1790666226932865196", "1790666226899310120",
    "1790666225087372419", "1790666225087372418", "1790666223191544837",
    "1790666226932865446", "1790666226899310337", "1790666225087372271",
    "1790666225087372632",
    "1790666223191544790", "1790666226932865400", "1790666226899310295",
    "1790666225087372585", "1790666225087372584", "1790666223191544787",
    "1790666226932865397", "1790666226899310292", "1790666225087372259",
    "1790666225087372583",
}
PANEL_RECT = "1790666226932865183"
RESET_RECT = "1790666226932865416"  # 运行时按名字定位，占位

src = io.open(SCENE, encoding="utf-8").read()
raw_docs = src.split("--- !u!")

head = raw_docs[0]
docs = raw_docs[1:]
print("原始文档块:", len(docs))

kept, removed = [], []
for d in docs:
    m = re.match(r"\s*(\d+) &(\d+)", d)
    fid = m.group(2) if m else None
    if fid in DELETE:
        removed.append((m.group(1), fid))
    else:
        kept.append(d)

print("删除文档块:", len(removed), "保留:", len(kept))
assert len(removed) == len(DELETE), "删除数量不符，检查 fileID"

# 清理父节点 m_Children 中对已删 RectTransform 的引用
children_fids = {"1790666226932865196", "1790666226932865400"}
out = []
for d in kept:
    m = re.match(r"\s*(\d+) &(\d+)", d)
    if m and m.group(2) == PANEL_RECT:
        before = d
        for cf in children_fids:
            d = re.sub(r"\r?\n  - \{fileID: %s\}" % cf, "", d)
        print("Panel m_Children 清理:", "成功" if d != before else "未命中")
    out.append(d)

text = head + "".join("--- !u!" + d for d in out)

# 校验残留引用
leftover = {f: text.count(f) for f in DELETE if f in text}
print("残留引用:", leftover if leftover else "无")

io.open(SCENE, "w", encoding="utf-8", newline="").write(text)
print("写入完成，文档块:", len(out))
