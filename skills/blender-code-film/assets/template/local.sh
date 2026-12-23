#!/bin/bash
# 本地抽帧: ./local.sh 目录 宽 高 采样 "帧段1" ["帧段2"]。默认最多 2 个进程；24 GB 内存开 5 个会把交换文件撑满磁盘
set -u; D=$1 W=$2 H=$3 N=$4; shift 4; mkdir -p build "$D"; export D W H N; rm -f build/local_*.log
F=$(df -m . | awk 'NR==2{print $4}'); [ "$F" -lt 3000 ] && { echo "磁盘只剩 $F MB，先别渲"; exit 1; }
B=$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender); export B
i=0; for f in "$@"; do i=$((i+1)); echo "$i $f"; done | xargs -P "${JOBS:-2}" -L1 bash -c '"$B" -b --factory-startup --python-exit-code 1 -P film.py -- "$D" "$1" "$W" "$H" "$N" > build/local_$0.log 2>&1 < /dev/null'
grep -hE 'Error|line [0-9]+, in' build/local_*.log | sort | uniq -c; grep -h '^FRAME' build/local_*.log | awk '{print $2":"$3"s"}' | tr '\n' ' '; echo
