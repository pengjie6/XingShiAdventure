# -*- coding: utf-8 -*-
"""
抖音小游戏 WebGL 包一致性自检

背景：
  Unity WebGL 产物由三件强耦合的东西组成
    1) data-package/<md5[8:24]>.webgl.data.unityweb.bin.br   （资源数据）
    2) wasmcode/<md5[8:24]>.webgl.wasm.code.unityweb.wasm.br （代码段）
    3) webgl.framework.js                                    （胶水层）
  其中 2) 和 3) 通过「压缩后的导入名」硬绑定（asmLibraryArg 的键 = wasm 里 env 模块的导入名）。
  只要换了其中一个而没换另一个，运行时就会报
    RangeError: Maximum call stack size exceeded
    RuntimeError: null function or function signature mismatch
  所以替换资源包时，三者必须来自同一次 Unity 构建。

用法：
  python _jungle/check_package.py [包根目录]
  默认检查 tt-minigame/tt-minigame
"""
import sys, os, re, gzip, hashlib, json

try:
    import brotli
except ImportError:
    brotli = None


def md5(b):
    return hashlib.md5(b).hexdigest()


def read_leb(buf, p):
    r = 0
    s = 0
    while True:
        b = buf[p]
        p += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80):
            return r, p
        s += 7


def read_str(buf, p):
    n, p = read_leb(buf, p)
    return buf[p:p + n].decode("utf-8", "replace"), p + n


def wasm_env_imports(buf):
    """返回 wasm 的全部导入字段名（Unity 会把模块名压成 a，故不按模块过滤）"""
    assert buf[:4] == b"\x00asm", "不是 wasm 文件"
    p = 8
    names = []
    while p < len(buf):
        sid = buf[p]
        p += 1
        size, p = read_leb(buf, p)
        end = p + size
        if sid == 2:  # import section
            cnt, q = read_leb(buf, p)
            for _ in range(cnt):
                mod, q = read_str(buf, q)
                fld, q = read_str(buf, q)
                kind = buf[q]
                q += 1
                if kind == 0:          # func
                    _, q = read_leb(buf, q)
                elif kind == 1:        # table
                    q += 1             # elemtype
                    flags, q = read_leb(buf, q)
                    _, q = read_leb(buf, q)
                    if flags & 1:
                        _, q = read_leb(buf, q)
                elif kind == 2:        # memory
                    flags, q = read_leb(buf, q)
                    _, q = read_leb(buf, q)
                    if flags & 1:
                        _, q = read_leb(buf, q)
                elif kind == 3:        # global
                    q += 2
                else:
                    raise ValueError("未知 import kind %d" % kind)
                names.append(fld)
        p = end
    return names


def js_asm_lib_keys(path):
    src = open(path, "r", encoding="utf-8", errors="replace").read()
    m = re.search(r"var\s+asmLibraryArg\s*=\s*\{(.*?)\}\s*;", src, re.S)
    if not m:
        return None
    return set(re.findall(r'"([^"]+)"\s*:', m.group(1)))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "tt-minigame/tt-minigame"
    ok = True
    print("包目录:", os.path.abspath(root))

    # ---- game.js ----
    gj = os.path.join(root, "game.js")
    if not os.path.exists(gj):
        print("[X] 找不到 game.js")
        return 1
    src = open(gj, "r", encoding="utf-8", errors="replace").read()

    def grab(k):
        m = re.search(k + r'\s*:\s*"([^"]+)"', src)
        return m.group(1) if m else None

    d_md5 = grab("DATA_FILE_MD5")
    c_md5 = grab("CODE_FILE_MD5")
    d_size = grab("DATA_FILE_SIZE")
    print("game.js  DATA_FILE_MD5=%s  CODE_FILE_MD5=%s  DATA_FILE_SIZE=%s"
          % (d_md5, c_md5, d_size))

    # ---- data ----
    ddir = os.path.join(root, "data-package")
    dfiles = [f for f in os.listdir(ddir) if f.endswith(".br")] if os.path.isdir(ddir) else []
    if not dfiles:
        print("[X] data-package 下没有 .br 数据包")
        return 1
    if len(dfiles) > 1:
        print("[!] data-package 下有多份 .br，只会用到 game.js 指定的那份：", dfiles)
    dname = d_md5 + ".webgl.data.unityweb.bin.br"
    dpath = os.path.join(ddir, dname)
    if not os.path.exists(dpath):
        print("[X] 缺少 %s" % dname)
        ok = False
    else:
        raw = brotli.decompress(open(dpath, "rb").read()) if brotli else b""
        if brotli:
            got = md5(raw)
            print("data   raw=%d  md5[8:24]=%s  %s" %
                  (len(raw), got[8:24], "OK" if got[8:24] == d_md5 else "MISMATCH"))
            if got[8:24] != d_md5:
                ok = False
            if str(len(raw)) != str(d_size):
                print("       [!] DATA_FILE_SIZE=%s 与实际 %d 不符" % (d_size, len(raw)))
                ok = False
        else:
            print("data   (未安装 brotli，跳过内容校验)")

    # ---- wasm ----
    wdir = os.path.join(root, "wasmcode")
    wname = c_md5 + ".webgl.wasm.code.unityweb.wasm.br"
    wpath = os.path.join(wdir, wname)
    if not os.path.exists(wpath):
        print("[X] 缺少 %s" % wname)
        return ok and 1 or 0
    if not brotli:
        return 0 if ok else 1
    wraw = brotli.decompress(open(wpath, "rb").read())
    wmd5 = md5(wraw)
    print("wasm   size=%d  md5[8:24]=%s  %s" %
          (len(wraw), wmd5[8:24], "OK" if wmd5[8:24] == c_md5 else "MISMATCH"))
    if wmd5[8:24] != c_md5:
        ok = False

    # ---- framework.js：内容上无法证明绑定关系 ----
    # 注意：新旧构建的 asmLibraryArg 键名「集合」完全一样（emscripten 用固定短名池），
    # 变的是「名字 -> JS 函数」的映射，所以按键名比对查不出混搭，不能作为判据。
    # 唯一可靠的办法是记录同一次导出的指纹（见 .provenance.json）。
    fjs = os.path.join(root, "webgl.framework.js")
    if not os.path.exists(fjs):
        print("[!] 找不到 webgl.framework.js")
        ok = False

    prov_path = os.path.join(root, ".provenance.json")
    if os.path.exists(prov_path):
        prov = json.load(open(prov_path, encoding="utf-8"))
        cur = {}
        if brotli and os.path.exists(dpath):
            cur["data_raw_md5"] = md5(brotli.decompress(open(dpath, "rb").read()))
        if brotli:
            cur["code_raw_md5"] = wmd5
        if os.path.exists(fjs):
            cur["framework_md5"] = md5(open(fjs, "rb").read())
        bad = []
        for k, v in cur.items():
            pv = prov.get(k)
            if pv and pv != v:
                bad.append((k, pv, v))
        if bad:
            ok = False
            print("provenance  [X] 与导出指纹不一致，说明被人替换过其中一件：")
            for k, pv, v in bad:
                print("            %-16s 导出时=%s  现在=%s" % (k, pv[:16], v[:16]))
        else:
            print("provenance  OK  与导出指纹一致（%s）" % prov.get("stamped_at", "?"))
    else:
        print("provenance  未记录指纹，无法从内容判断三者是否同批")
        print("            首次校验可执行： python _jungle/check_package.py %s --stamp" % root)

    print()
    print("结论:", "通过" if ok else "不通过，存在跨构建混搭")
    return 0 if ok else 1


def stamp(root):
    """把当前三件套的指纹写入 .provenance.json，供以后替换时比对"""
    dpath = os.path.join(root, "data-package")
    dfiles = [f for f in os.listdir(dpath) if f.endswith(".br")] if os.path.isdir(dpath) else []
    wdir = os.path.join(root, "wasmcode")
    wfiles = [f for f in os.listdir(wdir) if f.endswith(".wasm.br")] if os.path.isdir(wdir) else []
    if not dfiles or not wfiles:
        print("[X] 先放好数据包与代码包再 stamp")
        return 1
    prov = {}
    if brotli:
        raw = brotli.decompress(open(os.path.join(dpath, dfiles[0]), "rb").read())
        prov["data_raw_md5"] = md5(raw)
        prov["data_raw_size"] = len(raw)
        wraw = brotli.decompress(open(os.path.join(wdir, wfiles[0]), "rb").read())
        prov["code_raw_md5"] = md5(wraw)
        prov["code_raw_size"] = len(wraw)
    fjs = os.path.join(root, "webgl.framework.js")
    if os.path.exists(fjs):
        prov["framework_md5"] = md5(open(fjs, "rb").read())
    prov["stamped_at"] = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prov["files"] = {"data": dfiles, "wasm": wfiles}
    with open(os.path.join(root, ".provenance.json"), "w", encoding="utf-8") as f:
        json.dump(prov, f, ensure_ascii=False, indent=2)
    print("已写入指纹:", os.path.join(root, ".provenance.json"))
    for k, v in prov.items():
        if k != "files":
            print("  %-16s %s" % (k, v))
    return 0


if __name__ == "__main__":
    if "--stamp" in sys.argv:
        args = [a for a in sys.argv[1:] if not a.startswith("--")]
        sys.exit(stamp(args[0] if args else "tt-minigame/tt-minigame"))
    sys.exit(main())
