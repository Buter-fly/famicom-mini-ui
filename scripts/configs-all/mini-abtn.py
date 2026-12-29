#!/usr/bin/env python3
# 常驻读手柄 A 键(js0 button 1), 把当前状态 1/0 原子写入内存盘 /dev/shm/mini-abtn
# 单实例: 已有一个在跑就直接退出
import fcntl, os, struct, sys, syslog, time

# 先和父进程(Attract-Mode)彻底脱钩: 关掉继承来的所有文件, 不然会占着显卡
try:
    os.setsid()
except OSError:
    pass
os.closerange(3, 4096)
_nul = os.open('/dev/null', os.O_RDWR)
for _fd in (0, 1, 2):
    os.dup2(_nul, _fd)

lock = open('/tmp/mini-abtn.lock', 'w')
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    sys.exit(0)

syslog.openlog("miniabtnd")
OUT = '/dev/shm/mini-abtn'
state = None
t_down = None

def put(v, t_ev):
    global state, t_down
    if v == state:
        return
    state = v
    with open(OUT + '.tmp', 'w') as f:
        f.write(str(v) + "\n")
    os.replace(OUT + '.tmp', OUT)
    now = time.monotonic()
    lat = int((now - t_ev) * 1000)
    if v == 1:
        t_down = t_ev
        syslog.syslog("down lat=%dms" % lat)
    elif t_down is not None:
        syslog.syslog("up held=%dms lat=%dms" % (int((t_ev - t_down) * 1000), lat))
        t_down = None

put(0, time.monotonic())
while True:
    try:
        f = open('/dev/input/js0', 'rb', buffering=0)
    except OSError:
        put(0, time.monotonic()); time.sleep(1); continue
    try:
        while True:
            d = f.read(8)
            if len(d) < 8:
                break
            t_ev = time.monotonic()
            t, v, ty, n = struct.unpack('IhBB', d)
            if (ty & 0x7f) == 1 and n == 1:
                put(1 if v else 0, t_ev)
    except OSError:
        pass
    put(0, time.monotonic())
    f.close()
    time.sleep(1)
