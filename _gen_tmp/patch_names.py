# -*- coding: utf-8 -*-
"""Replace game/hero/monster/item/weapon/world/chest/level names across
master.bytes (TSV-embedded), C# config defaults, scene/prefab texts,
project config and Unity product settings."""
import re, os, json

ROOT = r"D:/unitystudy/project/小小RPG"

# old -> new  (order matters: longest first)
NAMES = {
    # hero / npc
    "提奥巴德": "乐捏",
    "魔法弗雷德": "捏霸",
    # game name
    "星石休闲历险": "乐捏攻克难关",
    # worlds
    "魔法森林": "捏乐竹林",
    "地牢": "玄铁地窟",
    "沼泽": "迷雾泥沼",
    # monsters
    "魔法蘑菇": "捏捏菇", "毒蘑菇": "紫瘟菇", "木头": "木墩怪", "橡果": "铁甲果",
    "草莓": "爆浆莓", "骷髅": "白骨卫", "蜘蛛": "八足煞", "幽灵": "灯笼鬼",
    "眼球": "天眼怪", "鱼人": "浪里鲛", "水蛭": "吮血虫", "火蜥蜴": "焰尾蜥",
    "青蛙": "鼓嘴蛙", "蛇": "青鳞蛇", "龙": "烈焰蛟",
    "宝箱": "福匣怪",
    # weapons
    "铁拳套": "捏捏拳套", "短柄斧": "疾风斧", "钉头锤": "震天杵", "长矛": "破云矛",
    "铁锤": "磐石锤", "苦无": "影月镖", "剑": "青云剑", "斧": "开山斧",
    "弓": "追风弓",
    # chests
    "广告宝箱": "惊喜福袋", "免费宝箱": "每日福袋", "高级宝箱": "鎏金宝匣",
    "皇家宝箱": "皇家宝匣",
    # items / loot
    "金币": "捏捏币", "红宝石": "赤玉珠", "生命": "续命丹", "钥匙": "玄铁钥", "炸弹": "震天炮",
}

def esc(s):
    return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in s)

def patch_master():
    p = os.path.join(ROOT, "Assets/Resources/configs/master.bytes")
    data = open(p, "rb").read()
    text = data.decode("utf-8", errors="surrogateescape")
    items = sorted(NAMES.items(), key=lambda kv: -len(kv[0]))
    counts = {}
    for old, new in items:
        counts[old] = text.count(old)
        text = text.replace(old, new)
    open(p, "wb").write(text.encode("utf-8", errors="surrogateescape"))
    for k, v in counts.items():
        if v:
            print("master.bytes:", k, "->", NAMES[k], "x", v)

def patch_cs():
    files = [
        "Assets/Scripts/HeroConfigs.cs",
        "Assets/Scripts/MonsterConfigs.cs",
        "Assets/Scripts/WorldConfigs.cs",
        "Assets/Scripts/WeaponConfigs.cs",
        "Assets/Scripts/ChestConfigs.cs",
        "Assets/Scripts/LootConfigs.cs",
        "Assets/Scripts/UIMenuSettingsPanel.cs",
    ]
    items = sorted(NAMES.items(), key=lambda kv: -len(kv[0]))
    for f in files:
        p = os.path.join(ROOT, f)
        t = open(p, encoding="utf-8").read()
        orig = t
        for old, new in items:
            t = t.replace(old, new)
        # level titles 第N关 -> 试炼N
        t = re.sub(r"第(\d+)关", r"试炼\1", t)
        if t != orig:
            open(p, "w", encoding="utf-8", newline="").write(t)
            print("patched", f)

def patch_yaml_texts():
    """scene/prefab texts are stored with \\uXXXX escapes; replace escaped forms"""
    files = [
        "Assets/Scenes/Game.unity",
        "Assets/Resources/BarHeroCanvas.prefab",
        "Assets/Resources/UI/HeroBox.prefab",
    ]
    items = sorted(NAMES.items(), key=lambda kv: -len(kv[0]))
    for f in files:
        p = os.path.join(ROOT, f)
        t = open(p, encoding="utf-8", errors="surrogateescape").read()
        orig = t
        for old, new in items:
            t = t.replace(esc(old), esc(new))
        # round text 第N回合 -> 回合 N
        t = re.sub(esc("第") + r"(\\u\w{4})*", t and t, 0) if False else t
        t = re.sub(r"(%s)(\\u0030|0|\\u0031|1|\\u0032|2)*" % re.escape(esc("第")), t and "", 0) if False else t
        if t != orig:
            open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t)
            print("patched", f)

def patch_round_and_level_scene_texts():
    """第N回合 -> 回合 N, 第N关 -> 试炼 N in scene YAML (decode m_text values)"""
    p = os.path.join(ROOT, "Assets/Scenes/Game.unity")
    t = open(p, encoding="utf-8", errors="surrogateescape").read()

    def dec(s):
        return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)

    def re_enc(s):
        return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in s)

    def sub_text(m):
        raw = m.group(1)
        d = dec(raw)
        d2 = re.sub(r"第(\d+)回合", r"回合 \1", d)
        d2 = re.sub(r"第(\d+)关", r"试炼 \1", d2)
        if d2 != d:
            return 'm_text: "' + re_enc(d2) + '"'
        return m.group(0)

    t2 = re.sub(r'm_text: "(.*?)"', sub_text, t)
    if t2 != t:
        open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t2)
        print("patched round/level texts in Game.unity")

def patch_project_settings():
    # ProjectSettings.asset productName is escaped
    p = os.path.join(ROOT, "ProjectSettings/ProjectSettings.asset")
    t = open(p, encoding="utf-8", errors="surrogateescape").read()
    t2 = t.replace(esc("星石休闲历险"), esc("乐捏攻克难关"))
    if t2 != t:
        open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(t2)
        print("patched ProjectSettings productName")

def patch_project_config():
    p = os.path.join(ROOT, "project.config.json")
    cfg = json.load(open(p, encoding="utf-8"))
    if cfg.get("projectname") != "乐捏攻克难关":
        cfg["projectname"] = "乐捏攻克难关"
        open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(cfg, ensure_ascii=False, indent=2))
        print("patched project.config.json")

def verify():
    print("--- verify scene texts ---")
    t = open(os.path.join(ROOT, "Assets/Scenes/Game.unity"), encoding="utf-8", errors="surrogateescape").read()
    seen = set()
    for m in re.findall(r'm_text: "(.*?)"', t):
        d = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda mm: chr(int(mm.group(1), 16)), m)
        if d not in seen:
            seen.add(d)
    for k in ["乐捏", "捏霸", "乐捏攻克难关", "捏捏币", "赤玉珠", "皇家宝匣", "试炼"]:
        found = any(k in d for d in seen)
        print(k, "OK" if found else "MISSING")
    leftover = [d for d in seen if any(o in d for o in ["提奥巴德", "魔法弗雷德", "星石休闲历险", "金币", "红宝石", "皇家宝箱", "第1回合", "第1关"])]
    print("leftover old names:", leftover if leftover else "none")

if __name__ == "__main__":
    patch_master()
    patch_cs()
    patch_yaml_texts()
    patch_round_and_level_scene_texts()
    patch_project_settings()
    patch_project_config()
    verify()
