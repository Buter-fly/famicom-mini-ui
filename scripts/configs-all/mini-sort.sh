#!/bin/bash
# mini-sort.sh - remembers which sort (Attract-Mode filter index) the Mini UI is on.
#
# Attract-Mode keeps its own state in ~/.attract/attract.am, but it only records a filter
# change that came from its own next_filter / prev_filter signals. The Sort menu sets
# fe.list.filter_index directly: the list switches, but that state is never updated, so the
# choice was lost on every boot. This file is the source of truth instead, and it is written
# the moment the user picks a sort, so a hard power cut cannot lose it either.
F=/home/pi/.attract/mini-sort

case "$1" in
  get)
    if [[ -f "$F" ]]; then cat "$F"; else echo 0; fi
    ;;
  set)
    v="${2:-0}"
    [[ "$v" =~ ^[0-9]+$ ]] || v=0
    echo "$v" > "$F"
    sync
    echo ok
    ;;
  *)
    echo "usage: mini-sort.sh get | set N"
    ;;
esac
