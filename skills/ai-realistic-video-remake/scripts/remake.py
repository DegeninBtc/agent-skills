"""Remake a single continuous performance with a new portrait and/or a clean plate."""
import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

from captions import Captions
from models import DEFAULT_DIR, models
from portrait import Portrait
from scene import Scene


def settings():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path, help="新的 MP4 文件")
    parser.add_argument("--portrait", type=Path, help="单人写实参考图")
    parser.add_argument("--background", type=Path, help="匹配机位的背景图，自动居中裁满画幅")
    parser.add_argument("--models", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--cpu", action="store_true", help="禁用 Core ML 加速")
    parser.add_argument("--strength", type=float, default=1, help="正脸融合强度 0 到 1")
    parser.add_argument("--blur", type=float, default=5, help="背景模糊半径，按 1080 像素短边折算")
    parser.add_argument("--outdoor", action="store_true", help="日光绿植环境，增强发饰遮罩和轻微背景运动")
    parser.add_argument("--water-line", type=float, help="从画面顶部量到水面的高度比例，只给下方溪流添加波光")
    parser.add_argument("--start", type=float, default=0, help="起点秒数，按原片时间")
    parser.add_argument("--duration", type=float, help="试片时长，单位秒")
    parser.add_argument("--fps", type=Fraction, help="有需要时重采样，例如 30000/1001")
    parser.add_argument("--subtitles", type=Path, help="原片时间轴的 UTF-8 SRT 或 JSON")
    parser.add_argument("--font", type=Path, help="字幕字体 TTF/OTF/TTC")
    parser.add_argument("--text-y", type=float, default=.78, help="字幕中心高度比例")
    parser.add_argument("--caption-box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"),
                        help="仅在有对应字幕时修复旧白字黑边，填画面比例")
    args = parser.parse_args()
    if not args.video.is_file() or not (args.portrait or args.background):
        parser.error("需要本地视频和至少一项 --portrait 或 --background")
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        parser.error("请指定尚未使用的 .mp4 输出路径")
    if args.start < 0 or (args.duration is not None and args.duration <= 0):
        parser.error("起点须非负，时长须为正")
    if not 0 < args.strength <= 1 or not 0 <= args.blur <= 50:
        parser.error("需要 0 < strength ≤ 1 且 0 ≤ blur ≤ 50")
    if args.outdoor and not args.background:
        parser.error("--outdoor 需要 --background")
    if args.water_line is not None and (not args.background or not 0 <= args.water_line < 1):
        parser.error("--water-line 需要 --background 和 0 到 1 之间的水面起点")
    if args.subtitles and (not args.font or not args.font.is_file() or not args.subtitles.is_file()):
        parser.error("--subtitles 需要可读字幕文件与 --font 字体文件")
    if not 0 <= args.text_y <= 1:
        parser.error("--text-y 应在 0 到 1 之间")
    if args.caption_box:
        x0, y0, x1, y1 = args.caption_box
        if not args.subtitles or not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
            parser.error("--caption-box 需要对应字幕和有效的左右、上下边界")
    return args


def probe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path.resolve())
    ])
    streams = json.loads(result)["streams"]
    videos = [s for s in streams if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]]
    if not videos:
        raise ValueError("文件没有可播放的视频流")
    return videos[0], next((s for s in streams if s["codec_type"] == "audio"), None)


def layout(stream, requested):
    rotation = next((s["rotation"] for s in stream.get("side_data_list", []) if "rotation" in s), 0)
    width, height = stream["width"], stream["height"]
    if abs(rotation) % 180 == 90:
        width, height = height, width
    width -= width % 2
    height -= height % 2
    fps = requested
    if fps is None:
        nominal = Fraction(stream.get("r_frame_rate") or "0") if stream.get("r_frame_rate") != "0/0" else 0
        average = Fraction(stream.get("avg_frame_rate") or "0") if stream.get("avg_frame_rate") != "0/0" else 0
        fps = nominal if 0 < nominal <= 120 else average
    if not 0 < fps <= 240:
        raise ValueError("无法确定合适帧率，请用 --fps 指定")
    return (width, height), fps


@dataclass
class Frame:
    pixels: np.ndarray
    seconds: float
    text: str
    alpha: np.ndarray | None
    face: object


def pipe_commands(args, size, fps, audio, output):
    width, height = size
    common = ["ffmpeg", "-nostdin", "-v", "error", "-xerror"]
    source = ["-ss", str(args.start)] if args.start else []
    if args.duration:
        source += ["-t", str(args.duration)]
    source += ["-i", str(args.video.resolve())]
    decode = common + source + [
        "-map", "0:V:0", "-vf", f"fps={fps},crop={width}:{height},setsar=1",
        "-pix_fmt", "bgr24", "-f", "rawvideo", "pipe:1"
    ]
    encode = common + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{width}x{height}",
                       "-r", str(fps), "-i", "pipe:0"]
    if audio:
        encode += source + ["-map", "0:v:0", "-map", "1:a:0"]
        if audio["codec_name"] == "aac" and not args.start and not args.duration:
            encode += ["-c:a", "copy"]
        else:
            encode += ["-c:a", "aac", "-b:a", "192k"]
    encode += [
        "-map_metadata", "-1", "-map_chapters", "-1",
        "-vf", "scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-threads", "5",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart", str(output)
    ]
    return decode, encode


def frames(reader, args, size, fps, scene, portrait, captions):
    width, height = size
    frame_bytes = width * height * 3
    index = 0
    while chunk := reader.read(frame_bytes):
        if len(chunk) != frame_bytes:
            raise ValueError("视频帧不完整")
        pixels = np.frombuffer(chunk, np.uint8).reshape((height, width, 3)).copy()
        seconds = args.start + index / float(fps)
        text = captions.at(seconds + .0005) if captions else ""
        if text:
            captions.clean(pixels)
        alpha = scene.alpha(pixels) if scene else None
        face = portrait.process(pixels) if portrait else None
        yield Frame(pixels, seconds, text, alpha, face)
        index += 1


def render(commands, args, size, fps, scene, portrait, captions):
    decoder, encoder = commands
    count = 0
    # One frame of look-ahead for optical flow, independent of clip length.
    with subprocess.Popen(decoder, stdout=subprocess.PIPE) as source:
        try:
            with subprocess.Popen(encoder, stdin=subprocess.PIPE) as sink:
                stream = frames(source.stdout, args, size, fps, scene, portrait, captions)
                previous = None
                current = next(stream, None)
                while current is not None:
                    following = next(stream, None)
                    frame = current.pixels
                    if portrait:
                        portrait.apply(frame, previous, current.face, following.face if following else None)
                    if scene:
                        scene.composite(frame, current.alpha, current.seconds)
                    if current.text:
                        captions.draw(frame, current.text)
                    sink.stdin.write(frame.data)
                    count += 1
                    if count % 60 == 0:
                        print(f"已处理 {count} 帧", flush=True)
                    previous, current = current.face, following
        finally:
            source.stdout.close()
    if count == 0 or source.returncode or sink.returncode:
        raise ValueError("解码或封装失败，请检查时间范围、输入和 FFmpeg")
    if portrait and portrait.count == 0:
        raise ValueError("此片段没有可用的主角正脸，请改选片段或仅换景")
    return count


def main():
    args = settings()
    if not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
        raise ValueError("需要已加入 PATH 的 ffmpeg 和 ffprobe")
    video, audio = probe(args.video)
    size, fps = layout(video, args.fps)
    paths = models(args.models, args.portrait, args.background)
    cv.setNumThreads(3)
    captions = Captions(args.subtitles, args.font, size, args.caption_box, args.text_y) if args.subtitles else None
    portrait = Portrait(args.portrait, paths, args.cpu, args.strength) if args.portrait else None
    scene = None
    if args.background:
        scene = Scene(args.background, paths["rvm"], size, args.blur, args.outdoor, args.water_line)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".remake-", dir=args.output.parent) as temp:
        movie = Path(temp) / "render.mp4"
        commands = pipe_commands(args, size, fps, audio, movie)
        count = render(commands, args, size, fps, scene, portrait, captions)
        result, sound = probe(movie)
        if (result["width"], result["height"]) != size or int(result["nb_frames"]) != count:
            raise ValueError("成片尺寸或帧数校验失败")
        if bool(audio) != bool(sound) or abs(float(result["duration"]) - count / float(fps)) > .05:
            raise ValueError("音轨或视频时长校验失败")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-f", "null", "-"], check=True)
        # Publish only a fully decoded file. A concurrent run cannot overwrite it.
        os.link(movie, args.output)
    touched = portrait.count if portrait else 0
    print(f"{args.output} · {size[0]}×{size[1]} · {fps} fps · {count} 帧 · 面部重绘 {touched} 帧")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"重制失败：{error}")
