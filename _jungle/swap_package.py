"""把新构建的 WebGL data 替换进抖音小游戏包，并同步 game.js 的 MD5/大小校验。

流程：
1) 在 Builds/WebGL_diet 下找 *.data.unityweb（brotli）或 *.data（未压缩）
2) 解出 UnityWebData 原始内容，算 md5 的前 8~24 位（与原包一致的取法）
3) 拷进 data-package，文件名用 <md5片段>.webgl.data.unityweb.bin.br
4) 改 game.js 里的 DATA_FILE_MD5 / DATA_FILE_SIZE
5) 删掉旧的数据文件

用法：python _jungle/swap_package.py
"""
import glob
import hashlib
import os
import re
import shutil

PROJ = "D:/unitystudy/project/小小RPG"
BUILD = os.path.join(PROJ, "Builds/WebGL_diet")
PKG = os.path.join(PROJ, "tt-minigame/tt-minigame")
DATA_DIR = os.path.join(PKG, "data-package")
GAME_JS = os.path.join(PKG, "game.js")


def pick_data_file():
    cands = glob.glob(os.path.join(BUILD, "*.data.unityweb")) + \
            glob.glob(os.path.join(BUILD, "*.data"))
    if not cands:
        raise SystemExit("构建目录里没有 data 文件")
    cands.sort(key=os.path.getsize, reverse=True)
    return cands[0]


def raw_bytes(path, compressed=True):
    data = open(path, "rb").read()
    if not compressed:
        return data
    import brotli
    return brotli.decompress(data)


def main():
    src = pick_data_file()
    compressed = src.endswith(".unityweb")
    print("构建产物:", src, "%.2f MB" % (os.path.getsize(src) / 1048576), "压缩" if compressed else "未压缩")

    raw = raw_bytes(src, compressed)
    md5 = hashlib.md5(raw).hexdigest()
    mid = md5[8:24]
    size = len(raw)
    print("原始大小 %.2f MB  md5=%s  片段=%s" % (size / 1048576, md5, mid))

    if not compressed:
        import brotli
        out_bytes = brotli.compress(raw, quality=11, lgwin=24)
    else:
        out_bytes = open(src, "rb").read()

    new_name = f"{mid}.webgl.data.unityweb.bin.br"
    dst = os.path.join(DATA_DIR, new_name)

    olds = glob.glob(os.path.join(DATA_DIR, "*.webgl.data.unityweb.bin.br"))
    old_size = sum(os.path.getsize(p) for p in olds)

    open(dst, "wb").write(out_bytes)
    for p in olds:
        if os.path.abspath(p) != os.path.abspath(dst):
            os.remove(p)
            print("删除旧数据:", os.path.basename(p))

    js = open(GAME_JS, encoding="utf-8").read()
    js2 = re.sub(r'DATA_FILE_MD5:\s*"[^"]*"', f'DATA_FILE_MD5: "{mid}"', js)
    js2 = re.sub(r'DATA_FILE_SIZE:\s*"[^"]*"', f'DATA_FILE_SIZE: "{size}"', js2)
    open(GAME_JS, "w", encoding="utf-8").write(js2)

    print(f"新数据包 {new_name}  {len(out_bytes)/1048576:.2f} MB（旧 {old_size/1048576:.2f} MB）")
    print(f"game.js 已更新：MD5={mid} SIZE={size}")


if __name__ == "__main__":
    main()
