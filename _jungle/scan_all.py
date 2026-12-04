# -*- coding: utf-8 -*-
"""全项目 UI 文本可读性体检

遍历 Assets 下所有 .prefab / .unity，解析每个文本节点的：
  文字内容、字号、颜色、最近一层底图（贴图平均色）、WCAG 对比度

用法:
  python _jungle/scan_all.py                 # 全量扫描，打印汇总 + 问题清单
  python _jungle/scan_all.py --th=3          # 自定义阈值
  python _jungle/scan_all.py --only=ShopBox  # 只看文件名匹配的
"""
import sys, os, re, glob, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uidump import load_blocks, field, unescape, ref, parse_color, parse_rgba32, hexs, contrast
from contrast_scan import guid_map, sprite_avg_color
from matinfo import mat_map

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def analyze(path, gm, mm=None):
    """返回该文件中所有文本节点信息"""
    if mm is None:
        mm = mat_map()
    B = load_blocks(path)
    go, tr, comp = {}, {}, {}
    for fid, (cls, body) in B.items():
        if cls == 1:
            go[fid] = {
                "name": unescape(field(body, "m_Name")),
                "active": field(body, "m_IsActive") == "1",
            }
            comp[fid] = re.findall(r"component: \{fileID: (\d+)\}", body)
        elif cls in (4, 224):
            i, j = body.find("m_Children"), body.find("m_Father")
            kids = []
            if i >= 0:
                seg = body[i:j] if j > i else body[i:]
                kids = [str(x) for x in re.findall(r"fileID:\s*(-?\d+)", seg)]
                kids = [k for k in kids if k != "0"]
            tr[fid] = (str(ref(field(body, "m_GameObject"))),
                       str(ref(field(body, "m_Father"))),
                       kids)

    info = {}
    for gid, cl in comp.items():
        d = {"text": None, "size": None, "color": None, "sprite": None,
             "comp": None, "kind": None, "style": None,
             "outline": None, "bold": False}
        for c in cl:
            if c not in B:
                continue
            cls, body = B[c]
            if cls != 114:
                continue
            if "m_fontSize" in body:
                t = re.search(r'm_text:\s*"((?:[^"\\]|\\.)*)"', body)
                d["text"] = unescape(t.group(1)) if t else ""
                fs = field(body, "m_fontSize")
                d["size"] = float(fs) if fs else None
                d["color"] = parse_rgba32(body[body.find("m_fontColor32"):]) if "m_fontColor32" in body else None
                d["comp"] = c
                d["kind"] = "TMP"
                d["bold"] = field(body, "m_fontStyle") == "1"
                d["autoSize"] = field(body, "m_enableAutoSizing") == "1"
                mat = re.search(r"m_sharedMaterial: \{fileID: -?\d+, guid: ([0-9a-f]{32})", body)
                if mat and mat.group(1) in mm:
                    d["outline"] = mm[mat.group(1)]
            elif "m_FontSize" in body:
                t = re.search(r'm_Text:\s*"((?:[^"\\]|\\.)*)"', body)
                d["text"] = unescape(t.group(1)) if t else ""
                fs = field(body, "m_FontSize")
                d["size"] = float(fs) if fs else None
                d["color"] = parse_color(body, "m_Color")
                d["comp"] = c
                d["kind"] = "Text"
                # legacy Text 的描边来自独立的 Outline/Shadow 组件
                for c2 in cl:
                    if c2 not in B:
                        continue
                    cls2, b2 = B[c2]
                    if cls2 == 114 and "m_EffectColor" in b2:
                        ec = parse_color(b2, "m_EffectColor")
                        ed = re.search(r"m_EffectDistance: \{x: ([\d.-]+), y: ([\d.-]+)\}", b2)
                        dist = abs(float(ed.group(1))) if ed else 0
                        if ec and dist > 0.5:
                            d["outline"] = {"w": min(1.0, dist / 4.0), "oc": ec,
                                            "fc": (1, 1, 1, 1), "name": "Effect"}
            elif "m_Sprite" in body:
                sp = re.search(r"m_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})", body)
                if sp and sp.group(1) in gm:
                    col = parse_color(body, "m_Color") or (1, 1, 1, 1)
                    if col[3] > 0.9:
                        d["sprite"] = gm[sp.group(1)]
                        d["tint"] = col
        info[gid] = d

    # 父子关系
    parent, kids_of = {}, {}
    for tid, (g, f, kids) in tr.items():
        kids_of[tid] = kids
        for k in kids:
            parent[k] = tid

    # gid -> tid
    tid_of = {}
    for tid, (g, f, kids) in tr.items():
        tid_of.setdefault(g, tid)

    roots = [t for t, v in tr.items() if v[1] == "0"]
    rows = []

    def sprite_col(d):
        c = sprite_avg_color(d["sprite"])
        if not c:
            return None
        tint = d.get("tint") or (1, 1, 1, 1)
        return (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2], 1.0)

    def walk(tid, bg, bgname, names, act):
        v = tr[tid]
        gid = v[0]
        g = go.get(gid, {"name": "?", "active": True})
        act = act and g["active"]
        names = names + [g["name"]]
        d = info.get(gid, {})

        if d.get("sprite"):
            c = sprite_col(d)
            if c:
                bg, bgname = c, os.path.basename(d["sprite"])

        if d.get("text") and d["text"].strip() and bg:
            fg = d["color"] or (1, 1, 1, 1)
            a = fg[3]
            eff = (fg[0] * a + bg[0] * (1 - a),
                   fg[1] * a + bg[1] * (1 - a),
                   fg[2] * a + bg[2] * (1 - a), 1.0) if a < 1 else fg
            cr_text = contrast(eff, bg)

            # 描边能提供额外可读性：细边只给轮廓，粗边接近实心
            cr_out = 0.0
            ol = d.get("outline")
            if ol and ol["w"] >= 0.06 and ol["oc"][3] >= 0.35:
                oc = ol["oc"]
                oa = oc[3]
                oe = (oc[0] * oa + bg[0] * (1 - oa),
                      oc[1] * oa + bg[1] * (1 - oa),
                      oc[2] * oa + bg[2] * (1 - oa), 1.0)
                cr_out = contrast(oe, bg) * min(1.0, 0.55 + ol["w"] * 1.2)

            cr = max(cr_text, cr_out)
            rows.append({
                "file": os.path.relpath(path, ROOT).replace("\\", "/"),
                "path": "/".join(names),
                "text": d["text"].replace("\n", " "),
                "size": d["size"],
                "fg": fg,
                "fghex": hexs(fg),
                "bg": bg,
                "bghex": hexs(bg),
                "sprite": bgname,
                "cr": cr,
                "cr_text": cr_text,
                "cr_out": cr_out,
                "outline": ol["name"] if ol else "",
                "ow": ol["w"] if ol else 0,
                "active": act,
                "kind": d["kind"],
                "go": gid,
                "comp": d["comp"],
            })

        run_bg, run_name = bg, bgname
        for k in kids_of.get(tid, []):
            if k in tr:
                walk(k, run_bg, run_name, names, act)
                kd = info.get(tr[k][0], {})
                if kd.get("sprite"):
                    c = sprite_col(kd)
                    if c:
                        run_bg, run_name = c, os.path.basename(kd["sprite"])

    for r in roots:
        if r in tr:
            walk(r, (0.5, 0.5, 0.5, 1), "default", [], True)
    return rows


def project_files(only=None):
    out = []
    for pat in ("Assets/**/*.prefab", "Assets/**/*.unity"):
        for p in glob.glob(os.path.join(ROOT, pat), recursive=True):
            if only and only.lower() not in os.path.basename(p).lower():
                continue
            out.append(p)
    return sorted(out)


def main():
    th = 3.0
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--th="):
            th = float(a.split("=")[1])
        if a.startswith("--only="):
            only = a.split("=")[1]

    gm = guid_map()
    mm = mat_map()
    files = project_files(only)
    all_rows, failed = [], []
    for p in files:
        try:
            rows = analyze(p, gm, mm)
        except Exception as e:
            failed.append((p, str(e)))
            continue
        all_rows.extend(rows)

    live = [r for r in all_rows if r["active"] and r["text"].strip()]
    bad = sorted([r for r in live if r["cr"] < th], key=lambda r: r["cr"])

    print("扫描文件: %d   文本节点: %d   可见且低对比(<%.1f): %d" % (
        len(files), len(live), th, len(bad)))
    print("（已计入描边：cr = max(填充对比, 描边对比×宽度折扣)）")
    if failed:
        print("解析失败 %d 个: %s" % (len(failed), failed[:3]))
    print()

    by_file = {}
    for r in bad:
        by_file.setdefault(r["file"], []).append(r)
    for f in sorted(by_file, key=lambda k: -len(by_file[k])):
        rs = by_file[f]
        print("### %s  (%d 处)" % (f, len(rs)))
        for r in rs[:40]:
            print("   %.2f (fill %.2f / out %.2f)  %-8s size=%-4s %-14s %r  <- %s" % (
                r["cr"], r["cr_text"], r["cr_out"], r["fghex"], r["size"],
                r["sprite"][:14], r["text"][:18], r["path"].split("/")[-1]))
        if len(rs) > 40:
            print("   ... 另有 %d 处" % (len(rs) - 40))
        print()

    json.dump([{k: (v if k not in ("fg", "bg") else list(v)) for k, v in r.items()} for r in bad],
              open(os.path.join(ROOT, "_jungle", "bad_texts.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("明细已写入 _jungle/bad_texts.json")


def all_rows(only=None):
    gm, mm = guid_map(), mat_map()
    out = []
    for p in project_files(only):
        try:
            out.extend(analyze(p, gm, mm))
        except Exception:
            pass
    return out


if __name__ == "__main__":
    main()
