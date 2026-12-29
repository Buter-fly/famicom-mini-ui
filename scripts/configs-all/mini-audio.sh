#!/bin/bash
# Mini-style audio output switch.
#   mini-audio.sh status        -> prints hdmi | analog
#   mini-audio.sh hdmi|analog   -> switch the default ALSA device, restart menu music if playing
# Card NAMES (b1 / Headphones) are used, not numbers, so plugging in a USB sound card
# cannot shift the routing. "defaults.pcm.card <name>" does NOT work here - it fails
# silently (audio plays with no error and no sound), so a full pcm.!default block is used.
RC=/home/pi/.asoundrc
MUSIC=/opt/retropie/configs/all/mini-music.sh

write_rc() {
  cat > "$RC" <<ASOUND
pcm.!default {
    type plug
    slave.pcm "hw:$1,0"
}
ctl.!default {
    type hw
    card $1
}
ASOUND
}

case "$1" in
  hdmi)   write_rc b1 ;;
  analog) write_rc Headphones ;;
  status)
    if grep -q 'Headphones' "$RC" 2>/dev/null; then echo analog; else echo hdmi; fi
    exit 0 ;;
  *) echo "usage: mini-audio.sh status|hdmi|analog" >&2; exit 1 ;;
esac

if pgrep -f "mpg123.*menu.mp3" > /dev/null; then
  "$MUSIC" stop
  "$MUSIC" start
fi
"$0" status
