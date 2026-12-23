#!/bin/bash
# 用法: cloud/run.sh 本地帧目录 "测试帧" "段 段" "宽 高 采样" 时限分钟 [GPU 先后顺序]；边渲边取回；结束或出错都释放机器
set -uo pipefail
cd "$(dirname "$0")/.."; DEST="$1"; TEST="$2"; SEGS="$3"; SIZE="$4"; M="$5"; GPUS="${6:-L4 T4}"; S="film-$$"; P="build/parts-$$"; mkdir -p "$DEST" "$P"
trap 'kill "${W:-}" "${G:-}" 2>/dev/null; colab stop -s "$S" || echo "STOP FAILED: colab stop -s $S"; colab usage; colab sessions' EXIT
python3 - <<'PY' || exit 1
import glob, json, tarfile
fs = sorted({f for p in json.load(open("film.json"))["bundle"] for f in glob.glob(p)}); print("打包", len(fs), "个文件")
with tarfile.open("build/film.tar.gz", "w:gz") as t: [t.add(f) for f in fs]
PY
colab usage
got=; for g in $GPUS; do echo "申请 $g"; colab new -s "$S" --gpu "$g" & N=$!; ( sleep 180; kill "$N" 2>/dev/null ) & K=$!      # 分不到时会一直挂着，3 分钟换下一种
  if wait "$N"; then kill "$K" 2>/dev/null; got=$g; break; fi; kill "$K" 2>/dev/null; done
[ -n "$got" ] || { echo "没分到 GPU"; exit 1; }; echo "GPU=$got"
( sleep $(( (M + 25) * 60 )); colab stop -s "$S" ) & W=$!
colab upload -s "$S" build/film.tar.gz /content/film.tar.gz || exit 1
fetch() { local k; while k=$(printf %03d "$(ls "$P"/*.ok 2>/dev/null | wc -l)"); colab download -s "$S" "/content/parts/$k.tar" "$P/$k.tar" >/dev/null 2>&1 && tar tf "$P/$k.tar" >/dev/null 2>&1; do tar xf "$P/$k.tar" -C "$DEST" && touch "$P/$k.ok" && rm -f "$P/$k.tar" && echo "取回 $k，本地共 $(ls "$DEST" | wc -l) 帧"; done; rm -f "$P/$k.tar"; }
( while sleep 90; do fetch; done ) & G=$!
colab exec -s "$S" --timeout 1200 --env TEST="$TEST" --env SEGS="$SEGS" --env SIZE="$SIZE" --env LIMIT_MIN="$M" -f cloud/job.py; echo "exec 退出 $?"
kill "$G" 2>/dev/null; wait "$G" 2>/dev/null; fetch; echo "本地共 $(ls "$DEST" | wc -l) 帧"
