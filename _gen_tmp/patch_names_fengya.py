# -*- coding: utf-8 -*-
"""风崖追逐云影 — rename pass (single-pass regex, no cascading replacements).
master.bytes is a BinaryFormatter blob with length-prefixed TSV; never rewrite it.
  A) ConfigLoader.ConfigNameMap : raw name (in master.bytes) -> 风崖 name (runtime remap)
  B) C# defaults + scene/prefab YAML texts + project config : old 御风 name -> 风崖 name
"""
import re, os, json

ROOT = r"D:/unitystudy/project/小小RPG"

# ---- A: raw name in master.bytes -> new 风崖 name ----
# key MUST stay the raw master.bytes name. single-char keys (剑/斧/弓/龙/蛇)
# are written last (sorted by -len) so the runtime Replace can't cascade.
RAW_TO_NEW = {
    "提奥巴德": "崖影", "魔法弗雷德": "云逐",
    "魔法蘑菇": "影菇", "毒蘑菇": "瘴影菇", "木头": "崖木卫", "橡果": "云栗卫",
    "草莓": "赤霞莓", "骷髅": "雾骨哨", "蜘蛛": "云崖蛛", "幽灵": "影灯魂",
    "眼球": "云穹瞳", "鱼人": "影鲛", "水蛭": "噬云蛭", "火蜥蜴": "焰影蜥",
    "青蛙": "云涧蛙", "蛇": "黛鳞蚺", "龙": "玄云蛟", "宝箱": "云影匣",
    "铁拳套": "逐影拳套", "短柄斧": "断崖斧", "钉头锤": "碎云杵", "长矛": "贯云枪",
    "铁锤": "沉崖锤", "苦无": "幻影镖", "剑": "黛青剑", "斧": "开云斧", "弓": "追影弓",
    "金币": "云影币", "红宝石": "黛玉髓", "生命": "回云丹", "钥匙": "云影钥", "炸弹": "裂崖雷",
}

# ---- B: old 御风 theme name -> new 风崖 theme name (CS/YAML/config text) ----
OLD_TO_NEW = {
    "御风跨越险途": "风崖追逐云影", "星石休闲历险": "风崖追逐云影",
    "乐捏攻克难关": "风崖追逐云影",
    "云倾": "崖影", "提奥巴德": "崖影", "乐捏": "崖影",
    "风朔": "云逐", "魔法弗雷德": "云逐", "捏霸": "云逐",
    "青岩山脉": "黛青云崖", "魔法森林": "黛青云崖", "捏乐竹林": "黛青云崖",
    "鹰巢深窟": "悬空栈道", "地牢": "悬空栈道", "玄铁地窟": "悬空栈道",
    "云涌泽": "翻涌云海", "沼泽": "翻涌云海", "迷雾泥沼": "翻涌云海",
    "岚菇": "影菇", "魔法蘑菇": "影菇", "捏捏菇": "影菇",
    "瘴纹菇": "瘴影菇", "毒蘑菇": "瘴影菇", "紫瘟菇": "瘴影菇",
    "古木卫": "崖木卫", "木头": "崖木卫", "木墩怪": "崖木卫",
    "岩栗卫": "云栗卫", "橡果": "云栗卫", "铁甲果": "云栗卫",
    "赤晶莓": "赤霞莓", "草莓": "赤霞莓", "爆浆莓": "赤霞莓",
    "白骨哨": "雾骨哨", "骷髅": "雾骨哨", "白骨卫": "雾骨哨",
    "崖蛛": "云崖蛛", "蜘蛛": "云崖蛛", "八足煞": "云崖蛛",
    "雾灯魂": "影灯魂", "幽灵": "影灯魂", "灯笼鬼": "影灯魂",
    "穹瞳": "云穹瞳", "眼球": "云穹瞳", "天眼怪": "云穹瞳",
    "云鲛": "影鲛", "鱼人": "影鲛", "浪里鲛": "影鲛",
    "噬风蛭": "噬云蛭", "水蛭": "噬云蛭", "吮血虫": "噬云蛭",
    "熔羽蜥": "焰影蜥", "火蜥蜴": "焰影蜥", "焰尾蜥": "焰影蜥",
    "鸣涧蛙": "云涧蛙", "青蛙": "云涧蛙", "鼓嘴蛙": "云涧蛙",
    "青鳞蚺": "黛鳞蚺", "蛇": "黛鳞蚺", "青鳞蛇": "黛鳞蚺",
    "苍冥蛟": "玄云蛟", "龙": "玄云蛟", "烈焰蛟": "玄云蛟",
    "宝匣怪": "云影匣", "宝箱": "云影匣", "福匣怪": "云影匣",
    "流云拳套": "逐影拳套", "铁拳套": "逐影拳套", "捏捏拳套": "逐影拳套",
    "裂岩斧": "断崖斧", "短柄斧": "断崖斧", "疾风斧": "断崖斧",
    "碎岳杵": "碎云杵", "钉头锤": "碎云杵", "震天杵": "碎云杵",
    "穿云枪": "贯云枪", "长矛": "贯云枪", "破云矛": "贯云枪",
    "磐岳锤": "沉崖锤", "铁锤": "沉崖锤", "磐石锤": "沉崖锤",
    "影羽镖": "幻影镖", "苦无": "幻影镖", "影月镖": "幻影镖",
    "青岚剑": "黛青剑", "剑": "黛青剑", "青云剑": "黛青剑",
    "开岳斧": "开云斧", "斧": "开云斧", "开山斧": "开云斧",
    "逐风弓": "追影弓", "弓": "追影弓", "追风弓": "追影弓",
    "云锦宝匣": "云霞宝匣", "广告宝箱": "云霞宝匣", "惊喜福袋": "云霞宝匣",
    "每日锦匣": "每日云匣", "免费宝箱": "每日云匣", "每日福袋": "每日云匣",
    "鎏云宝匣": "鎏影宝匣", "高级宝箱": "鎏影宝匣", "鎏金宝匣": "鎏影宝匣",
    "苍穹宝匣": "玄穹宝匣", "皇家宝箱": "玄穹宝匣", "皇家宝匣": "玄穹宝匣",
    "云纹币": "云影币", "金币": "云影币", "捏捏币": "云影币",
    "青玉髓": "黛玉髓", "红宝石": "黛玉髓", "赤玉珠": "黛玉髓",
    "回风丹": "回云丹", "生命": "回云丹", "续命丹": "回云丹",
    "云纹钥": "云影钥", "钥匙": "云影钥", "玄铁钥": "云影钥",
    "裂石雷": "裂崖雷", "炸弹": "裂崖雷", "震天炮": "裂崖雷",
}

def esc(s):
    return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in s)

def build_regex(d):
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
    t2 = t2.replace("主题更名「御风跨越险途」", "主题更名「风崖追逐云影」")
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
TRIAL_RX = re.compile(r"(?:险途|试炼|云阶)(\d+)")

def apply_plain(path):
    t = open(path, encoding="utf-8", errors="surrogateescape").read()
    orig = t
    t = single_pass(t, RX, OLD_TO_NEW)
    t = LEVEL_RX.sub(r"云阶\1", t)
    t = ROUND_RX.sub(r"回合 \1", t)
    t = TRIAL_RX.sub(r"云阶\1", t)
    if t != orig:
        open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t)
        return True
    return False

ESC_MAP = {esc(k): esc(v) for k, v in OLD_TO_NEW.items()}

def apply_yaml(path):
    t = open(path, encoding="utf-8", errors="surrogateescape").read()
    orig = t
    t = single_pass(t, RX_ESC, ESC_MAP)
    t = single_pass(t, RX, OLD_TO_NEW)
    t = LEVEL_RX.sub(r"云阶\1", t)
    t = ROUND_RX.sub(r"回合 \1", t)
    t = TRIAL_RX.sub(r"云阶\1", t)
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
    if cfg.get("projectname") != "风崖追逐云影":
        cfg["projectname"] = "风崖追逐云影"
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
