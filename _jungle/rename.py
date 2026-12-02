# -*- coding: utf-8 -*-
"""丛林闯关奇遇 —— 游戏名与名词替换。

三种目标：
  1. master.bytes（BinaryFormatter 内嵌 TSV）：只做**等字节长度**替换，
     长度不变 => 7 位变长前缀不变 => 反序列化绝对安全。
  2. C# 源码：UTF-8 直接替换。
  3. 场景/预制体/ProjectSettings：同时替换原文与 \\uXXXX 转义形式。
"""
import os, re, sys, json

ROOT = r"D:/unitystudy/project/小小RPG"

# ---- 顺序敏感：先长后短，先特例后通例
RULES = [
    # 武器（先处理带前缀的复合词）
    ("短柄斧", "小砍刀"),
    ("铁拳套", "藤护手"),
    ("钉头锤", "狼牙棒"),
    ("铁锤", "木槌"),
    ("长矛", "标枪"),
    ("苦无", "吹箭"),
    # 主角 / 占位名
    ("卡林德尔", "森野行者"),
    ("提奥巴德", "雨林游侠"),
    ("魔法弗雷德", "丛林巫祝"),
    ("多米尼克·哈梅林-布莱斯", "丛林工坊"),
    # 怪物
    ("幽光蘑菇", "荧光蕈菇"),
    ("老木影怪", "朽木树妖"),
    ("橡果精灵", "松果精怪"),
    ("红莓小怪", "野莓刺球"),
    ("青火巨龙", "翠鳞飞蜥"),
    ("灰白死灵", "白骨藤尸"),
    ("月光蛇", "青藤蛇"),
    ("暗影毒蛛", "密林毒蛛"),
    ("林间幽灵", "雾隐猿灵"),
    ("望月之眼", "独眼蟾王"),
    ("池沼鱼人", "泥沼蜥人"),
    ("暗泽水蛭", "嗜血蚂蟥"),
    ("幽毒蘑菇", "腐毒孢菇"),
    ("烈火蜥蜴", "焰尾守宫"),
    ("池边青蛙", "鸣泉树蛙"),
    # 货币 / 道具
    ("红宝石", "琥珀珠"),
    ("金币", "果核"),
    ("英雄生命", "英雄气血"),
    ("生命", "活力"),
    ("钥匙", "藤钥"),
    ("皇家宝箱", "翡翠宝匣"),
    # 单字武器（最后）
    ("剑", "刀"),
    ("弓", "弩"),
    ("斧", "镰"),
    # 世界 / 关卡
    ("世界", "秘境"),
    ("第1回合", "第1轮"),
    ("第1关", "试炼1"),
    # 游戏名
    ("星石休闲历险", "丛林闯关奇遇"),
    ("闯越奇境解锁征途", "丛林闯关奇遇"),
    ("闯越奇境", "丛林闯关奇遇"),
]

LEVEL_TMPL = re.compile(r"第(\d+)关")


def esc(s):
    return "".join("\\u%04X" % ord(c) if ord(c) > 127 else c for c in s)


def apply_text(t):
    for a, b in RULES:
        t = t.replace(a, b)
    t = LEVEL_TMPL.sub(lambda m: "试炼" + m.group(1), t)
    return t


def atomic_write(path, data, mode="w"):
    tmp = path + ".tmp"
    if "b" in mode:
        with open(tmp, mode) as f:
            f.write(data)
    else:
        with open(tmp, mode, encoding="utf-8", newline="") as f:
            f.write(data)
    os.replace(tmp, path)


def do_master():
    p = os.path.join(ROOT, "Assets", "Resources", "configs", "master.bytes")
    raw = open(p, "rb").read()
    before = len(raw)
    changed = 0
    for a, b in RULES:
        ab, bb = a.encode("utf-8"), b.encode("utf-8")
        if len(ab) != len(bb):
            print(f"  ! 长度不等，跳过二进制替换: {a}->{b} ({len(ab)}!= {len(bb)})")
            continue
        n = raw.count(ab)
        if n:
            raw = raw.replace(ab, bb)
            changed += n
    assert len(raw) == before, "master.bytes 长度变化了，拒绝写入"
    if changed:
        open(os.path.join(ROOT, "_jungle", "master.bytes.bak"), "wb").write(
            open(p, "rb").read())
        atomic_write(p, raw, "wb")
    print(f"master.bytes: 替换 {changed} 处, 长度 {before} 不变")


def do_cs():
    total = 0
    for dp, dn, fn in os.walk(os.path.join(ROOT, "Assets")):
        for f in fn:
            if not f.endswith(".cs"):
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            if not any(a in t for a in ("卡林德尔", "金币", "红宝石", "铁锤", "第1关")) and "关\"" not in t:
                pass
            nt = apply_text(t)
            if nt != t:
                atomic_write(p, nt)
                total += 1
    print("C# 文件修改:", total)


def do_yaml():
    total = 0
    for dp, dn, fn in os.walk(os.path.join(ROOT, "Assets")):
        for f in fn:
            if not f.endswith((".unity", ".prefab")):
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            nt = apply_text(t)
            # 转义形式
            for a, b in RULES:
                ea, eb = esc(a), esc(b)
                if ea != a:
                    nt = nt.replace(ea, eb)
            # 转义形式的第N关
            def repl_esc(m):
                return esc("试炼" + m.group(1))
            nt = re.sub(r"\\u7B2C(\d+)\\u5173", repl_esc, nt)
            if nt != t:
                atomic_write(p, nt)
                total += 1
    print("场景/预制体修改:", total)


def do_project():
    # ProjectSettings
    p = os.path.join(ROOT, "ProjectSettings", "ProjectSettings.asset")
    t = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"productName: (.*)", t)
    if m:
        old = m.group(1).strip()
        t = t.replace("productName: " + old, 'productName: "' + esc("丛林闯关奇遇") + '"')
        atomic_write(p, t)
        print("productName:", esc("丛林闯关奇遇"))
    # project.config.json
    for rel in ["project.config.json", "tt-minigame/tt-minigame/project.config.json"]:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf-8"))
        d["projectname"] = "丛林闯关奇遇"
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(rel, "-> 丛林闯关奇遇")


if __name__ == "__main__":
    do_master()
    do_cs()
    do_yaml()
    do_project()
