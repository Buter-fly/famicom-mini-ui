#!/bin/bash
/opt/retropie/configs/all/mini-music.sh stop
# Mini-style launch: fresh start by default, or resume/load a chosen suspend point.
LOG=/tmp/onstart.log
echo "$(date '+%F %T') args: [$1] [$2] [$3]" >> "$LOG"
SYS="$1"; ROM="$3"
[[ "$SYS" == "nes" && -n "$ROM" ]] || exit 0
# hide the terminal behind the game: black on black, no cursor (undone in onend)
printf '\033[?25l\033[30;40m\033[2J\033[H' > /dev/tty1 2>/dev/null
DIR="$(dirname "$ROM")"
NAME="$(basename "$ROM")"; NAME="${NAME%.*}"
M=/opt/retropie/configs/all/mini-suspend.sh
D=/opt/retropie/configs/all/mini-demo.sh
PEND=/tmp/mini-load-slot
T="$DIR/$NAME.state.auto.time"   # play time (seconds) of the unsaved suspend point
# heal a demo that was cut off by a power loss, before anything looks at the suspend points
R="$("$D" recover 2>&1)"; [[ -n "$R" ]] && echo "  demo recover: $R" >> "$LOG"
# auto-play demo: leave the suspend points alone (moved aside, put back when the game exits)
if "$D" armed; then
  rm -f "$PEND"
  echo "  demo: $("$D" begin "$NAME" 2>&1)" >> "$LOG"
  exit 0
fi
if [[ -f "$PEND" ]]; then
  SL="$(cat "$PEND")"; rm -f "$PEND"
  if [[ "$SL" == 0 ]]; then
    echo "  resume unsaved suspend point" >> "$LOG"
  else
    echo "  load slot $SL: $("$M" load "$NAME" "$SL" 2>&1)" >> "$LOG"
    # the slot's play time becomes the running total (none recorded yet -> start from 0)
    if [[ -f "$DIR/$NAME.slot$SL.time" ]]; then cp -f "$DIR/$NAME.slot$SL.time" "$T"; else rm -f "$T"; fi
  fi
else
  echo "  fresh: $("$M" fresh "$NAME" 2>&1)" >> "$LOG"
  rm -f "$T"
fi
awk '{print int($1)}' /proc/uptime > /tmp/mini-play-start
exit 0
