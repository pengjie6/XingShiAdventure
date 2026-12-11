# -*- coding: utf-8 -*-
"""风崖追逐云影 - 修复奖励弹窗/商店暗色文字不可读 + 红宝石残留旧名
只改序列化颜色值/材质引用/显示字符串, 不动任何代码逻辑。
"""
import re, os, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

WHITE = 4294967295                     # rgba 255,255,255,255
NAVY = (255 << 24) | (47 << 16) | (55 << 8) | 73   # 通用深蓝 (255,47,55,73)

# 暗色(红/棕/低透明度) -> 白色; 近乎不可见的深色 -> 通用深蓝
COLOR_FIX = {
    (255, 40, 36, 67): WHITE,    # 弹窗 _itemText "+1 260"/"中距离"
    (255, 44, 21, 108): WHITE,   # 弹窗标题阴影 沉崖锤
    (255, 88, 75, 50): WHITE,    # "奖励" 标头
    (255, 74, 58, 31): WHITE,    # "玄穹宝匣"
    (255, 1, 43, 77): WHITE,     # "云影币"
    (255, 28, 20, 102): WHITE,   # "黛玉髓"
    (255, 77, 61, 35): WHITE,    # HeroBox "崖影"/"+60"
    (255, 47, 40, 26): NAVY,     # "未找到" -> 通用深蓝(与同级文本一致)
    (255, 50, 50, 50): WHITE,    # 零宽占位金额文本
}

MAT_DEFAULT = "ab493b81edab6a7e75005a264e8edf1f"   # DroidSans SDF - Default.mat
MAT_BIGOUTLINE = "860e2a87b78f7813460dc141801f269f"
MAT_BIGOUTLINE_INNER = "7fe2df4ff89d91d68ab1681052cf4c90"
REWARD_NAMES = {"\u9EDB\u7389\u9AD3", "\u4E91\u5F71\u5E01", "\u7384\u7A79\u5B9D\u5323",
                "\u6C89\u5D16\u9524"}  # 黛玉髓/云影币/玄穹宝匣/沉崖锤

def rgba_int(v):
    return ((v >> 24) & 255, (v >> 16) & 255, (v >> 8) & 255, v & 255)

def fix_yaml_colors(path, swap_material_for_names=True):
    t = open(path, encoding="utf-8", errors="surrogateescape").read()
    docs = t.split("--- !u!114 &")
    changed = 0
    out = [docs[0]]
    for d in docs[1:]:
        orig = d
        m = re.search(r"m_fontColor32:\s*\n\s*serializedVersion: 2\s*\n\s*rgba: (\d+)", d)
        if m:
            key = rgba_int(int(m.group(1)))
            if key in COLOR_FIX:
                d = d[:m.start(1)] + str(COLOR_FIX[key]) + d[m.end(1):]
        if swap_material_for_names:
            tm = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', d)
            if tm:
                raw = tm.group(1)
                # 解码 \uXXXX 片段判断是否奖励名
                try:
                    dec = raw.encode("utf-8").decode("unicode_escape").encode("latin-1", "ignore").decode("utf-8", "ignore")
                except Exception:
                    dec = raw
                if any(n in dec for n in REWARD_NAMES):
                    d = re.sub(r"(m_sharedMaterial:\s*\{fileID:\s*\d+,\s*guid:\s*)[0-9a-f]{32}",
                               r"\g<1>" + MAT_DEFAULT, d)
        # 残留 BigOutline 材质一律换 Default (超粗描边导致粘连)
        d = d.replace(MAT_BIGOUTLINE, MAT_DEFAULT)
        if d != orig:
            changed += 1
        out.append(d)
    t2 = "--- !u!114 &".join(out)
    if changed:
        open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t2)
    print("%-28s fixed docs: %d" % (os.path.basename(path), changed))
    return changed

# 1) 场景 + 所有 UI prefab
targets = ["Assets/Scenes/Game.unity"]
uidir = "Assets/Resources/UI"
for f in sorted(os.listdir(uidir)):
    if f.endswith(".prefab"):
        targets.append(os.path.join(uidir, f))
total = 0
for p in targets:
    total += fix_yaml_colors(p)

# 2) 代码显示字符串: 红宝石不足 -> 黛玉髓不足 (仅字面量, 不动逻辑)
n_str = 0
for cs in ["Assets/Scripts/UIShopPanel.cs", "Assets/Scripts/UIChestBox.cs",
           "Assets/Scripts/UIMenuGameOverContinue.cs", "Assets/Scripts/UIShopPanelBoxChest.cs"]:
    t = open(cs, encoding="utf-8").read()
    t2 = t.replace('"红宝石不足"', '"黛玉髓不足"')
    if t2 != t:
        n_str += t.count('"红宝石不足"')
        open(cs, "w", encoding="utf-8", newline="").write(t2)
print("code strings 红宝石不足->黛玉髓不足:", n_str)
print("total yaml docs fixed:", total)
