# -*- coding: utf-8 -*-
"""批量修复 UI 文本可读性

对每个低于阈值的文本，按底色亮度调整文字颜色：
  - 浅底(lum>0.40) → 把文字压暗，直到对比度达标
  - 深底          → 把文字提亮，直到对比度达标
保持色相不变（红还是红，只是更深/更亮），不改变语义配色。

同时跳过描边层（名字是 Outline/Shadow 的白色文字层），避免破坏描边效果。

用法:
  python _jungle/fix_text.py --dry      # 只报告要改什么
  python _jungle/fix_text.py            # 实际写入
"""
import sys, os, re, io, colorsys, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uidump import load_blocks, field, unescape, ref, parse_color, parse_rgba32, hexs, lum, contrast
from scan_all import project_files, all_rows, analyze
from contrast_scan import guid_map
from matinfo import mat_map

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TARGET = 4.0          # 目标对比度
MIN_CR = 2.5          # 低于此值才修
SKIP_NAMES = {"Outline", "Shadow", "OutlineText", "ShadowText",
              "TextLargeOutlineShadow", "BigOutline", "BigOutlineShadow"}


def adjust(fg, bg, target=TARGET):
    """保持色相，调明度到对比度达标。

    同时试「压暗」和「提亮」两个方向，优先选饱和度损失小的那个——
    彩色文字压暗通常比提亮成白更能保住原配色。
    """
    r, g, b = fg[0], fg[1], fg[2]
    # 半透明文字在任何底色上都会被冲淡，优先恢复为不透明
    a = 1.0 if fg[3] < 0.9 else fg[3]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def try_dir(going_dark):
        # 先只动明度
        steps = [(v * (1 - i / 40.0)) if going_dark else (v + (1 - v) * i / 40.0) for i in range(1, 41)]
        for vv in steps:
            c = colorsys.hsv_to_rgb(h, s, vv)
            if contrast(c, bg) >= target:
                return (vv, s, 0.0)
        # 明度到头仍不够，再牺牲饱和度
        for i in range(1, 41):
            ss = s * (1 - i / 40.0)
            vv = 0.0 if going_dark else 1.0
            c = colorsys.hsv_to_rgb(h, ss, vv)
            if contrast(c, bg) >= target:
                return (vv, ss, s - ss)
        return None

    cands = []
    for going_dark in (True, False):
        res = try_dir(going_dark)
        if res:
            vv, ss, loss = res
            cands.append((loss, abs(vv - v), vv, ss, going_dark))

    if not cands:
        return ((1.0, 1.0, 1.0, a) if lum(bg) < 0.40 else (0.12, 0.09, 0.10, a))

    cands.sort(key=lambda t: (round(t[0], 2), t[1]))
    _, _, vv, ss, _ = cands[0]
    c = colorsys.hsv_to_rgb(h, ss, vv)

    # 近白色的文字压在浅底上，用暖深棕比中性灰更贴合木质 UI，也更像标题
    if s < 0.10 and lum(bg) > 0.40:
        warm = (0.286, 0.216, 0.184, a)     # #493729
        if contrast(warm, bg) >= target:
            return warm
    return (c[0], c[1], c[2], a)


def uint_from_rgba(c):
    r = max(0, min(255, int(round(c[0] * 255))))
    g = max(0, min(255, int(round(c[1] * 255))))
    b = max(0, min(255, int(round(c[2] * 255))))
    a = max(0, min(255, int(round(c[3] * 255))))
    return r | (g << 8) | (b << 16) | (a << 24)


def patch_file(path, plan, dry):
    """plan: [{'comp': compId, 'kind': TMP/Text, 'new': color}]"""
    src = io.open(path, encoding="utf-8", newline="").read()
    changed = 0
    for item in plan:
        cid = item["comp"]
        m = re.search(r"--- !u!114 &" + cid + r"\r?\n", src)
        if not m:
            continue
        start = m.end()
        nxt = src.find("\n--- !u!", start)
        end = nxt + 1 if nxt > 0 else len(src)
        seg = src[start:end]

        if item["kind"] == "TMP":
            n = item["new"]
            changed_here = False
            # m_fontColor 是权威值（OnEnable 时据此重算 m_fontColor32），两者都要写
            seg, k1 = re.subn(
                r"(m_fontColor:\s*\{r:\s*)[\d.eE+-]+(,\s*g:\s*)[\d.eE+-]+(,\s*b:\s*)[\d.eE+-]+(,\s*a:\s*)[\d.eE+-]+(,\s*\}|\})",
                lambda mm: mm.group(1) + "%.6g" % n[0] + mm.group(2) + "%.6g" % n[1]
                + mm.group(3) + "%.6g" % n[2] + mm.group(4) + "%.6g" % n[3] + mm.group(5),
                seg, count=1)
            changed_here |= bool(k1)
            seg, k2 = re.subn(r"(m_fontColor32:\s*\r?\n\s*serializedVersion:\s*\d+\s*\r?\n\s*rgba:\s*)\d+",
                              lambda mm: mm.group(1) + str(uint_from_rgba(n)), seg, count=1)
            changed_here |= bool(k2)
            if not changed_here:
                continue
            newseg = seg
        else:
            i = seg.find("m_Color")
            if i < 0:
                continue
            region = seg[i:]
            mm = re.search(
                r"m_Color:\s*\{r:\s*([\d.eE+-]+),\s*g:\s*([\d.eE+-]+),\s*b:\s*([\d.eE+-]+),\s*a:\s*([\d.eE+-]+)\}",
                region)
            if not mm:
                continue
            n = item["new"]
            rep = "m_Color: {r: %.6g, g: %.6g, b: %.6g, a: %.6g}" % (n[0], n[1], n[2], n[3])
            newseg = seg[:i] + region[:mm.start(0)] + rep + region[mm.end(0):]

        src = src[:start] + newseg + src[end:]
        changed += 1
    if changed and not dry:
        io.open(path, "w", encoding="utf-8", newline="").write(src)
    return changed


def main():
    dry = "--dry" in sys.argv
    th = MIN_CR
    for a in sys.argv[1:]:
        if a.startswith("--th="):
            th = float(a.split("=")[1])

    rows = [r for r in all_rows() if r["text"].strip()]
    bad = [r for r in rows if r["cr"] < th]

    # 按文件分组，跳过描边层
    plans = {}
    skipped = []
    for r in bad:
        name = r["path"].split("/")[-1]
        if name in SKIP_NAMES:
            skipped.append(r)
            continue
        new = adjust(r["fg"], r["bg"])
        plans.setdefault(r["file"], []).append({
            "comp": r["comp"], "kind": r["kind"], "new": new,
            "text": r["text"], "name": name,
            "old": r["fghex"], "newhex": hexs(new),
            "cr": r["cr"], "bghex": r["bghex"],
            "alpha": r["fg"][3],
        })

    total = 0
    for f, items in sorted(plans.items()):
        path = os.path.join(ROOT, f)
        print("### %s  (%d 处)" % (f, len(items)))
        for it in items:
            print("   %-16s %r  %s → %s   (底 %s, 原对比 %.2f)" % (
                it["name"], it["text"][:14], it["old"], it["newhex"], it["bghex"], it["cr"]))
        n = patch_file(path, items, dry)
        total += n
        print("   已应用 %d 处" % n if not dry else "   [dry] 待改 %d 处" % n)

    print()
    print("合计 %d 处；跳过描边层 %d 处" % (total, len(skipped)))
    if skipped:
        for r in skipped[:10]:
            print("   skip %r <- %s" % (r["text"][:14], r["path"].split("/")[-1]))


if __name__ == "__main__":
    main()
