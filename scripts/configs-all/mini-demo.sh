#!/bin/bash
# Auto-play demo helper for the Famicom Mini layout.
# usage: mini-demo.sh next | arm first|chain | armed | begin "<game name>" | end | chain | recover
#   next    print the next game to demo (rotates through mini-demo-games.txt)
#   arm     layout calls this right before it launches a demo
#   armed   exit 0 if a demo was armed in the last 20 s (and consume the mark)
#   begin   (runcommand-onstart) move the unsaved suspend point aside, start the watchdog
#   end     (runcommand-onend)   stop the watchdog, drop the demo's own autosave, put the suspend point back
#   recover put the suspend point back if a demo was cut off (power loss)
#   chain   (layout, on load) prints 1 if the demo that just ended ran its full time and the
#           round is not over yet -> the layout goes straight to the next game; otherwise 0
CFG=/opt/retropie/configs/all
ROMDIR=/home/pi/RetroPie/roms/nes
LIST="$CFG/mini-demo-games.txt"
WATCH="$CFG/mini-demo-watch.py"
SECS=60
MARK=/tmp/mini-demo-armed
RUN=/tmp/mini-demo-running
IDX=/tmp/mini-demo-idx
STASH="$ROMDIR/.demo-stash"
MAXRUN=2                      # games per round, then back to the normal menu
CNT=/tmp/mini-demo-count      # demos started in this round
TO=/tmp/mini-demo-timeout     # written by the watchdog when a demo ran its full time
CONT=/tmp/mini-demo-continue  # "go straight to the next game" mark for the layout

recover() {
  [[ -f "$STASH/name" ]] || return 0
  local n; n="$(cat "$STASH/name")"
  if [[ -n "$n" ]]; then
    rm -f "$ROMDIR/$n.state.auto" "$ROMDIR/$n.state.auto.png"
    [[ -f "$STASH/auto" ]] && mv -f "$STASH/auto" "$ROMDIR/$n.state.auto"
    [[ -f "$STASH/auto.png" ]] && mv -f "$STASH/auto.png" "$ROMDIR/$n.state.auto.png"
  fi
  rm -rf "$STASH"
  echo "restored suspend point of $n"
}

case "$1" in
  next)
    [[ -f "$LIST" ]] || exit 1
    mapfile -t G < <(grep -v '^[[:space:]]*$' "$LIST")
    last="$(cat "$IDX" 2>/dev/null)"
    A=(); B=()
    for g in "${G[@]}"; do
      [[ -f "$ROMDIR/$g.nes" ]] || continue
      B+=("$g")
      [[ "$g" == "$last" ]] || A+=("$g")
    done
    (( ${#B[@]} > 0 )) || exit 1
    (( ${#A[@]} > 0 )) || A=("${B[@]}")
    pick="${A[RANDOM % ${#A[@]}]}"
    printf '%s' "$pick" > "$IDX"
    printf '%s' "$pick"
    exit 0 ;;
  arm)
    c=1
    if [[ "$2" == chain ]]; then
      c="$(cat "$CNT" 2>/dev/null)"; [[ "$c" =~ ^[0-9]+$ ]] || c=0
      c=$(( c + 1 ))
    fi
    echo "$c" > "$CNT"
    date +%s > "$MARK"; echo armed ;;
  armed)
    [[ -f "$MARK" ]] || exit 1
    t="$(cat "$MARK")"; rm -f "$MARK"
    [[ "$t" =~ ^[0-9]+$ ]] || exit 1
    (( $(date +%s) - t <= 20 )) || exit 1
    exit 0 ;;
  begin)
    NAME="$2"; [[ -n "$NAME" ]] || exit 2
    recover
    rm -f "$TO" "$CONT"
    mkdir -p "$STASH"
    printf '%s' "$NAME" > "$STASH/name"
    [[ -f "$ROMDIR/$NAME.state.auto" ]] && mv -f "$ROMDIR/$NAME.state.auto" "$STASH/auto"
    [[ -f "$ROMDIR/$NAME.state.auto.png" ]] && mv -f "$ROMDIR/$NAME.state.auto.png" "$STASH/auto.png"
    printf '%s' "$NAME" > "$RUN"
    setsid python3 "$WATCH" "$SECS" > /dev/null 2>&1 < /dev/null &
    echo "demo started for $NAME (${SECS}s)" ;;
  end)
    pkill -f "^python3 .*mini-demo-watch"
    rm -f "$RUN"
    recover
    if [[ -f "$TO" ]]; then
      rm -f "$TO"
      c="$(cat "$CNT" 2>/dev/null)"; [[ "$c" =~ ^[0-9]+$ ]] || c=$MAXRUN
      if (( c < MAXRUN )); then date +%s > "$CONT"; echo "demo ended (full time, $c of $MAXRUN, next follows)"
      else echo "demo ended (full time, $c of $MAXRUN, round over)"; fi
    else
      echo "demo ended (interrupted)"
    fi ;;
  chain)
    r=0
    if [[ -f "$CONT" ]]; then
      t="$(cat "$CONT")"; rm -f "$CONT"
      [[ "$t" =~ ^[0-9]+$ ]] && (( $(date +%s) - t <= 30 )) && r=1
    fi
    printf '%s' "$r" ;;
  recover)
    recover ;;
  *) echo "usage: $0 next|arm first|chain|armed|begin <name>|end|chain|recover"; exit 2 ;;
esac
exit 0
