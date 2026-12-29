#!/usr/bin/env python3
"""
Builds nes-users.tsv, the player-count table that fc_players.py reads.

    python3 build_nes_users.py [output file]

It downloads two files from libretro-database: the No-Intro checksums and the
maximum number of players. Python's standard library is enough.

The player list identifies a ROM by the CRC32 of the whole file, including its
16-byte header. Headers differ between copies of the same game, so fc_players.py
leaves the header out. The No-Intro file lists every game twice, with a header
(.nes) and without (.unh), and that pairing is used to translate one into the other.

Output, tab-separated:
    C  <CRC32 without header>  <players>  <name>
    N  <name in lower case, letters and digits only>  <players>

libretro-database is under CC BY-SA 4.0. The table made from it is covered by the
same license, not by this repository's MIT license: credit the source if you share it.
"""
import re, sys, urllib.request

BASE = "https://raw.githubusercontent.com/libretro/libretro-database/master/metadat/"
NAME = "/Nintendo%20-%20Nintendo%20Entertainment%20System.dat"
ROM = re.compile(r'rom \( name "(.*)\.(nes|unh)" size (\d+) crc ([0-9A-Fa-f]{8})')
GAME = re.compile(r'comment "(.*)"\s+users (\d+)\s+rom \( crc ([0-9A-Fa-f]{8})')


def fetch(kind):
    with urllib.request.urlopen(BASE + kind + NAME, timeout=60) as r:
        return r.read().decode("utf-8")


def norm(s):
    # must stay identical to norm() in fc_players.py
    s = re.sub(r"[\(\[][^\)\]]*[\)\]]", "", s)
    return "".join(c for c in s.lower() if c.isalnum())


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "nes-users.tsv"
    headered, bare = {}, {}
    for name, ext, size, crc in ROM.findall(fetch("no-intro")):
        if ext == "nes":
            headered[crc.upper()] = (name, int(size) - 16)
        else:
            bare[(name, int(size))] = crc.upper()
    by_crc, by_name, unmatched = {}, {}, 0
    for name, users, crc in GAME.findall(fetch("maxusers")):
        users = int(users)
        c = bare.get(headered.get(crc.upper()))
        if c:
            by_crc[c] = (users, name)
        else:
            unmatched += 1
        k = norm(name)
        if k:
            # versions of a game that disagree: keep the highest number
            by_name[k] = max(users, by_name.get(k, 0))
    if not by_crc or not by_name:
        sys.exit("nothing was read: the format of the source files may have changed")
    with open(out, "w", encoding="utf-8") as fh:
        for c, (u, n) in sorted(by_crc.items()):
            fh.write("C\t%s\t%d\t%s\n" % (c, u, n))
        for k, u in sorted(by_name.items()):
            fh.write("N\t%s\t%d\n" % (k, u))
    print("%s: %d checksums, %d names (%d games matched by name only)"
          % (out, len(by_crc), len(by_name), unmatched))


if __name__ == "__main__":
    main()
