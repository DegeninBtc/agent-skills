#!/usr/bin/env python3
"""测量视频里的画面突变和声音起点相差几帧。需要 NumPy、ffmpeg、ffprobe。"""
import argparse
import csv
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

W, H, SR, HOP, WIN = 160, 90, 22050, 110, 1024


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode:
        sys.exit(f"{cmd[0]} 失败：{p.stderr.decode(errors='replace').strip()[-400:]}")
    return p.stdout


def probe(path):
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]))
    video = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not video or not any(s["codec_type"] == "audio" for s in d["streams"]):
        sys.exit("文件需要同时有画面和声音")
    return Fraction(video["avg_frame_rate"])


def frame_changes(path, fps):
    """逐帧读小尺寸灰度图，返回相邻帧的平均差。首项为 0。"""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf", f"fps={fps},scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    out, prev = [], None
    while len(b := p.stdout.read(W * H)) == W * H:
        cur = np.frombuffer(b, np.uint8).astype(np.int16)
        out.append(0.0 if prev is None else float(np.abs(cur - prev).mean()))
        prev = cur
    if p.wait() or len(out) < 3:
        sys.exit("读不出画面")
    return np.array(out)


def flux(path):
    x = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]), "<i2").astype(np.float32) / 32768
    if len(x) < SR:
        sys.exit("声音不足 1 秒")
    x = np.pad(x, (WIN // 2, WIN))
    n, win = (len(x) - WIN) // HOP, np.hanning(WIN).astype(np.float32)
    out, prev = np.zeros(n), None
    for i in range(0, n, 2000):
        idx = np.arange(i, min(i + 2000, n))[:, None] * HOP + np.arange(WIN)
        s = np.log1p(100 * np.abs(np.fft.rfft(x[idx] * win, axis=1)))
        first = s[:1] if prev is None else prev
        out[i:i + len(s)] = np.maximum(np.diff(np.vstack([first, s]), axis=0), 0).mean(1)
        prev = s[-1:]
    return out


def peaks(v, radius, k, gap):
    """局部中位数加 k 倍离差以上的局部最大值。"""
    pad = np.pad(v, radius, mode="reflect") if len(v) > radius else np.pad(v, radius, mode="edge")
    view = np.lib.stride_tricks.sliding_window_view(pad, 2 * radius + 1)
    med = np.median(view, axis=1)
    mad = np.median(np.abs(view - med[:, None]), axis=1)
    ok = v > med + k * np.maximum(mad, 0.02 * v.max() + 1e-9)
    keep = []
    for i in sorted(np.flatnonzero(ok), key=lambda i: -v[i]):
        if all(abs(i - j) >= gap for j in keep):
            keep.append(int(i))
    return sorted(keep)


def tempo(f):
    v = f - f.mean()
    ac = np.fft.irfft(np.abs(np.fft.rfft(v, 2 * len(v))) ** 2)[:len(v)]
    bpm = np.arange(60, 181, 0.5)
    lag = 60 * SR / HOP / bpm
    ok = lag * 2 < len(ac)
    if not ok.any() or ac[0] <= 0:
        return None
    score = np.interp(lag[ok], np.arange(len(ac)), ac) + 0.5 * np.interp(2 * lag[ok], np.arange(len(ac)), ac)
    return float(bpm[ok][score.argmax()])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tolerance", type=float, default=2, help="相差几帧以内算对齐，默认 2")
    a = ap.parse_args()
    if not a.video.is_file():
        sys.exit(f"找不到 {a.video}")
    fps = probe(a.video)
    r = float(fps)
    change, fl = frame_changes(a.video, fps), flux(a.video)
    dur = len(change) / r
    vis = peaks(change, max(3, round(r * 0.5)), 6, max(2, round(r * 0.12)))
    aud = peaks(fl, round(0.4 * SR / HOP), 4, round(0.07 * SR / HOP))
    at = np.array(aud) * HOP / SR
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "onsets.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["时间秒", "帧号", "相对强度"])
        w.writerows([round(t, 3), round(t * r), round(float(fl[i] / fl.max()), 3)] for t, i in zip(at, aud))
    rows, hit, cut = [], 0, max(12.0, 5 * float(np.percentile(change, 95)))
    for i in vis:
        t = i / r
        near = float(at[np.abs(at - t).argmin()]) if len(at) else None
        diff = None if near is None else (t - near) * r
        hit += diff is not None and abs(diff) <= a.tolerance
        rows.append([i, round(t, 3), "cut" if change[i] >= cut else "motion", round(float(change[i]), 2),
                     "" if near is None else round(near, 3), "" if diff is None else round(diff, 1)])
    with open(a.out / "events.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["帧号", "时间秒", "类型", "变化幅度", "最近声音秒", "画面晚于声音几帧"])
        w.writerows(rows)
    grid = np.arange(len(change)) / r
    chance = float((np.abs(grid[:, None] - at[None]).min(1) * r <= a.tolerance).mean()) if len(at) else 0.0
    bpm = tempo(fl)
    text = [f"帧率 {r:.3f}，时长 {dur:.2f} 秒，{len(change)} 帧", f"估计 BPM {bpm:g}（可能差一倍或一半）" if bpm else "估计不出 BPM",
            f"声音起点 {len(at)} 个，画面突变 {len(vis)} 个"]
    if vis:
        text.append(f"对齐比例 {hit / len(vis):.0%}（{hit}/{len(vis)}，相差 ≤ {a.tolerance:g} 帧）；随机预期 {chance:.0%}")
        text.append("样本少于 8 个，比例只供参考" if len(vis) < 8 else "明显高于随机预期才支持“在卡点”")
        top = sorted(sorted(vis, key=lambda i: -change[i])[:12])
        cols = min(4, len(top))
        pick = "+".join(f"eq(n\\,{i})" for i in top)
        run(["ffmpeg", "-v", "error", "-y", "-i", str(a.video), "-an", "-vf",
             f"fps={fps},select={pick},scale=360:-2,tile={cols}x{-(-len(top) // cols)}:padding=6", "-frames:v", "1", "-fps_mode", "passthrough", "-q:v", "3", str(a.out / "frames.jpg")])
        text.append("frames.jpg 的帧号：" + "、".join(map(str, top)))
    else:
        text.append("没有测到明显的画面突变")
    (a.out / "summary.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main()
