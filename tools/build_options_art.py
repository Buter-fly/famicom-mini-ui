#!/usr/bin/env python3
"""
Regenerates the pre-rendered text art for the Options page of the Famicom Mini layout.

The layout (layout.nut) draws these images; it does not draw text itself, so every
label on the Options page lives here.  Change the strings below and re-run:

    python3 tools/build_options_art.py [outdir]

Outputs (drop into layouts/FamicomMini/ui/op/):
    opt_content.png   340x316  - the row labels, drawn x1.5 at (630,306) in the 1920x1080 layout
    opt_desc0..N.png  1280x60  - one-line description per row, one visible at a time

Needs Pillow 8 or newer (it uses anchor=), so run it on a desktop: RetroPie 4.8 ships
Pillow 5.4.1 and stops here with an error.

Measured from the original art so a regenerated page matches the rest of the UI:
    font      Open Sans Regular (bundled in tools/fonts/)
    size      25 px, pure white, rendered in 1280x720 space and drawn x1.5
    labels    left edge x=11, row centres y = 27 + PITCH*i
    descs     horizontally centred, vertical centre y=33

PITCH was 64 while the page had five rows.  Six rows need 54 so the last row's
highlight bar (57 px tall) stays clear of the description strip at y=570.
Keep ROWS, DESCS and the rc[] array in layout.nut in the same order.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "OpenSans.ttf")

SIZE   = 25
WHITE  = (255, 255, 255, 255)
PITCH  = 54          # vertical distance between rows, in 1280x720 space
Y0     = 27          # centre of the first row inside opt_content.png
LEFT   = 11          # left edge of the labels inside opt_content.png
CONTENT_SIZE = (340, 316)
DESC_SIZE    = (1280, 60)
DESC_CY      = 33    # vertical centre of the description text

# Row order must match rc[]/keys[] in layout.nut.  System Menu is an action, not a
# toggle, and stays last.
ROWS = [
    ("Demo",             "Plays a demo after one minute of no input."),
    ("Auto-Shutdown",    "Saves and powers off after one hour of no input."),
    ("Background Music", "Plays music in the game menu."),
    ("Sound Effects",    "Plays sounds when you move around the menus."),
    ("Headphone Audio",  "Sends sound to the 3.5mm jack instead of the TV."),
    ("System Menu",      "Opens the system menu for Wi-Fi, Bluetooth and sound."),
]


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    font = ImageFont.truetype(FONT, SIZE)

    content = Image.new("RGBA", CONTENT_SIZE, (255, 255, 255, 0))
    d = ImageDraw.Draw(content)
    for i, (label, _) in enumerate(ROWS):
        d.text((LEFT, Y0 + PITCH * i), label, WHITE, font=font, anchor="lm")
    content.save(os.path.join(outdir, "opt_content.png"))

    for i, (_, desc) in enumerate(ROWS):
        im = Image.new("RGBA", DESC_SIZE, (255, 255, 255, 0))
        ImageDraw.Draw(im).text((DESC_SIZE[0] // 2, DESC_CY), desc, WHITE,
                                font=font, anchor="mm")
        im.save(os.path.join(outdir, "opt_desc%d.png" % i))

    print("wrote %d files to %s" % (len(ROWS) + 1, outdir))
    last = Y0 + PITCH * (len(ROWS) - 1)
    print("rows: %d, pitch %d, last row centre y=%d (image is %d tall)"
          % (len(ROWS), PITCH, last, CONTENT_SIZE[1]))
    print("layout.nut rc[] should be: [%s]"
          % ", ".join(str(204 + Y0 + PITCH * i) for i in range(len(ROWS))))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "out"))
