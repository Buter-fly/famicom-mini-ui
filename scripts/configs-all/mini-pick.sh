#!/bin/bash
# usage: mini-pick.sh "<game name>" <0-4>   (0 = resume the unsaved suspend point)
ROMDIR=/home/pi/RetroPie/roms/nes
NAME="$1"; N="$2"
if [[ "$N" == 0 ]]; then
  [[ -f "$ROMDIR/$NAME.state.auto" ]] || { echo none; exit 1; }
elif [[ "$N" =~ ^[1-4]$ ]]; then
  [[ -f "$ROMDIR/$NAME.slot$N.state" ]] || { echo empty; exit 1; }
else
  exit 2
fi
echo "$N" > /tmp/mini-load-slot
echo picked
