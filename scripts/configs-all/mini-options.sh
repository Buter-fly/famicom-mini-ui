#!/bin/bash
# mini-options.sh - settings store for the Options page (Demo / Auto-Shutdown / Background Music /
# Sound Effects / Headphone Audio) + System Menu launcher
#   mini-options.sh get                -> prints e.g.  demo=on shutdown=off music=on sfx=on audio=off
#   mini-options.sh set <key> <on|off> -> prints ok (or err); "music" starts/stops the menu music right
#                                         away, "audio" switches the output through mini-audio.sh
#   mini-options.sh system             -> leaves a marker and ends Attract-Mode; attract-run.sh then starts EmulationStation and comes back
# "audio" is NOT kept in mini-options.cfg: ~/.asoundrc (written by mini-audio.sh) is the single source
# of truth, so the page can never disagree with what is actually routed.
F=/opt/retropie/configs/all/mini-options.cfg
M=/opt/retropie/configs/all/mini-music.sh
A=/opt/retropie/configs/all/mini-audio.sh
AR=/home/pi/attract-run.sh
[ -f "$F" ] || printf 'demo=on\nshutdown=off\nmusic=on\nsfx=on\n' > "$F"
case "$1" in
  get|"")
    out=""
    for k in demo shutdown music sfx; do
      d=on; [ "$k" = shutdown ] && d=off
      v=$(sed -n "s/^$k=//p" "$F" | head -1)
      case "$v" in on|off) ;; *) v=$d ;; esac
      out="$out$k=$v "
    done
    a=off; [ -x "$A" ] && [ "$("$A" status 2>/dev/null)" = analog ] && a=on
    out="${out}audio=$a "
    echo "$out"
    ;;
  set)
    case "$2" in demo|shutdown|music|sfx|audio) ;; *) echo err; exit 1 ;; esac
    case "$3" in on|off) ;; *) echo err; exit 1 ;; esac
    if [ "$2" = audio ]; then
      [ -x "$A" ] || { echo err; exit 1; }
      # detached: mini-audio.sh may restart the menu music, and the layout waits for our output
      if [ "$3" = on ]; then nohup setsid "$A" analog >/dev/null 2>&1 </dev/null &
      else nohup setsid "$A" hdmi >/dev/null 2>&1 </dev/null &
      fi
      echo ok
      exit 0
    fi
    grep -q "^$2=" "$F" || echo "$2=off" >> "$F"
    sed -i "s/^$2=.*/$2=$3/" "$F" || { echo err; exit 1; }
    if [ "$2" = music ] && [ -x "$M" ]; then
      # detached with stdio closed, so the caller (the layout waits for our output) is not held up by mpg123
      if [ "$3" = on ]; then nohup setsid "$M" start >/dev/null 2>&1 </dev/null &
      else nohup setsid "$M" stop >/dev/null 2>&1 </dev/null &
      fi
    fi
    echo ok
    ;;
  system)
    # only if the watchdog really handles the marker; otherwise ending Attract would just drop to a console
    grep -q 'mini-system-menu' "$AR" 2>/dev/null || { echo err; exit 1; }
    touch /tmp/mini-system-menu || { echo err; exit 1; }
    nohup setsid sh -c 'sleep 0.3; pkill -x attract' >/dev/null 2>&1 </dev/null &
    echo ok
    ;;
  *) echo err; exit 1 ;;
esac
