# fc_demo.py: 让"待机演示名单"自动跟着 ROM 走: 新游戏自动加入, 已删除的游戏自动去掉
import os, shutil

LIST = "/opt/retropie/configs/all/mini-demo-games.txt"


def sync(roms, dry, hint):
    # 只在正常开机扫描且文件夹里确实有游戏时才动, 防止目录异常时清空名单
    if not hint or not roms:
        return
    if not os.path.exists(LIST):
        return
    with open(LIST, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    rset = set(roms)
    keep, seen, removed = [], set(), []
    for l in lines:
        s = l.strip()
        if not s or s.startswith("#"):
            keep.append(l)
        elif s in rset:
            if s not in seen:
                keep.append(s)
                seen.add(s)
        else:
            removed.append(s)
    add = [r for r in roms if r not in seen]
    if not add and not removed:
        return
    tag = "[dry]" if dry else "演示名单"
    for r in add:
        print("%s: +%s" % (tag, r))
    for r in removed:
        print("%s: -%s" % (tag, r))
    if dry:
        return
    d = os.path.dirname(LIST)
    if not os.access(d, os.W_OK):
        print("演示名单: 目录没有写权限, 已跳过:", d)
        return
    shutil.copy2(LIST, LIST + ".autobak")
    tmp = LIST + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write("\n".join(keep + add) + "\n")
    os.replace(tmp, LIST)
