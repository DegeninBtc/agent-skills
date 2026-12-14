"""Flag repeated frame holds inside a moving region. Requires ffmpeg and ffprobe."""
import argparse
import json
import math
import re
import statistics
import subprocess
from pathlib import Path


def run(*args):
    result = subprocess.run(args, text=True, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.strip()[-800:] or f"{args[0]} 运行失败")
    return result.stdout


def crop_filter(path, region):
    raw = run("ffprobe", "-v", "error", "-select_streams", "v:0",
              "-show_entries", "stream=width,height:stream_side_data=rotation",
              "-of", "json", path)
    streams = json.loads(raw)["streams"]
    if not streams:
        raise ValueError("未找到视频流")
    stream = streams[0]
    width, height = stream["width"], stream["height"]
    if any(s.get("rotation", 0) % 180 == 90 for s in stream.get("side_data_list", [])):
        width, height = height, width
    if region is None:
        return "null"
    x, y, w, h = map(int, region.split(","))
    if min(x, y) < 0 or min(w, h) < 2 or x+w > width or y+h > height:
        raise ValueError(f"检查区域超出画面或过小，画面为 {width}×{height}")
    return f"crop={w}:{h}:{x}:{y}:exact=1"


def read_frames(args):
    path = args.video.resolve(strict=True)
    if not path.is_file():
        raise ValueError("请指定本地视频文件")
    filters = [crop_filter(path, args.roi)]
    if args.duration is not None:
        filters.append(f"trim=duration={args.duration}")
    filters += ["format=yuv444p", "signalstats",
                "metadata=mode=print:key=lavfi.signalstats.YDIF:file=-"]
    data = run("ffmpeg", "-nostdin", "-v", "error", "-xerror",
               "-ss", str(args.start), "-i", path, "-map", "0:v:0",
               "-vf", ",".join(filters), "-an", "-f", "null", "-")
    pairs = re.findall(r"pts_time:(\S+)\s+lavfi\.signalstats\.YDIF=(\S+)", data)
    times = [args.start + float(t) for t, _ in pairs]
    diffs = [float(d) for _, d in pairs]
    if len(times) < 2:
        raise ValueError("可读帧不足，请检查视频及所选时间段")
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("时间戳非递增，先检查源文件时间轴")
    return times, diffs


def classify(times, diffs, threshold):
    # Treat the first visible frame as a reference even if it is already mid-hold.
    events = [0] + [i for i, d in enumerate(diffs[1:], 1) if d > threshold]
    # Separate sustained stills from runs of regularly repeated frames.
    step = statistics.median(b-a for a, b in zip(times, times[1:]))
    end = times + [times[-1]+step]
    holds = [(end[a], end[b]) for a, b in zip(events, events[1:]+[len(times)])
             if b-a > 1 and end[b]-end[a] >= 0.35]
    candidates = []
    start = 0
    for i in range(1, len(events)+1):
        if i < len(events) and 2 <= events[i]-events[i-1] <= 6:
            continue
        seq = events[start:i]
        start = i
        if len(seq) < 6:
            continue
        a, b = seq[0], seq[-1]
        duration = times[b]-times[a]
        gaps = {v-u for u, v in zip(seq, seq[1:])}
        if duration >= 0.35 and max(gaps)-min(gaps) <= 1:
            candidates.append((times[a], times[b], (len(seq)-1)/duration, sorted(gaps)))
    return step, holds, candidates


def main():
    parser = argparse.ArgumentParser(description="逐帧检查固定区域的亮度变化，仅列出值得回看的时间段。")
    parser.add_argument("video", type=Path, help="本地视频文件，分析首个视频流")
    parser.add_argument("--roi", metavar="X,Y,W,H", help="显示画面左上角起算的整数像素，省略时分析全画面")
    parser.add_argument("--start", type=float, default=0, help="起点（秒）")
    parser.add_argument("--duration", type=float, help="分析长度（秒）")
    parser.add_argument("--threshold", type=float, default=0.1,
                        help="判为有变化的平均亮度差阈值，默认 0.1，范围 0 到 255")
    args = parser.parse_args()
    if (not 0 <= args.threshold <= 255 or not math.isfinite(args.start) or args.start < 0
            or (args.duration is not None and not 0 < args.duration < math.inf)):
        parser.error("检查时间范围和亮度阈值，应为有效有限数值")
    try:
        times, diffs = read_frames(args)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    step, holds, candidates = classify(times, diffs, args.threshold)
    print(f"分析 {len(times)} 帧，帧间隔中位数 {step*1000:.2f} ms，"
          f"区域 {args.roi or '全画面'}，亮度阈值 {args.threshold:g}")
    if any(abs((b-a)/step-1) > 0.1 for a, b in zip(times, times[1:])):
        print("时间戳间隔不均，需结合可变帧率或掉帧检查。")
    for a, b, hz, gaps in candidates:
        print(f"复核 {a:.3f}–{b:.3f} s  每 {'/'.join(map(str,gaps))} 帧可见变化，约 {hz:.2f} 次/秒")
    if not candidates:
        print("未发现持续的规则重复。仍需正常速度回看。")
    for a, b in holds:
        print(f"低变化 {a:.3f}–{b:.3f} s  可能为停顿或静帧，单独确认意图。")


if __name__ == "__main__":
    main()
