# fc_players.py: 由 fc-scan.py 调用, 用 ROM 内容查 NES 游戏的最大玩家数
# 流程: 去掉 16 字节文件头后算 CRC32 -> 查 nes-users.tsv; 查不到再按游戏名 (忽略括号和标点) 查
# 返回 "1" 或 "2" (2 = 两人及以上); 查不到返回 None。出错只打印, 不阻塞开机
import os, re, zlib

TABLE = "/opt/retropie/configs/all/nes-users.tsv"
_db = None


def norm(s):
    s = re.sub(r"[\(\[][^\)\]]*[\)\]]", "", s)
    return "".join(c for c in s.lower() if c.isalnum())


def _load():
    global _db
    if _db is None:
        _db = {"C": {}, "N": {}}
        try:
            with open(TABLE, encoding="utf-8") as fh:
                for line in fh:
                    p = line.rstrip("\n").split("\t")
                    if len(p) >= 3 and p[0] in ("C", "N"):
                        _db[p[0]][p[1]] = int(p[2])
        except FileNotFoundError:
            print("人数数据库: 找不到", TABLE)
    return _db


def lookup(rom_dir, stem):
    db = _load()
    with open(os.path.join(rom_dir, stem + ".nes"), "rb") as fh:
        b = fh.read()
    body = b[16:] if b[:4] == b"NES\x1a" else b
    crc = "%08X" % (zlib.crc32(body) & 0xffffffff)
    u, how = db["C"].get(crc), "CRC"
    if u is None:
        u, how = db["N"].get(norm(stem)), "名字"
    if u is None:
        print("人数数据库: %s 查不到 (CRC %s)" % (stem, crc))
        return None
    print("人数数据库: %s -> %d 人 (按%s)" % (stem, u, how))
    return "1" if u <= 1 else "2"


class DbTable(object):
    """包一层 players.txt 的表: 先查玩家自己的表, 没有再查数据库 (只对新游戏才会查)"""

    def __init__(self, base, rom_dir, roms):
        self.base, self.rom_dir = base, rom_dir
        self.stems = dict((r.lower(), r) for r in roms)
        self.cache = {}

    def get(self, key, default=None):
        v = self.base.get(key)
        if v:
            return v
        if key not in self.cache:
            try:
                self.cache[key] = lookup(self.rom_dir, self.stems.get(key, key))
            except Exception as e:
                print("人数数据库出错(已忽略):", repr(e))
                self.cache[key] = None
        return self.cache[key] or default


def wrap_table(base, rom_dir, roms):
    return DbTable(base, rom_dir, roms)
