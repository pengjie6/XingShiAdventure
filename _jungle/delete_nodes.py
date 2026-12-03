# -*- coding: utf-8 -*-
"""从 Unity 场景 YAML 中精确删除指定 GameObject（连同其组件、子物体），并解除父级子列表引用

用法：python _jungle/delete_nodes.py <scene> <goId1> <goId2> ...
"""
import re, sys


def split_scene(text):
    """返回 (head, [(fid, block_text), ...])，block_text 含头部行"""
    idx = [m.start() for m in re.finditer(r"^--- !u!\d+ &\d+", text, re.M)]
    if not idx:
        return text, []
    head = text[:idx[0]]
    blocks = []
    for i, st in enumerate(idx):
        en = idx[i + 1] if i + 1 < len(idx) else len(text)
        seg = text[st:en]
        m = re.match(r"--- !u!(\d+) &(\d+)", seg)
        blocks.append((m.group(2), seg))
    return head, blocks


def main():
    scene = sys.argv[1]
    goids = [str(x) for x in sys.argv[2:]]
    text = open(scene, encoding="utf-8", newline="").read()
    head, blocks = split_scene(text)
    byid = {}
    for fid, seg in blocks:
        byid[fid] = seg

    # 收集每个 GameObject 的组件与子物体（递归一整层，够用）
    kill = set()
    stack = list(goids)
    while stack:
        gid = stack.pop()
        if gid in kill or gid not in byid:
            continue
        kill.add(gid)
        seg = byid[gid]
        for c in re.findall(r"component: \{fileID: (\d+)\}", seg):
            if c in kill:
                continue
            kill.add(c)
            cseg = byid.get(c, "")
            if "m_Children" in cseg:
                a = cseg.find("m_Children")
                b = cseg.find("m_Father")
                sub = cseg[a:b if b > a else len(cseg)]
                for ch_tr in re.findall(r"fileID: (\d+)", sub):
                    chseg = byid.get(ch_tr, "")
                    m = re.search(r"m_GameObject: \{fileID: (\d+)\}", chseg)
                    if m:
                        stack.append(m.group(1))
                    kill.add(ch_tr)

    # 父级 m_Children 中摘除被删的 transform
    killed_tr = [k for k in kill if k in byid and ("m_Children" in byid[k] or "m_Father" in byid[k])]
    out = []
    removed_lines = 0
    for fid, seg in blocks:
        if fid in kill:
            continue
        if "m_Children" in seg and killed_tr:
            def strip_children(m):
                nonlocal removed_lines
                body = m.group(0)
                for k in killed_tr:
                    pat = re.compile(r"^\s*-\s*\{fileID: " + k + r"\}\s*\r?\n", re.M)
                    body, n = pat.subn("", body)
                    removed_lines += n
                return body
            seg = re.sub(r"m_Children:.*?(?=\n\s*m_Father:)", strip_children, seg, flags=re.S)
        out.append(seg)

    new = head + "".join(out)
    open(scene, "w", encoding="utf-8", newline="").write(new)
    print("删除对象块: %d 个 (其中 GameObject %d 个)" % (len(kill), len([g for g in goids if g in kill])))
    print("父级子列表摘除条目: %d" % removed_lines)

    # 残留检查
    for k in kill:
        n = len(re.findall(r"fileID: " + k + r"\b", new))
        if n:
            print("[!] 仍有引用 %s -> %d 处" % (k, n))


if __name__ == "__main__":
    main()
