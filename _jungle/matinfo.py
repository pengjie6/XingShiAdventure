# -*- coding: utf-8 -*-
"""材质描边信息：TMP 文字常靠 outline 在浅底上保持可读，只看填充色会误判。

解析 Assets 下所有 .mat，取 _OutlineWidth / _OutlineColor / _FaceColor。
"""
import os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_mat_cache = None


def parse_mat(path):
    try:
        t = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return None
    if "_OutlineWidth" not in t:
        return None
    w = re.search(r"-\s*_OutlineWidth:\s*([\d.eE+-]+)", t)
    oc = re.search(r"-\s*_OutlineColor:\s*\{r:\s*([\d.eE+-]+),\s*g:\s*([\d.eE+-]+),\s*b:\s*([\d.eE+-]+),\s*a:\s*([\d.eE+-]+)\}", t)
    fc = re.search(r"-\s*_FaceColor:\s*\{r:\s*([\d.eE+-]+),\s*g:\s*([\d.eE+-]+),\s*b:\s*([\d.eE+-]+),\s*a:\s*([\d.eE+-]+)\}", t)
    return {
        "w": float(w.group(1)) if w else 0.0,
        "oc": tuple(float(x) for x in oc.groups()) if oc else (0, 0, 0, 1),
        "fc": tuple(float(x) for x in fc.groups()) if fc else (1, 1, 1, 1),
        "name": os.path.basename(path),
    }


def mat_map():
    """guid -> 材质信息"""
    global _mat_cache
    if _mat_cache is not None:
        return _mat_cache
    m = {}
    for meta in glob.glob(os.path.join(ROOT, "Assets/**/*.mat.meta"), recursive=True):
        try:
            head = open(meta, encoding="utf-8", errors="replace").read(200)
        except Exception:
            continue
        g = re.search(r"^guid: ([0-9a-f]{32})", head, re.M)
        if not g:
            continue
        info = parse_mat(meta[:-5])
        if info:
            m[g.group(1)] = info
    _mat_cache = m
    return m
