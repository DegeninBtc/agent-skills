#!/usr/bin/env python3
"""Project a rendered tour onto a filmed display. Requires NumPy, OpenCV and FFmpeg."""

import argparse
import json
import os
import subprocess as sp
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np


class Clip(NamedTuple):
    path: Path
    width: int
    height: int
    fps: Fraction
    count: int


def probe(path):
    # Validate decoded presentation times; nominal FPS alone can hide a VFR clip.
    info = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,avg_frame_rate,time_base:stream_side_data=rotation:"
        "frame=best_effort_timestamp", "-of", "json", str(path)
    ]))
    if not info.get("streams") or not info.get("frames"):
        raise ValueError(f"No video frames in {path}")
    video = info["streams"][0]
    width, height = video["width"], video["height"]
    rotation = next((s["rotation"] for s in video.get("side_data_list", [])
                     if "rotation" in s), 0)
    if rotation % 90:
        raise ValueError(f"Normalize non-right-angle rotation in {path} first")
    if rotation % 180:
        width, height = height, width
    fps, tick = Fraction(video["avg_frame_rate"]), Fraction(video["time_base"])
    pts = np.array([f["best_effort_timestamp"] for f in info["frames"]], dtype=np.int64)
    drift = (pts - pts[0]) * float(tick) - np.arange(len(pts)) / float(fps)
    if fps <= 0 or np.any(np.diff(pts) <= 0) or np.max(np.abs(drift)) > float(tick) * 1.01:
        raise ValueError(f"Convert {path} to a constant frame rate before tracking")
    return Clip(path, width, height, fps, len(pts))


def track(path, count):
    if path.suffix.lower() == ".npy":
        points = np.load(path, allow_pickle=False)
        if points.shape != (count, 4, 2):
            raise ValueError(f"Expected ({count}, 4, 2) corners, got {points.shape}")
    else:
        keys = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(keys, dict) or not keys or any(not k.isdecimal() for k in keys):
            raise ValueError("Expected an object keyed by zero-based frame numbers")
        labels = sorted(keys, key=int)
        frames = np.array(list(map(int, labels)))
        if frames[0] != 0 or frames[-1] != count - 1 or np.any(np.diff(frames) <= 0):
            raise ValueError(f"Use unique frame numbers covering 0 to {count - 1} inclusive")
        data = np.asarray([keys[k] for k in labels], dtype=np.float64)
        if data.shape != (len(labels), 4, 2):
            raise ValueError("Each keyframe needs four [x, y] pairs")
        points = np.empty((count, 4, 2))
        for i in range(4):
            for j in range(2):
                points[:, i, j] = np.interp(np.arange(count), frames, data[:, i, j])

    # A convex clockwise quad in image coordinates, checked after interpolation.
    points = np.asarray(points, dtype=np.float32)
    if not np.isfinite(points).all():
        raise ValueError("Corner coordinates must be finite numbers")
    edges = np.roll(points, -1, axis=1) - points
    following = np.roll(edges, -1, axis=1)
    cross = edges[..., 0] * following[..., 1] - edges[..., 1] * following[..., 0]
    good = (cross > 0).all(axis=1)
    good &= edges[:, 0, 0] > edges[:, 2, 0]
    good &= edges[:, 1, 1] > edges[:, 3, 1]
    if not good.all():
        raise ValueError(f"Invalid quad at frame {np.flatnonzero(~good)[0]}. "
                         "Use top left, top right, bottom right, bottom left.")
    return points


def overlay(plate, screen, quad, source):
    # Restrict the blend to the visible screen and leave space for the feather.
    x, y, w, h = cv2.boundingRect(quad)
    x0, y0 = max(0, x - 5), max(0, y - 5)
    x1, y1 = min(plate.shape[1], x + w + 5), min(plate.shape[0], y + h + 5)
    if x1 <= x0 or y1 <= y0:
        return
    roi = plate[y0:y1, x0:x1]
    local = quad - np.float32([x0, y0])
    matrix = cv2.getPerspectiveTransform(source, local)
    image = cv2.warpPerspective(screen, matrix, (x1 - x0, y1 - y0),
                                borderMode=cv2.BORDER_REPLICATE)
    image = cv2.GaussianBlur(image, (5, 5), 0.6)
    mask = np.zeros(roi.shape[:2], dtype=np.uint8)
    cv2.fillConvexPoly(mask, np.rint(local * 16).astype(np.int32), 255,
                       lineType=cv2.LINE_AA, shift=4)
    alpha = cv2.cvtColor(cv2.GaussianBlur(mask, (7, 7), 0.8), cv2.COLOR_GRAY2BGR)
    cv2.add(cv2.multiply(image, alpha, scale=1 / 255),
            cv2.multiply(roi, 255 - alpha, scale=1 / 255), dst=roi)


FFMPEG = ["ffmpeg", "-nostdin", "-v", "error", "-xerror"]


def decode(clip):
    return sp.Popen(FFMPEG + [
        "-i", str(clip.path), "-map", "0:v:0", "-fps_mode", "passthrough",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"
    ], stdout=sp.PIPE)


def read_frame(proc, clip, index):
    size = clip.width * clip.height * 3
    data = proc.stdout.read(size)
    if len(data) != size:
        raise ValueError(f"Cannot decode frame {index} of {clip.path}")
    return np.frombuffer(data, np.uint8).reshape(clip.height, clip.width, 3)


def render(plate, screen, points, audio, dest):
    w, h = screen.width - 1, screen.height - 1
    source = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    cmd = FFMPEG + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
                    f"{plate.width}x{plate.height}", "-framerate", str(plate.fps),
                    "-i", "pipe:0"]
    if audio != "none":
        sound = plate if audio == "plate" else screen
        cmd += ["-i", str(sound.path), "-map", "0:v:0", "-map", "1:a:0",
                "-c:a", "aac", "-b:a", "160k", "-t", f"{plate.count / float(plate.fps):.9f}"]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
            "-movflags", "+faststart", str(dest)]
    with decode(plate) as cam, decode(screen) as ui, sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for index, quad in enumerate(points):
            frame = read_frame(cam, plate, index).copy()
            overlay(frame, read_frame(ui, screen, index), quad, source)
            enc.stdin.write(memoryview(frame))
        enc.stdin.close()
        if cam.stdout.read(1) or ui.stdout.read(1):
            raise ValueError("Unexpected extra frames during decoding")
    if any(proc.returncode for proc in (cam, ui, enc)):
        raise ValueError("FFmpeg failed. Check video inputs and the selected audio stream.")


def main():
    parser = argparse.ArgumentParser(
        description="Replace a filmed display. Match both constant frame rates and frame counts.",
        epilog="JSON example for 60 frames: "
        '{"0":[[5,8],[505,8],[500,300],[0,300]],"59":[[6,4],[506,4],[501,296],[1,296]]}. '
        "Use displayed plate pixels, clockwise from top left. Off-frame corners are allowed. "
        "Include first and last frames. Intermediate corners interpolate linearly.")
    parser.add_argument("--plate", type=Path, required=True, help="Filmed screen")
    parser.add_argument("--screen", type=Path, required=True, help="Rendered tour")
    parser.add_argument("--corners", type=Path, required=True,
                        help="JSON keyframes or a per-frame NumPy array (frames, 4, 2)")
    parser.add_argument("--out", type=Path, required=True, help="New MP4 path")
    parser.add_argument("--audio", choices=["none", "plate", "screen"], default="none",
                        help="Source for the soundtrack (default: muted)")
    args = parser.parse_args()
    out = args.out.absolute()
    if out.exists() or out.suffix.lower() != ".mp4":
        parser.error("Choose a new .mp4 output path")
    try:
        plate, screen = probe(args.plate.absolute()), probe(args.screen.absolute())
        if (plate.fps, plate.count) != (screen.fps, screen.count):
            raise ValueError(f"Frame mismatch: {plate.count} at {plate.fps} fps vs "
                             f"{screen.count} at {screen.fps} fps")
        if plate.width % 2 or plate.height % 2:
            raise ValueError("Plate dimensions must be even for H.264 4:2:0")
        points = track(args.corners, plate.count)
        out.parent.mkdir(exist_ok=True, parents=True)
        cv2.setNumThreads(4)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            dest = Path(tmp) / "composite.mp4"
            render(plate, screen, points, args.audio, dest)
            os.link(dest, out)  # Publish only a successful encode, never replace an existing file.
        print(f"{out} ({plate.width}x{plate.height}, {plate.count} frames, {plate.fps} fps)")
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, sp.CalledProcessError,
            cv2.error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
