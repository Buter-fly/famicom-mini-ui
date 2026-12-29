#!/usr/bin/env python3
# A 键按住检测: 0.55 秒内松手 -> tap, 一直按着 -> hold
import os, select, struct, sys, time
HOLD = 0.55
try:
    f = open('/dev/input/js0', 'rb', buffering=0)
except Exception:
    print("err"); sys.exit(0)
os.set_blocking(f.fileno(), False)
t0 = time.time()
down = None

def ev():
    d = f.read(8)
    if not d or len(d) < 8:
        return None
    t, v, ty, n = struct.unpack('IhBB', d)
    return (ty & 0x7f, n, v)

while select.select([f], [], [], 0.05)[0]:
    e = ev()
    if e is None:
        break
    if e[0] == 1 and e[1] == 1:
        down = e[2]
if down is None:
    print("err"); sys.exit(0)
if not down:
    print("tap"); sys.exit(0)
deadline = t0 + HOLD
while True:
    rem = deadline - time.time()
    if rem <= 0:
        print("hold"); break
    if select.select([f], [], [], rem)[0]:
        e = ev()
        if e and e[0] == 1 and e[1] == 1 and e[2] == 0:
            print("tap"); break
