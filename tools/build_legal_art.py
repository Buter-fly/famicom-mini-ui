#!/usr/bin/env python3
"""
Generates ui/lg/lg_p0.png, lg_p1.png, lg_p2.png - the three Legal Notices pages.

They are transparent RGBA overlays drawn on top of ui/lg/lg_base.png, which holds
the frame and the header bar; only the text lives here. The layout draws them at
(0, 180, 1920, 822), i.e. 1:1 over the base at y=120 in 1280-space.

Change the text in PAGES below and run this again. Lines are wrapped to WRAP_W,
so a wording change needs no re-layout.

Everything below was measured off the original PNGs (2026-12-29, cp104):

  canvas            1280x548 RGBA, transparent
  left margin       x = 128
  wrap width        1024 px of ink
  section heading   ink top y = 29, colour rgb(0, 119, 245)   <- blue, NOT grey.
                    Reading the file as greyscale gives 98, which is only this
                    blue's luminance; building from that number turns every
                    heading grey.
  body              first ink top y = 69, line pitch 38, white
  gap before a
  following heading 62 from the previous line's ink top (pitch + 24)
  version line      grey rgb(160, 160, 160), size 25, separator " U+00B7 ",
                    same 62 gap. Measured 590x19 against the original's 593x19
  page indicator    ink top y = 505, size 25, "N / 3" centred on x = 640,
                    triangles outside it

The original font could not be identified: it is a humanist sans whose cap height
matches Open Sans at size 29 (measured 21 px), but no font on hand renders it
(best pixel overlap 0.68, where a real match is above 0.85). Open Sans is used
deliberately instead - it already ships with this project for the Options page
art (tools/fonts/OpenSans.ttf, OFL) and at size 29 it reproduces the original's
line widths to within 1%. The glyphs differ slightly from the pages this replaces.

RetroPie 4.8 ships Pillow 5.4.1, which has neither font.getbbox() nor the anchor=
argument to draw.text(). Everything here goes through ink_box(), which falls back
to the pre-8.0 getoffset()/getsize() pair, so the same file runs on the Pi and on
a current desktop.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get("LG_FONT", os.path.join(HERE, "fonts", "OpenSans.ttf"))
OUT = os.environ.get("LG_OUT", os.path.join(os.path.dirname(HERE), "ui", "lg"))

W, H = 1280, 548
LEFT = 128
WRAP_W = 1024
SIZE = 29
SIZE_SMALL = 25
PITCH = 38
GAP = 62
Y_HEAD = 29
Y_BODY = 69
Y_PAGE = 505
X_PAGE_MID = 640

BLUE = (0, 119, 245, 255)
WHITE = (255, 255, 255, 255)
GREY = (160, 160, 160, 255)

SEP = " \u00b7 "

PAGES = [
    [
        ("heading", "THANKS"),
        ("body",
         "Thanks to davbarc, author of the Famicom Mini UI layout; Andrew "
         "Mickelson, author of Attract-Mode; the RetroPie team; the libretro and "
         "RetroArch teams; and the developers of FCEUmm and Nestopia."),
        ("heading", "OPEN SOURCE"),
        ("body",
         "Attract-Mode, RetroArch, FCEUmm, Nestopia and RetroPie are free software "
         "released under the GNU General Public License. Their source code is "
         "available from the original projects. The scripts and settings written "
         "for this device may be freely used, modified, tested and maintained by "
         "anyone. Everything else keeps its own license and owner."),
    ],
    [
        ("heading", "TRADEMARKS"),
        ("body",
         "Nintendo, Family Computer, Famicom and Nintendo Entertainment System are "
         "trademarks of Nintendo. The menu artwork and music in this project are "
         "taken from the NES Classic Edition and remain the property of Nintendo. "
         "Games remain the property of their respective owners. This is a personal, "
         "non-commercial project, not affiliated with or endorsed by Nintendo."),
    ],
    [
        ("heading", "FAMILY COMPUTER"),
        ("body",
         "The Family Computer (Famicom) went on sale in Japan on July 15, 1983. As "
         "the Nintendo Entertainment System it reached North America in 1985 and "
         "1986 and helped revive the home video game market. In 2016 Nintendo "
         "re-released the console as a miniature, the Nintendo Classic Mini."),
        ("version", "RetroPie 4.8" + SEP + "Attract-Mode 2.7.0" + SEP
         + "RetroArch 1.10.0"),
    ],
]


def ink_box(font, s):
    """(x0, y0, x1, y1) of the ink, relative to draw.text()'s own draw point."""
    if hasattr(font, "getbbox"):
        return font.getbbox(s)                  # Pillow >= 8
    ox, oy = font.getoffset(s)                  # Pillow < 8
    w, h = font.getsize(s)                      # includes the offset
    return (ox, oy, w, h)


def ink_w(font, s):
    b = ink_box(font, s)
    return b[2] - b[0]


def top_off(font, probe):
    """Ink top of `probe` below the draw point. One probe per text class keeps
    every line of that class on the same line, whatever letters it happens to
    start with."""
    return ink_box(font, probe)[1]


def wrap(font, text, width):
    out, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if ink_w(font, trial) <= width or not line:
            line = trial
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


def build(page, f, fs):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    off_asc = top_off(f, "Thd")       # body: ascender line
    off_cap = top_off(f, "H")         # headings are all caps: cap line
    off_ver = top_off(fs, "R")

    y = Y_HEAD
    first = True
    for kind, text in page:
        if kind == "heading":
            if not first:
                y += GAP
            d.text((LEFT, y - off_cap), text, font=f, fill=BLUE)
            y += Y_BODY - Y_HEAD
        elif kind == "body":
            rows = wrap(f, text, WRAP_W)
            for i, line in enumerate(rows):
                d.text((LEFT, y - off_asc + i * PITCH), line, font=f, fill=WHITE)
            y += (len(rows) - 1) * PITCH
        elif kind == "version":
            y += GAP
            d.text((LEFT, y - off_ver), text, font=fs, fill=GREY)
        first = False
    return im, d


def page_indicator(d, fs, n, total):
    off = top_off(fs, "13")
    label = "%d / %d" % (n, total)
    x0 = X_PAGE_MID - ink_w(fs, label) // 2
    d.text((x0 - ink_box(fs, label)[0], Y_PAGE - off), label, font=fs, fill=WHITE)

    w = ink_w(fs, label)
    th, tw, gap = 17, 12, 8
    top, bot = Y_PAGE, Y_PAGE + th
    mid = (top + bot) // 2
    if n > 1:
        r = x0 - gap
        d.polygon([(r, top), (r, bot), (r - tw, mid)], fill=WHITE)
    if n < total:
        l = x0 + w + gap
        d.polygon([(l, top), (l, bot), (l + tw, mid)], fill=WHITE)


def report(path):
    """Print the geometry of what was written, so it can be checked without
    looking at the screen. Row scanning goes through a bytes slice rather than
    per-pixel reads - the Pi takes about ten seconds the slow way."""
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    alpha = im.split()[3].tobytes()
    rows, run = [], None
    for y in range(h):
        on = max(alpha[y * w:(y + 1) * w]) > 40
        if on and run is None:
            run = y
        elif not on and run is not None:
            rows.append([run, y - 1])
            run = None
    if run is not None:
        rows.append([run, h - 1])
    merged = []
    for r in rows:
        if merged and r[0] - merged[-1][1] <= 4:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    px = im.load()
    hx = None
    for x in range(w):
        q = px[x, merged[0][0] + 10]
        if q[3] >= 250:
            hx = q[:3]
            break
    print("  %-11s 行顶 %s  标题色 %s"
          % (os.path.basename(path), [m[0] for m in merged], hx))


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    print("Pillow %s, font %s" % (Image.__version__, FONT))
    f = ImageFont.truetype(FONT, SIZE)
    fs = ImageFont.truetype(FONT, SIZE_SMALL)
    for i, page in enumerate(PAGES):
        im, d = build(page, f, fs)
        page_indicator(d, fs, i + 1, len(PAGES))
        p = os.path.join(OUT, "lg_p%d.png" % i)
        im.save(p)
    for i in range(len(PAGES)):
        report(os.path.join(OUT, "lg_p%d.png" % i))


if __name__ == "__main__":
    main()
