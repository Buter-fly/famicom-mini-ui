#!/bin/bash
# build_qr.sh - builds the QR code shown behind the Manual icon (4th in the top menu).
#
# The real Famicom Mini puts a QR code there: the console shows the code and you scan it with
# a phone to read the manual - it never shows manual text on the console itself. This machine
# does the same thing with its own address, so whoever picks it up can find out how to add
# games and what the buttons do without a terminal.
#
# Change URL below and run this again to point it somewhere else (a fork, a renamed repo).
#   -s 16  16 px per module - bigger modules survive the 4.3" LCD and the CRT filter
#   -m 4   4-module quiet zone - the QR spec requires it; without it many scanners fail
#   -l M   highest error correction - still scans through scanlines and camera blur
URL="https://github.com/Buter-fly/famicom-mini-ui"

cd "$(dirname "$0")/.." || exit 1
qrencode -o ui/qr.png -s 16 -m 4 -l M -t PNG "$URL"
echo "URL : $URL"
echo "out : $(pwd)/ui/qr.png"
file ui/qr.png
