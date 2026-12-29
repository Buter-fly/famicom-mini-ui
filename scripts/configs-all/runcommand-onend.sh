#!/bin/bash
logger -t demowd 'onend start'
/opt/retropie/configs/all/mini-music.sh start
printf '\033[0m\033[?25h' > /dev/tty1 2>/dev/null
# Mini-style suspend point helper: runs after every game.
LOG=/tmp/onend.log
echo "$(date '+%F %T') args: [$1] [$2] [$3] [$4]" >> "$LOG"
SYS="$1"; ROM="$3"
[[ "$SYS" == "nes" && -n "$ROM" ]] || exit 0
DIR="$(dirname "$ROM")"
NAME="$(basename "$ROM")"; NAME="${NAME%.*}"
# auto-play demo just ended: drop its autosave, put the real suspend point back, touch nothing else
if [[ -f /tmp/mini-demo-running ]]; then
  echo "  demo: $(/opt/retropie/configs/all/mini-demo.sh end 2>&1)" >> "$LOG"
  exit 0
fi
# play time: total = time already on the unsaved suspend point + this run
S=/tmp/mini-play-start
T="$DIR/$NAME.state.auto.time"
if [[ -f "$S" ]]; then
  START="$(cat "$S")"; rm -f "$S"
  BASE=0; [[ -f "$T" ]] && BASE="$(cat "$T")"
  [[ "$BASE" =~ ^[0-9]+$ ]] || BASE=0
  NOW="$(awk '{print int($1)}' /proc/uptime)"
  [[ "$START" =~ ^[0-9]+$ ]] || START="$NOW"
  DT=$(( NOW - START )); if (( DT < 0 )); then DT=0; fi
  echo $(( BASE + DT )) > "$T"
  echo "  play time: $(cat "$T") s" >> "$LOG"
fi
mkdir -p "$DIR/snap"
if [[ -f "$DIR/$NAME.state.auto.png" ]]; then
  cp -f "$DIR/$NAME.state.auto.png" "$DIR/snap/$NAME.png"
  echo "  copied thumbnail -> snap/$NAME.png" >> "$LOG"
else
  echo "  no thumbnail found for $NAME" >> "$LOG"
fi
# wings: tell the layout to lift the winged suspend-point window when it comes back
[[ -f "$DIR/$NAME.state.auto.png" ]] && echo "$NAME" > /tmp/mini-wings
exit 0
