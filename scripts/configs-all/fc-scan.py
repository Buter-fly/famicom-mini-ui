#!/usr/bin/env python3
# fc-scan.py: 开机前扫描 ROM 目录, 把新游戏补进 Attract-Mode 的 romlist
# 新 ROM 追加一行, 已不存在的 ROM 去掉那一行, 其余条目不动; 不碰 ROM、封面和存档; 出错也不阻塞开机
import os, re, sys, time, shutil

ROM_DIR = os.path.expanduser("~/RetroPie/roms/nes")
LIST_DIR = "/opt/retropie/configs/all/attractmode/romlists"
LISTS = ["famicom.txt", "Nintendo Entertainment System.txt"]
TABLE = "/opt/retropie/configs/all/players.txt"
EMU = "Nintendo Entertainment System"

# 文件名标记: (1P) (2P) (2sP), 方括号也行, 大小写不限
TAG = re.compile(r"[\(\[]\s*([12])\s*(s?)\s*P\s*[\)\]]", re.I)
# 结尾连续的 (...) / [...] 分组, 用来生成干净的显示标题
TRAIL = re.compile(r"(\s*[\(\[][^\)\]]*[\)\]])+\s*$")


def tag_players(name):
    m = TAG.search(name)
    if not m:
        return None
    n, s = m.group(1), m.group(2)
    return "2s" if (n == "2" and s) else n


def make_title(name):
    t = TAG.sub("", name).strip()
    t2 = TRAIL.sub("", t).strip()
    return t2 or t or name


def load_table():
    d = {}
    try:
        with open(TABLE, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or ";" not in line:
                    continue
                k, v = line.rsplit(";", 1)
                v = v.strip().lower()
                if v in ("1", "2", "2s"):
                    d[k.strip().lower()] = v
    except FileNotFoundError:
        pass
    return d


def scan_roms(rom_dir):
    out = []
    for f in sorted(os.listdir(rom_dir)):
        p = os.path.join(rom_dir, f)
        if os.path.isfile(p) and f.lower().endswith(".nes") and os.path.getsize(p) > 0:
            out.append(f[:-4])
    return out


def update(path, roms, table, dry, hint):
    if not os.path.exists(path):
        print("跳过(不存在):", path)
        return 0
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    if not lines or not lines[0].startswith("#Name"):
        print("跳过(表头不认识):", path)
        return 0
    hdr = lines[0].lstrip("#").split(";")
    ncols = len(hdr)
    pidx = hdr.index("Players")
    have = set(l.split(";", 1)[0] for l in lines[1:] if l.strip())
    new = [r for r in roms if r not in have]
    # 清理: 只在正常开机扫描(hint)且文件夹里确实有游戏时才做, 防止目录异常时清空列表
    gone = sorted(n for n in have if n not in roms) if (hint and roms) else []
    for n in gone:
        print("%s %s: -%s  (ROM 文件已不存在)" % ("[dry]" if dry else "移除", os.path.basename(path), n))
    if gone:
        keep = set(roms)
        lines = [lines[0]] + [l for l in lines[1:] if not l.strip() or l.split(";", 1)[0] in keep]
    for r in new:
        pl = tag_players(r) or table.get(r.lower()) or "1"
        row = [""] * ncols
        row[0], row[1], row[2], row[pidx] = r, make_title(r), EMU, pl
        lines.append(";".join(row))
        print("%s %s: +%s  标题=%s  Players=%s" % ("[dry]" if dry else "新增", os.path.basename(path), r, make_title(r), pl))
    if (new or gone) and not dry:
        shutil.copy2(path, path + ".autobak")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        os.replace(tmp, path)
    return len(new) + len(gone)


def main():
    dry = "--dry" in sys.argv
    custom = "--rom-dir" in sys.argv
    rom_dir = sys.argv[sys.argv.index("--rom-dir") + 1] if custom else ROM_DIR
    print("fc-scan", time.strftime("%F %T"), "dry" if dry else "")
    roms = scan_roms(rom_dir)
    table = load_table()
    try:
        import fc_players
        table = fc_players.wrap_table(table, rom_dir, roms)
    except Exception as e:
        print("人数数据库不可用(已忽略):", repr(e))
    total = 0
    for fn in LISTS:
        total += update(os.path.join(LIST_DIR, fn), roms, table, dry, not custom)
    try:
        import fc_demo
        fc_demo.sync(roms, dry, not custom)
    except Exception as e:
        print("演示名单同步出错(已忽略, 不影响开机):", repr(e))
    try:
        import fc_readme
        fc_readme.ensure(rom_dir, dry)
    except Exception as e:
        print("说明文件生成出错(已忽略, 不影响开机):", repr(e))
    if total == 0:
        print("fc-scan: 没有新游戏")
    try:
        import fc_cover
        fc_cover.run(rom_dir, roms, dry, make_title)
    except Exception as e:
        print("封面处理出错(已忽略, 不影响开机):", repr(e))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("fc-scan 出错(已忽略, 不影响开机):", repr(e))
