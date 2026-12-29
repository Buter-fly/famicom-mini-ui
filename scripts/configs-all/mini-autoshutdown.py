#!/usr/bin/env python3
# Auto-Shutdown watcher: no pad input for LIMIT seconds -> quit RetroArch cleanly (auto save) -> power off.
# usage: mini-autoshutdown.py [--test] [seconds]
#   --test : ignore the on/off switch, print progress, do everything except the power off, then exit
import fcntl, glob, os, select, struct, subprocess, sys, time

CFG = '/opt/retropie/configs/all/mini-options.cfg'
LOG = '/opt/retropie/configs/all/mini-autoshutdown.log'
LOCK = '/tmp/mini-autoshutdown.lock'
DEVNULL = subprocess.DEVNULL

args = sys.argv[1:]
test = False
if args and args[0] == '--test':
    test = True
    args = args[1:]
limit = float(args[0]) if args else 3600.0


def log(msg):
    line = time.strftime('%F %T') + ' ' + msg
    if test:
        print(line, flush=True)
    try:
        with open(LOG, 'a') as f:
            f.write(line + '\n')
    except OSError:
        pass


def enabled():
    on = False
    try:
        with open(CFG) as f:
            for ln in f:
                ln = ln.strip()
                if ln.startswith('shutdown='):
                    on = (ln == 'shutdown=on')
    except OSError:
        pass
    return on


def running(name):
    return subprocess.call(['pgrep', '-x', name], stdout=DEVNULL) == 0


def in_runcommand():
    return subprocess.call(['pgrep', '-f', 'runcommand.sh'], stdout=DEVNULL) == 0


def wait_gone(check, secs):
    end = time.time() + secs
    while time.time() < end:
        if not check():
            return True
        time.sleep(0.5)
    return not check()


WINGS = '/opt/retropie/configs/all/mini-wings.boot'
ROMS = '/home/pi/RetroPie/roms/'


def game_rom():
    # ROM path of the running retroarch (taken from its command line)
    try:
        pid = subprocess.check_output(['pgrep', '-x', 'retroarch']).split()[0].decode()
        with open('/proc/' + pid + '/cmdline', 'rb') as f:
            parts = f.read().decode('utf-8', 'replace').split('\0')
    except Exception:
        return ''
    for a in parts:
        if a.startswith(ROMS):
            return a
    return ''


def save_and_quit():
    if not running('retroarch'):
        log('no game running (menu)')
        return
    rom = game_rom()
    demo = os.path.exists('/tmp/mini-demo-running')
    log('retroarch running: asking it to quit (SIGTERM)')
    subprocess.call(['pkill', '-TERM', '-x', 'retroarch'])
    if not wait_gone(lambda: running('retroarch'), 10):
        log('still running after 10 s: second SIGTERM')
        subprocess.call(['pkill', '-TERM', '-x', 'retroarch'])
        wait_gone(lambda: running('retroarch'), 5)
    log('retroarch gone' if not running('retroarch') else 'retroarch STILL running')
    # runcommand-onend.sh (play time, thumbnail, demo save restore) runs after retroarch exits
    wait_gone(in_runcommand, 15)
    time.sleep(1)
    log('runcommand done')
    if rom and not demo and os.path.exists(os.path.splitext(rom)[0] + '.state.auto'):
        name = os.path.splitext(os.path.basename(rom))[0]
        try:
            with open(WINGS, 'w') as f:
                f.write(name + '\n')
            log('wings marker for next boot: ' + name)
        except OSError:
            pass


fds = {}


def rescan():
    for p in glob.glob('/dev/input/js*'):
        if p not in fds:
            try:
                fds[p] = os.open(p, os.O_RDONLY | os.O_NONBLOCK)
            except OSError:
                pass


def drop(p):
    try:
        os.close(fds[p])
    except OSError:
        pass
    del fds[p]


if not test:
    lk = open(LOCK, 'w')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(0)

last = time.monotonic()
next_scan = 0.0
log('started, limit %d s%s' % (limit, ' (test)' if test else ''))
while True:
    now = time.monotonic()
    if now >= next_scan:
        rescan()
        next_scan = now + 5
    if fds:
        r, _, _ = select.select(list(fds.values()), [], [], 1.0)
    else:
        time.sleep(1.0)
        r = []
    for fd in r:
        p = [k for k, v in fds.items() if v == fd][0]
        try:
            data = os.read(fd, 8 * 64)
        except BlockingIOError:
            continue
        except OSError:
            drop(p)
            continue
        if not data:
            drop(p)
            continue
        for i in range(0, len(data) - 7, 8):
            _t, val, typ, _n = struct.unpack('IhBB', data[i:i + 8])
            if typ & 0x80:
                continue
            if typ == 1 or (typ == 2 and abs(val) > 20000):
                last = time.monotonic()
    idle = time.monotonic() - last
    if idle >= limit and (test or enabled()):
        log('idle %d s: saving and powering off' % idle)
        save_and_quit()
        if test:
            log('TEST: would run "sudo shutdown -h now" (not executed)')
            sys.exit(0)
        subprocess.call(['vcgencmd', 'display_power', '0'])
        subprocess.call(['sudo', 'shutdown', '-h', 'now'])
        time.sleep(120)
        subprocess.call(['vcgencmd', 'display_power', '1'])
        last = time.monotonic()
