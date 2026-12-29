#!/bin/bash
# Mini-style suspend points for NES (RetroArch save states).
# usage: mini-suspend.sh status|save|load|delete|lock|fresh "<game name>" [slot 1-4]
ROMDIR=/home/pi/RetroPie/roms/nes
CMD="$1"; NAME="$2"; N="$3"
[[ -n "$CMD" && -n "$NAME" ]] || { echo "usage: $0 status|save|load|delete|lock|fresh <name> [slot]"; exit 2; }
AUTO="$ROMDIR/$NAME.state.auto"
SLOT="$ROMDIR/$NAME.slot$N.state"
LOCK="$ROMDIR/$NAME.slot$N.lock"
ATIME="$AUTO.time"
STIME="$ROMDIR/$NAME.slot$N.time"
need_slot() { [[ "$N" =~ ^[1-4]$ ]] || { echo "bad slot"; exit 2; }; }
case "$CMD" in
  status)
    a=0; [[ -f "$AUTO" ]] && a=1
    s=""; l=""
    for i in 1 2 3 4; do
      [[ -f "$ROMDIR/$NAME.slot$i.state" ]] && s+="1" || s+="0"
      [[ -f "$ROMDIR/$NAME.slot$i.lock" ]] && l+="1" || l+="0"
    done
    echo "auto=$a slots=$s locks=$l" ;;
  save)
    need_slot
    [[ -f "$AUTO" ]] || { echo "no unsaved suspend point"; exit 1; }
    [[ -f "$LOCK" ]] && { echo "slot $N is locked"; exit 1; }
    cp -f "$AUTO" "$SLOT"
    [[ -f "$AUTO.png" ]] && cp -f "$AUTO.png" "$SLOT.png"
    if [[ -f "$ATIME" ]]; then cp -f "$ATIME" "$STIME"; else rm -f "$STIME"; fi
    echo "saved to slot $N" ;;
  load)
    need_slot
    [[ -f "$SLOT" ]] || { echo "slot $N is empty"; exit 1; }
    cp -f "$SLOT" "$AUTO"
    [[ -f "$SLOT.png" ]] && cp -f "$SLOT.png" "$AUTO.png"
    if [[ -f "$STIME" ]]; then cp -f "$STIME" "$ATIME"; else rm -f "$ATIME"; fi
    echo "slot $N loaded as current suspend point" ;;
  delete)
    need_slot
    [[ -f "$LOCK" ]] && { echo "slot $N is locked"; exit 1; }
    rm -f "$SLOT" "$SLOT.png" "$STIME"
    echo "slot $N deleted" ;;
  lock)
    need_slot
    [[ -f "$SLOT" ]] || { echo "slot $N is empty"; exit 1; }
    if [[ -f "$LOCK" ]]; then rm -f "$LOCK"; echo "slot $N unlocked"; else touch "$LOCK"; echo "slot $N locked"; fi ;;
  swap)
    need_slot
    M="$4"; [[ "$M" =~ ^[1-4]$ && "$M" != "$N" ]] || { echo "bad target"; exit 2; }
    [[ -f "$SLOT" ]] || { echo "slot $N is empty"; exit 1; }
    [[ -f "$LOCK" ]] && { echo "slot $N is locked"; exit 1; }
    [[ -f "$ROMDIR/$NAME.slot$M.lock" ]] && { echo "slot $M is locked"; exit 1; }
    for ext in state state.png time; do
      a="$ROMDIR/$NAME.slot$N.$ext"; b="$ROMDIR/$NAME.slot$M.$ext"; t="$a.swaptmp"
      if [[ -e "$a" && -e "$b" ]]; then mv -f "$a" "$t"; mv -f "$b" "$a"; mv -f "$t" "$b"
      elif [[ -e "$a" ]]; then mv -f "$a" "$b"
      elif [[ -e "$b" ]]; then mv -f "$b" "$a"
      fi
    done
    echo "slot $N <-> $M" ;;
  allstatus)
    shopt -s nullglob
    last=""
    for f in "$ROMDIR"/*.slot[1-4].state; do
      b="${f##*/}"; g="${b%.slot[1-4].state}"
      [[ "$g" == "$last" ]] && continue
      last="$g"
      s=""; l=""
      for i in 1 2 3 4; do
        [[ -f "$ROMDIR/$g.slot$i.state" ]] && s+="1" || s+="0"
        [[ -f "$ROMDIR/$g.slot$i.lock" ]] && l+="1" || l+="0"
      done
      echo "$s $l $g"
    done ;;
  fresh)
    rm -f "$AUTO" "$AUTO.png" "$ATIME"
    echo "starting fresh" ;;
  times)
    fmt() {
      local t m
      t="$(cat "$1" 2>/dev/null)"
      [[ "$t" =~ ^[0-9]+$ ]] || { printf '%5s' '--:--'; return; }
      m=$(( t / 60 )); (( m > 99 )) && m=99
      printf '%5s' "$m:$(printf '%02d' $(( t % 60 )))"
    }
    out=""
    if [[ -f "$AUTO" ]]; then out+="$(fmt "$ATIME")"; else out+="     "; fi
    for i in 1 2 3 4; do
      if [[ -f "$ROMDIR/$NAME.slot$i.state" ]]; then out+="$(fmt "$ROMDIR/$NAME.slot$i.time")"; else out+="     "; fi
    done
    echo "$out" ;;
  *) echo "unknown command"; exit 2 ;;
esac
