# -*- coding: utf-8 -*-
"""御风跨越险途 — rename pass (single-pass regex, no cascading replacements).
master.bytes is a BinaryFormatter blob with length-prefixed TSV; never rewrite it.
  A) ConfigLoader.ConfigNameMap : raw name (in master.bytes) -> 御风 name (runtime remap)
  B) C# defaults + scene/prefab YAML texts + project config : old 乐捏 name -> 御风 name
"""
import re, os, json

ROOT = r"D:/unitystudy/project/小小RPG"

# ---- A: raw name in master.bytes -> new 御风 name ----
RAW_TO_NEW = {
    "提奥巴德": "云倾", "魔法弗雷德": "风朔",
    "魔法蘑菇": "岚菇", "毒蘑菇": "瘴纹菇", "木头": "古木卫", "橡果": "岩栗卫",
    "草莓": "赤晶莓", "骷髅": "白骨哨", "蜘蛛": "崖蛛", "幽灵": "雾灯魂",
    "眼球": "穹瞳", "鱼人": "云鲛", "水蛭": "噬风蛭", "火蜥蜴": "熔羽蜥",
    "青蛙": "鸣涧蛙", "蛇": "青鳞蚺", "龙": "苍冥蛟", "宝箱": "宝匣怪",
    "铁拳套": "流云拳套", "短柄斧": "裂岩斧", "钉头锤": "碎岳杵", "长矛": "穿云枪",
    "铁锤": "磐岳锤", "苦无": "影羽镖", "剑": "青岚剑", "斧": "开岳斧", "弓": "逐风弓",
    "金币": "云纹币", "红宝石": "青玉髓", "生命": "回风丹", "钥匙": "云纹钥", "炸弹": "裂石雷",
}

# ---- B: old 乐捏 theme name -> new 御风 theme name ----
OLD_TO_NEW = {
    "星石休闲历险": "御风跨越险途", "乐捏攻克难关": "御风跨越险途",
    "提奥巴德": "云倾", "魔法弗雷德": "风朔", "乐捏": "云倾", "捏霸": "风朔",
    "魔法森林": "青岩山脉", "捏乐竹林": "青岩山脉",
    "地牢": "鹰巢深窟", "玄铁地窟": "鹰巢深窟",
    "沼泽": "云涌泽", "迷雾泥沼": "云涌泽",
    "魔法蘑菇": "岚菇", "捏捏菇": "岚菇",
    "毒蘑菇": "瘴纹菇", "紫瘟菇": "瘴纹菇",
    "木头": "古木卫", "木墩怪": "古木卫",
    "橡果": "岩栗卫", "铁甲果": "岩栗卫",
    "草莓": "赤晶莓", "爆浆莓": "赤晶莓",
    "骷髅": "白骨哨", "白骨卫": "白骨哨",
    "蜘蛛": "崖蛛", "八足煞": "崖蛛",
    "幽灵": "雾灯魂", "灯笼鬼": "雾灯魂",
    "眼球": "穹瞳", "天眼怪": "穹瞳",
    "鱼人": "云鲛", "浪里鲛": "云鲛",
    "水蛭": "噬风蛭", "吮血虫": "噬风蛭",
    "火蜥蜴": "熔羽蜥", "焰尾蜥": "熔羽蜥",
    "青蛙": "鸣涧蛙", "鼓嘴蛙": "鸣涧蛙",
    "蛇": "青鳞蚺", "青鳞蛇": "青鳞蚺",
    "龙": "苍冥蛟", "烈焰蛟": "苍冥蛟",
    "宝箱": "宝匣怪", "福匣怪": "宝匣怪",
    "铁拳套": "流云拳套", "捏捏拳套": "流云拳套",
    "短柄斧": "裂岩斧", "疾风斧": "裂岩斧",
    "钉头锤": "碎岳杵", "震天杵": "碎岳杵",
    "长矛": "穿云枪", "破云矛": "穿云枪",
    "铁锤": "磐岳锤", "磐石锤": "磐岳锤",
    "苦无": "影羽镖", "影月镖": "影羽镖",
    "剑": "青岚剑", "青云剑": "青岚剑",
    "斧": "开岳斧", "开山斧": "开岳斧",
    "弓": "逐风弓", "追风弓": "逐风弓",
    "广告宝箱": "云锦宝匣", "惊喜福袋": "云锦宝匣",
    "免费宝箱": "每日锦匣", "每日福袋": "每日锦匣",
    "高级宝箱": "鎏云宝匣", "鎏金宝匣": "鎏云宝匣",
    "皇家宝箱": "苍穹宝匣", "皇家宝匣": "苍穹宝匣",
    "金币": "云纹币", "捏捏币": "云纹币",
    "红宝石": "青玉髓", "赤玉珠": "青玉髓",
    "生命": "回风丹", "续命丹": "回风丹",
    "钥匙": "云纹钥", "玄铁钥": "云纹钥",
    "炸弹": "裂石雷", "震天炮": "裂石雷",
}

def esc(s):
    return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in s)

def build_regex(d):
    """single-pass regex: longest keys first, so no cascading."""
    keys = sorted(d, key=lambda k: -len(k))
    return re.compile("|".join(re.escape(k) for k in keys)), d

RX, _ = build_regex(OLD_TO_NEW)
RX_ESC, _ = build_regex({esc(k): esc(v) for k, v in OLD_TO_NEW.items()})

def single_pass(text, pattern, mapping):
    return pattern.sub(lambda m: mapping[m.group(0)], text)

def patch_configloader():
    p = os.path.join(ROOT, "Assets/Scripts/ConfigLoader.cs")
    t = open(p, encoding="utf-8").read()
    start = t.index("private static readonly Dictionary<string, string> ConfigNameMap")
    brace = t.index("{", start)
    depth = 0; end = None
    for i in range(brace, len(t)):
        if t[i] == "{": depth += 1
        elif t[i] == "}":
            depth -= 1
            if depth == 0: end = i; break
    body = t[brace+1:end]
    comments = [ln.strip() for ln in body.splitlines() if ln.strip().startswith("//")]
    new_lines = ['\t\t{ "%s", "%s" },' % (raw, new) for raw, new in sorted(RAW_TO_NEW.items(), key=lambda kv: -len(kv[0]))]
    head = "\n".join("// " + c.lstrip("/ ").strip() for c in comments)
    new_body = "\n" + (head + "\n" if head else "") + "\n".join(new_lines) + "\n\t"
    t2 = t[:brace+1] + new_body + t[end:]
    t2 = t2.replace("主题更名「乐捏攻克难关」", "主题更名「御风跨越险途」")
    if t2 != t:
        open(p, "w", encoding="utf-8", newline="").write(t2)
        print("patched ConfigLoader.ConfigNameMap: %d entries" % len(RAW_TO_NEW))

CS_FILES = [
    "Assets/Scripts/HeroConfigs.cs", "Assets/Scripts/MonsterConfigs.cs",
    "Assets/Scripts/WorldConfigs.cs", "Assets/Scripts/WeaponConfigs.cs",
    "Assets/Scripts/ChestConfigs.cs", "Assets/Scripts/LootConfigs.cs",
    "Assets/Scripts/UIMenuSettingsPanel.cs",
]
YAML_FILES = [
    "Assets/Scenes/Game.unity", "Assets/Scenes/Boot.unity",
    "Assets/Resources/BarHeroCanvas.prefab", "Assets/Resources/UI/HeroBox.prefab",
    "Assets/Resources/UI/RewardsPanel.prefab", "Assets/Resources/UI/WorldPage.prefab",
    "Assets/Resources/UI/WorldPage1.prefab",
]

LEVEL_RX = re.compile(r"第(\d+)关")
ROUND_RX = re.compile(r"第(\d+)回合")
TRIAL_RX = re.compile(r"试炼(\d+)")

def apply_plain(path):
    t = open(path, encoding="utf-8", errors="surrogateescape").read()
    orig = t
    t = single_pass(t, RX, OLD_TO_NEW)
    t = LEVEL_RX.sub(r"险途\1", t)
    t = ROUND_RX.sub(r"回合 \1", t)
    t = TRIAL_RX.sub(r"险途\1", t)
    if t != orig:
        open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t)
        return True
    return False

ESC_MAP = {esc(k): esc(v) for k, v in OLD_TO_NEW.items()}

def apply_yaml(path):
    t = open(path, encoding="utf-8", errors="surrogateescape").read()
    orig = t
    t = single_pass(t, RX_ESC, ESC_MAP)
    t = single_pass(t, RX, OLD_TO_NEW)  # raw too
    t = LEVEL_RX.sub(r"险途\1", t)
    t = ROUND_RX.sub(r"回合 \1", t)
    t = TRIAL_RX.sub(r"险途\1", t)
    if t != orig:
        open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t)
        return True
    return False

def patch_project():
    p = os.path.join(ROOT, "ProjectSettings/ProjectSettings.asset")
    t = open(p, encoding="utf-8", errors="surrogateescape").read()
    orig = t
    t = single_pass(t, RX_ESC, ESC_MAP)
    t = single_pass(t, RX, OLD_TO_NEW)
    if t != orig:
        open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t)
        print("patched ProjectSettings.asset")
    p2 = os.path.join(ROOT, "project.config.json")
    cfg = json.load(open(p2, encoding="utf-8"))
    if cfg.get("projectname") != "御风跨越险途":
        cfg["projectname"] = "御风跨越险途"
        open(p2, "w", encoding="utf-8", newline="\n").write(json.dumps(cfg, ensure_ascii=False, indent=2))
        print("patched project.config.json")
    p3 = os.path.join(ROOT, "game.json")
    if os.path.exists(p3):
        t3 = open(p3, encoding="utf-8").read()
        t4 = single_pass(t3, RX, OLD_TO_NEW)
        if t3 != t4:
            open(p3, "w", encoding="utf-8", newline="").write(t4)
            print("patched game.json")

def main():
    patch_configloader()
    n = 0
    for f in CS_FILES:
        if apply_plain(os.path.join(ROOT, f)): print("patched", f); n += 1
    for f in YAML_FILES:
        if apply_yaml(os.path.join(ROOT, f)): print("patched", f); n += 1
    patch_project()
    print("total text files patched:", n)

if __name__ == "__main__":
    main()
