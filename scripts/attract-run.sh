#!/bin/bash
# Attract 看门狗: 崩溃(段错误/abort/bus error)时自动重启, 正常退出则放行
AL=/home/pi/attract-stderr.log; RL=/home/pi/attract-restarts.log
# 开机先把新放进 ROM 目录的游戏补进 romlist (出错不阻塞开机)
python3 /opt/retropie/configs/all/fc-scan.py >> /home/pi/fc-scan.log 2>&1 || true
# 自动关机留下的未保存中断点标记: 开机时交给布局(只用一次)
[ -f /opt/retropie/configs/all/mini-wings.boot ] && mv -f /opt/retropie/configs/all/mini-wings.boot /tmp/mini-wings
# 自动关机看门狗(后台常驻; 开关在 Options 里, 默认关)
setsid python3 /opt/retropie/configs/all/mini-autoshutdown.py >/dev/null 2>&1 </dev/null &
/opt/retropie/configs/all/mini-music.sh start
# 系统菜单(Options 里的 System): 布局写标记并退出 Attract -> 这里启动 ES, ES 退出后再回来
while true; do
  n=0
  while [ $n -lt 8 ]; do
    /opt/retropie/supplementary/attractmode/bin/attract --loglevel debug >> $AL 2>&1
    rc=$?
    echo "$(date +%F_%T) attract exited rc=$rc (restarts so far: $n)" >> $RL
    case $rc in
      132|134|135|136|139) n=$((n+1)); sleep 1 ;;
      *) break ;;
    esac
  done
  if [ -f /tmp/mini-system-menu ]; then
    rm -f /tmp/mini-system-menu
    /opt/retropie/configs/all/mini-music.sh stop
    echo "$(date +%F_%T) system menu: starting EmulationStation" >> $RL
    /opt/retropie/supplementary/emulationstation/emulationstation.sh >> /home/pi/es-run.log 2>&1
    /opt/retropie/configs/all/mini-music.sh start
    continue
  fi
  break
done
