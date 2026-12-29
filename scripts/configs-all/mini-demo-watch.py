#!/usr/bin/env python3
# Demo watchdog: quit RetroArch after N seconds, or as soon as any pad button / direction is pressed.
import glob, os, select, struct, subprocess, sys, time

limit = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
start = time.time()
end = start + limit
grace = start + 1.0            # ignore input for the first 1 s only (was 3 s)

fds = []
for p in glob.glob('/dev/input/js*'):
    try:
        fds.append(os.open(p, os.O_RDONLY | os.O_NONBLOCK))
    except OSError:
        pass

try:
    subprocess.Popen(['logger', '-t', 'demowd', 'start js=%d' % len(fds)])
except OSError:
    pass
hit = False
while not hit:
    now = time.time()
    if now >= end:
        break
    if not fds:
        time.sleep(min(1.0, end - now))
        continue
    r, _, _ = select.select(fds, [], [], min(1.0, end - now))
    for fd in r:
        try:
            data = os.read(fd, 8 * 64)
        except OSError:
            fds.remove(fd)
            continue
        if not data:
            fds.remove(fd)
            continue
        for i in range(0, len(data) - 7, 8):
            _t, val, typ, _num = struct.unpack('IhBB', data[i:i + 8])
            if typ & 0x80:               # synthetic "initial state" events
                continue
            if (typ == 1 and val == 1) or (typ == 2 and abs(val) > 20000):
                _ign = time.time() < grace
                try:
                    subprocess.Popen(['logger', '-t', 'demowd', 'input num=%d typ=%d val=%d t=+%.2fs %s' % (_num, typ, val, time.time() - start, 'ignored(grace)' if _ign else 'HIT')])
                except OSError:
                    pass
                if not _ign:
                    hit = True

t_hit = time.time()
try:
    subprocess.Popen(['logger', '-t', 'demowd', 'hit=%s' % hit])
except OSError:
    pass
if not hit:                       # ran its full time: tell mini-demo.sh the next game may follow
    try:
        open('/tmp/mini-demo-timeout', 'w').close()
    except OSError:
        pass

# ask RetroArch to quit cleanly (same as a normal exit); repeat until it is gone
for _ in range(20):
    subprocess.call(['pkill', '-TERM', '-x', 'retroarch'])
    time.sleep(0.5)
    if subprocess.call(['pgrep', '-x', 'retroarch'], stdout=subprocess.DEVNULL) != 0:
        break

try:
    with open('/tmp/mini-demo-watch.log', 'a') as fh:
        fh.write('%s hit=%s demo_ran=%.1fs retroarch_exit_after=%.2fs\n' % (time.strftime('%T'), hit, t_hit - start, time.time() - t_hit))
except OSError:
    pass
try:
    subprocess.call(['logger', '-t', 'demowd', 'retroarch gone'])
except OSError:
    pass
