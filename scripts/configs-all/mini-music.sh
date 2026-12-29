#!/bin/bash
[ "$1" = start ] && grep -qx "music=off" /opt/retropie/configs/all/mini-options.cfg 2>/dev/null && exit 0
# Menu music for the Mini-style front end. usage: mini-music.sh start|stop
F=/opt/retropie/configs/all/attractmode/layouts/FamicomMini/music/menu.mp3
case "$1" in
  start)
    pgrep -f "mpg123.*menu.mp3" >/dev/null && exit 0
    [[ -f "$F" ]] || exit 0
    setsid mpg123 -q --loop -1 "$F" >/dev/null 2>&1 &
    ;;
  stop)
    pkill -f "mpg123.*menu.mp3"
    ;;
esac
exit 0
