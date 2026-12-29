#!/bin/bash
# usage: mini-display.sh 43|crt|pp   (no arg: print current mode)
A=/opt/retropie/configs/all
OPT=$A/retroarch-core-options.cfg
case "$1" in
  "") cat "$A/mini-display.mode" 2>/dev/null || echo 43; exit 0 ;;
  43|crt) FA="8:7 PAR"; NA="auto" ;;
  pp) FA="PP"; NA="uncorrected" ;;
  *) echo "unknown mode: $1" >&2; exit 1 ;;
esac
cp "$A/mini-display.d/$1.cfg" "$A/mini-display.cfg" || exit 1
sed -i -e "s|^fceumm_aspect = .*|fceumm_aspect = \"$FA\"|" -e "s|^nestopia_aspect = .*|nestopia_aspect = \"$NA\"|" "$OPT" || exit 1
echo "$1" > "$A/mini-display.mode"
